from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models import Conversation, Message, Product, User
from app.schemas.interaction import (
    ConversationOut,
    ConversationStartRequest,
    MessageCreate,
    MessageOut,
)
from app.services.notifications import create_notification


router = APIRouter(prefix="/messages", tags=["Direct Messaging"])


def _serialize_conversation(db: Session, conv: Conversation, current_user: User) -> ConversationOut:
    customer = conv.customer
    farmer = conv.farmer
    fp = farmer.farmer_profile if farmer else None
    cp = customer.customer_profile if customer else None

    if current_user.id == conv.customer_id:
        other_id = farmer.id
        other_name = farmer.full_name
        other_role = "farmer"
        other_img = fp.profile_image_url if fp else None
    else:
        other_id = customer.id
        other_name = customer.full_name
        other_role = "customer"
        other_img = cp.profile_image_url if cp else None

    last_msg = db.scalar(
        select(Message)
        .where(Message.conversation_id == conv.id)
        .order_by(Message.created_at.desc())
        .limit(1)
    )
    unread_count = db.scalar(
        select(func.count(Message.id)).where(
            Message.conversation_id == conv.id,
            Message.sender_id != current_user.id,
            Message.is_read.is_(False),
        )
    ) or 0

    return ConversationOut(
        id=conv.id,
        customer_id=conv.customer_id,
        customer_name=customer.full_name,
        farmer_id=conv.farmer_id,
        farmer_name=farmer.full_name,
        farmer_is_verified=bool(fp.is_verified) if fp else False,
        other_party_id=other_id,
        other_party_name=other_name,
        other_party_role=other_role,
        other_party_image=other_img,
        product_id=conv.product_id,
        product_name=conv.product.name if conv.product else None,
        last_message_preview=last_msg.content[:120] if last_msg else None,
        last_message_at=conv.last_message_at,
        unread_count=int(unread_count),
    )


@router.get("/unread-count")
def get_unread_messages_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = db.scalar(
        select(func.count(Message.id))
        .join(Conversation, Message.conversation_id == Conversation.id)
        .where(
            or_(
                Conversation.customer_id == current_user.id,
                Conversation.farmer_id == current_user.id,
            ),
            Message.sender_id != current_user.id,
            Message.is_read.is_(False),
        )
    ) or 0
    return {"unread_count": int(count)}


@router.get("/conversations", response_model=List[ConversationOut])
def list_my_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    convs = (
        db.scalars(
            select(Conversation)
            .options(
                joinedload(Conversation.customer).joinedload(User.customer_profile),
                joinedload(Conversation.farmer).joinedload(User.farmer_profile),
                joinedload(Conversation.product),
            )
            .where(
                or_(
                    Conversation.customer_id == current_user.id,
                    Conversation.farmer_id == current_user.id,
                )
            )
            .order_by(Conversation.last_message_at.desc().nullslast(), Conversation.created_at.desc())
        )
        .unique()
        .all()
    )
    return [_serialize_conversation(db, c, current_user) for c in convs]


@router.post("/conversations", response_model=ConversationOut, status_code=status.HTTP_201_CREATED)
def start_or_get_conversation(
    payload: ConversationStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only customers can initiate a buyer inquiry with a farmer.",
        )

    farmer = db.scalar(
        select(User).where(User.id == payload.farmer_id, User.role == "farmer", User.is_active.is_(True))
    )
    if not farmer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer not found.")

    product = None
    if payload.product_id is not None:
        product = db.scalar(
            select(Product).where(Product.id == payload.product_id, Product.farmer_id == farmer.id)
        )

    conv = db.scalar(
        select(Conversation).where(
            Conversation.customer_id == current_user.id,
            Conversation.farmer_id == farmer.id,
        )
    )
    now = datetime.now(timezone.utc)
    if not conv:
        conv = Conversation(
            customer_id=current_user.id,
            farmer_id=farmer.id,
            product_id=product.id if product else None,
            last_message_at=now if payload.initial_message else None,
        )
        db.add(conv)
        db.flush()
    elif product and not conv.product_id:
        conv.product_id = product.id

    if payload.initial_message and payload.initial_message.strip():
        db.add(
            Message(
                conversation_id=conv.id,
                sender_id=current_user.id,
                content=payload.initial_message.strip(),
                is_read=False,
            )
        )
        conv.last_message_at = now
        create_notification(
            db,
            user_id=farmer.id,
            notif_type="new_message",
            title="New Customer Message",
            message=f"{current_user.full_name} sent you a message.",
            link_url=f"/farmer/messages?conversation={conv.id}",
        )

    db.commit()
    conv = db.scalar(
        select(Conversation)
        .options(
            joinedload(Conversation.customer).joinedload(User.customer_profile),
            joinedload(Conversation.farmer).joinedload(User.farmer_profile),
            joinedload(Conversation.product),
        )
        .where(Conversation.id == conv.id)
    )
    return _serialize_conversation(db, conv, current_user)


@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageOut])
def get_conversation_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = db.get(Conversation, conversation_id)
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    if current_user.id not in (conv.customer_id, conv.farmer_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a participant in this conversation.",
        )

    now = datetime.now(timezone.utc)
    unread_msgs = db.scalars(
        select(Message).where(
            Message.conversation_id == conv.id,
            Message.sender_id != current_user.id,
            Message.is_read.is_(False),
        )
    ).all()
    if unread_msgs:
        for m in unread_msgs:
            m.is_read = True
            m.read_at = now
        db.commit()

    msgs = (
        db.scalars(
            select(Message)
            .options(joinedload(Message.sender))
            .where(Message.conversation_id == conv.id)
            .order_by(Message.created_at.asc())
        )
        .unique()
        .all()
    )
    return [
        MessageOut(
            id=m.id,
            conversation_id=m.conversation_id,
            sender_id=m.sender_id,
            sender_name=m.sender.full_name,
            sender_role=m.sender.role,
            content=m.content,
            is_read=m.is_read,
            read_at=m.read_at,
            created_at=m.created_at,
        )
        for m in msgs
    ]


@router.post("/conversations/{conversation_id}/messages", response_model=MessageOut, status_code=status.HTTP_201_CREATED)
def send_message(
    conversation_id: int,
    payload: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = db.get(Conversation, conversation_id)
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    if current_user.id not in (conv.customer_id, conv.farmer_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to send messages in this conversation.",
        )

    now = datetime.now(timezone.utc)
    msg = Message(
        conversation_id=conv.id,
        sender_id=current_user.id,
        content=payload.content.strip(),
        is_read=False,
    )
    db.add(msg)
    conv.last_message_at = now

    recipient_id = conv.farmer_id if current_user.id == conv.customer_id else conv.customer_id
    recipient_link = (
        f"/farmer/messages?conversation={conv.id}"
        if recipient_id == conv.farmer_id
        else f"/customer/messages?conversation={conv.id}"
    )
    create_notification(
        db,
        user_id=recipient_id,
        notif_type="new_message",
        title="New Message",
        message=f"{current_user.full_name}: {payload.content.strip()[:80]}",
        link_url=recipient_link,
    )

    db.commit()
    db.refresh(msg)
    return MessageOut(
        id=msg.id,
        conversation_id=msg.conversation_id,
        sender_id=msg.sender_id,
        sender_name=current_user.full_name,
        sender_role=current_user.role,
        content=msg.content,
        is_read=msg.is_read,
        read_at=msg.read_at,
        created_at=msg.created_at,
    )
