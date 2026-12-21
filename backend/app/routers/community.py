from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.dependencies.auth import get_current_user, get_optional_current_user, require_role
from app.models import CommunityPost, PostCategory, PostComment, PostLike, Report, User
from app.schemas.common import MessageResponse
from app.schemas.community import (
    CommunityPostCreate,
    CommunityPostDetailOut,
    CommunityPostOut,
    CommunityPostUpdate,
    PostCategoryOut,
    PostCommentCreate,
    PostCommentOut,
    ReportCreate,
    ReportOut,
)
from app.services.notifications import create_notification
from app.services.serializers import build_comment_tree, serialize_post
from app.utils.file_storage import save_public_image
from app.utils.rate_limit import rate_limit_dependency


router = APIRouter(prefix="/community", tags=["Farmer Community"])


@router.get("/categories", response_model=List[PostCategoryOut])
def list_post_categories(db: Session = Depends(get_db)):
    return db.scalars(select(PostCategory).order_by(PostCategory.id.asc())).all()


@router.get("/posts", response_model=List[CommunityPostOut])
def list_community_posts(
    search: Optional[str] = Query(None),
    category_id: Optional[int] = Query(None),
    category_slug: Optional[str] = Query(None),
    author_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=60),
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    stmt = (
        select(CommunityPost)
        .join(User, CommunityPost.author_id == User.id)
        .join(PostCategory, CommunityPost.category_id == PostCategory.id)
        .options(
            joinedload(CommunityPost.category),
            joinedload(CommunityPost.author).joinedload(User.farmer_profile),
        )
        .where(
            CommunityPost.is_active.is_(True),
            User.is_active.is_(True),
            User.is_suspended.is_(False),
        )
    )
    if category_id is not None:
        stmt = stmt.where(CommunityPost.category_id == category_id)
    if category_slug:
        stmt = stmt.where(PostCategory.slug == category_slug.strip().lower())
    if author_id is not None:
        stmt = stmt.where(CommunityPost.author_id == author_id)
    if search:
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(CommunityPost.title.ilike(term), CommunityPost.description.ilike(term))
        )

    posts = (
        db.scalars(
            stmt.order_by(CommunityPost.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        .unique()
        .all()
    )

    liked_ids = set()
    if current_user and posts:
        post_ids = [p.id for p in posts]
        liked_rows = db.scalars(
            select(PostLike.post_id).where(
                PostLike.user_id == current_user.id,
                PostLike.post_id.in_(post_ids),
            )
        ).all()
        liked_ids = set(liked_rows)

    return [serialize_post(p, liked_by_me=(p.id in liked_ids)) for p in posts]


@router.get("/posts/{post_id}", response_model=CommunityPostDetailOut)
def get_community_post(
    post_id: int,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    post = db.scalar(
        select(CommunityPost)
        .options(
            joinedload(CommunityPost.category),
            joinedload(CommunityPost.author).joinedload(User.farmer_profile),
        )
        .where(CommunityPost.id == post_id, CommunityPost.is_active.is_(True))
    )
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Community post not found.")

    liked = False
    if current_user:
        liked = bool(
            db.scalar(
                select(PostLike).where(
                    PostLike.post_id == post.id, PostLike.user_id == current_user.id
                )
            )
        )

    comments = (
        db.scalars(
            select(PostComment)
            .options(
                joinedload(PostComment.author).joinedload(User.farmer_profile),
                joinedload(PostComment.author).joinedload(User.customer_profile),
            )
            .where(PostComment.post_id == post.id, PostComment.is_active.is_(True))
            .order_by(PostComment.created_at.asc())
        )
        .unique()
        .all()
    )

    base = serialize_post(post, liked_by_me=liked)
    return CommunityPostDetailOut(**base.model_dump(), comments=build_comment_tree(comments))


@router.post("/upload-image")
async def upload_community_image(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role("farmer")),
):
    url = await save_public_image(file, "community")
    return {"image_url": url}


@router.post(
    "/posts",
    response_model=CommunityPostOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency("community_post", 15, 60))],
)
def create_community_post(
    payload: CommunityPostCreate,
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    category = db.get(PostCategory, payload.category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post category not found.")

    post = CommunityPost(
        author_id=current_user.id,
        category_id=payload.category_id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        image_url=payload.image_url,
        is_active=True,
    )
    db.add(post)
    db.commit()

    created = db.scalar(
        select(CommunityPost)
        .options(
            joinedload(CommunityPost.category),
            joinedload(CommunityPost.author).joinedload(User.farmer_profile),
        )
        .where(CommunityPost.id == post.id)
    )
    return serialize_post(created, liked_by_me=False)


@router.put("/posts/{post_id}", response_model=CommunityPostOut)
def update_community_post(
    post_id: int,
    payload: CommunityPostUpdate,
    current_user: User = Depends(require_role("farmer")),
    db: Session = Depends(get_db),
):
    post = db.scalar(
        select(CommunityPost)
        .options(
            joinedload(CommunityPost.category),
            joinedload(CommunityPost.author).joinedload(User.farmer_profile),
        )
        .where(CommunityPost.id == post_id, CommunityPost.is_active.is_(True))
    )
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    if post.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own posts.")

    if payload.category_id is not None:
        cat = db.get(PostCategory, payload.category_id)
        if not cat:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post category not found.")
        post.category_id = payload.category_id
    if payload.title is not None:
        post.title = payload.title.strip()
    if payload.description is not None:
        post.description = payload.description.strip()
    if payload.image_url is not None:
        post.image_url = payload.image_url

    db.commit()
    db.refresh(post)
    updated = db.scalar(
        select(CommunityPost)
        .options(
            joinedload(CommunityPost.category),
            joinedload(CommunityPost.author).joinedload(User.farmer_profile),
        )
        .where(CommunityPost.id == post.id)
    )
    return serialize_post(updated)


@router.delete("/posts/{post_id}", response_model=MessageResponse)
def delete_community_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.scalar(
        select(CommunityPost).where(CommunityPost.id == post_id, CommunityPost.is_active.is_(True))
    )
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    if current_user.role != "admin" and post.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this post.")

    post.is_active = False
    db.commit()
    return MessageResponse(message="Community post removed.")


@router.post("/posts/{post_id}/toggle-like")
def toggle_like_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.scalar(
        select(CommunityPost).where(CommunityPost.id == post_id, CommunityPost.is_active.is_(True))
    )
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")

    existing = db.scalar(
        select(PostLike).where(PostLike.post_id == post.id, PostLike.user_id == current_user.id)
    )
    if existing:
        db.delete(existing)
        post.likes_count = max(0, post.likes_count - 1)
        liked = False
    else:
        db.add(PostLike(post_id=post.id, user_id=current_user.id))
        post.likes_count += 1
        liked = True

    db.commit()
    return {"post_id": post.id, "liked": liked, "likes_count": post.likes_count}


@router.post(
    "/posts/{post_id}/comments",
    response_model=PostCommentOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency("community_comment", 30, 60))],
)
def add_comment(
    post_id: int,
    payload: PostCommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.scalar(
        select(CommunityPost).where(CommunityPost.id == post_id, CommunityPost.is_active.is_(True))
    )
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")

    if payload.parent_comment_id is not None:
        parent = db.scalar(
            select(PostComment).where(
                PostComment.id == payload.parent_comment_id,
                PostComment.post_id == post.id,
                PostComment.is_active.is_(True),
            )
        )
        if not parent:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Parent comment not found.")

    comment = PostComment(
        post_id=post.id,
        author_id=current_user.id,
        parent_comment_id=payload.parent_comment_id,
        content=payload.content.strip(),
        is_active=True,
    )
    db.add(comment)
    post.comments_count += 1

    if post.author_id != current_user.id:
        create_notification(
            db,
            user_id=post.author_id,
            notif_type="community_comment",
            title="New Reply on Your Discussion",
            message=f"{current_user.full_name} commented on '{post.title[:60]}'.",
            link_url=f"/community/{post.id}",
        )

    db.commit()

    created = db.scalar(
        select(PostComment)
        .options(
            joinedload(PostComment.author).joinedload(User.farmer_profile),
            joinedload(PostComment.author).joinedload(User.customer_profile),
        )
        .where(PostComment.id == comment.id)
    )
    author = created.author
    fp = author.farmer_profile
    cp = author.customer_profile
    return PostCommentOut(
        id=created.id,
        post_id=created.post_id,
        author_id=created.author_id,
        author_name=author.full_name,
        author_role=author.role,
        author_is_verified=bool(fp.is_verified) if fp else False,
        author_profile_image_url=fp.profile_image_url if fp else (cp.profile_image_url if cp else None),
        parent_comment_id=created.parent_comment_id,
        content=created.content,
        created_at=created.created_at,
        replies=[],
    )


@router.delete("/comments/{comment_id}", response_model=MessageResponse)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    comment = db.scalar(
        select(PostComment).where(PostComment.id == comment_id, PostComment.is_active.is_(True))
    )
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found.")
    if current_user.role != "admin" and comment.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this comment.")

    comment.is_active = False
    post = db.get(CommunityPost, comment.post_id)
    if post:
        post.comments_count = max(0, post.comments_count - 1)
    db.commit()
    return MessageResponse(message="Comment removed.")


@router.post(
    "/reports",
    response_model=ReportOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency("reports", 10, 60))],
)
def submit_report(
    payload: ReportCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = Report(
        reporter_id=current_user.id,
        target_type=payload.target_type,
        target_id=payload.target_id,
        reason=payload.reason.strip(),
        details=payload.details.strip() if payload.details else None,
        status="pending",
    )
    db.add(report)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already reported this item.",
        )

    db.refresh(report)
    return ReportOut(
        id=report.id,
        reporter_id=report.reporter_id,
        reporter_name=current_user.full_name,
        target_type=report.target_type,
        target_id=report.target_id,
        reason=report.reason,
        details=report.details,
        status=report.status,
        resolved_by=report.resolved_by,
        resolution_notes=report.resolution_notes,
        created_at=report.created_at,
    )
