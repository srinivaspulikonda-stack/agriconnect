from typing import List, Optional

from app.models import (
    CommunityPost,
    CustomerProfile,
    FarmerProfile,
    FarmerVerification,
    Order,
    PostComment,
    Product,
    Review,
    User,
)
from app.schemas.auth import UserOut
from app.schemas.community import CommunityPostOut, PostCommentOut
from app.schemas.interaction import ReviewOut
from app.schemas.order import OrderItemOut, OrderOut, OrderStatusHistoryOut
from app.schemas.product import ProductFarmerSummary, ProductOut
from app.schemas.profile import CustomerProfileOut, FarmerProfileOut, VerificationOut


def serialize_user(user: User) -> UserOut:
    is_verified_farmer = False
    verification_status = None
    profile_image_url = None
    if user.role == "farmer" and user.farmer_profile:
        is_verified_farmer = bool(user.farmer_profile.is_verified)
        verification_status = user.farmer_profile.verification_status
        profile_image_url = user.farmer_profile.profile_image_url
    elif user.role == "customer" and user.customer_profile:
        profile_image_url = user.customer_profile.profile_image_url

    return UserOut(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        mobile_number=user.mobile_number,
        role=user.role,
        is_active=user.is_active,
        is_suspended=user.is_suspended,
        preferred_language=user.preferred_language,
        is_verified_farmer=is_verified_farmer,
        verification_status=verification_status,
        profile_image_url=profile_image_url,
    )


def serialize_farmer_profile(user: User, fp: FarmerProfile) -> FarmerProfileOut:
    return FarmerProfileOut(
        id=fp.id,
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        mobile_number=user.mobile_number,
        state=fp.state,
        district=fp.district,
        village=fp.village,
        farm_address=fp.farm_address,
        profile_image_url=fp.profile_image_url,
        bio=fp.bio,
        verification_status=fp.verification_status,
        is_verified=fp.is_verified,
        average_rating=float(fp.average_rating or 0),
        total_reviews=fp.total_reviews,
        created_at=fp.created_at,
    )


def serialize_customer_profile(user: User, cp: CustomerProfile) -> CustomerProfileOut:
    return CustomerProfileOut(
        id=cp.id,
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        mobile_number=user.mobile_number,
        state=cp.state,
        district=cp.district,
        address=cp.address,
        profile_image_url=cp.profile_image_url,
        created_at=cp.created_at,
    )


def serialize_verification(fp: FarmerProfile, v: Optional[FarmerVerification]) -> VerificationOut:
    if not v:
        return VerificationOut(
            id=None,
            farmer_profile_id=fp.id,
            farmer_user_id=fp.user_id,
            farmer_name=fp.user.full_name if fp.user else "",
            mobile_number=fp.user.mobile_number if fp.user else "",
            farm_location=fp.farm_address,
            village=fp.village,
            district=fp.district,
            farming_experience="",
            type_of_farming="",
            has_identity_document=False,
            identity_document_mime=None,
            has_land_1b_document=False,
            land_1b_document_mime=None,
            farm_photo_urls=[],
            status=fp.verification_status,
            rejection_reason=None,
            admin_notes=None,
            submitted_at=None,
            reviewed_at=None,
        )
    return VerificationOut(
        id=v.id,
        farmer_profile_id=fp.id,
        farmer_user_id=fp.user_id,
        farmer_name=v.farmer_name,
        mobile_number=v.mobile_number,
        farm_location=v.farm_location,
        village=v.village,
        district=v.district,
        farming_experience=v.farming_experience,
        type_of_farming=v.type_of_farming,
        has_identity_document=bool(v.identity_document_ref),
        identity_document_mime=v.identity_document_mime,
        has_land_1b_document=bool(v.land_1b_document_ref),
        land_1b_document_mime=v.land_1b_document_mime,
        farm_photo_urls=v.farm_photo_urls or [],
        status=v.status,
        rejection_reason=v.rejection_reason,
        admin_notes=v.admin_notes,
        submitted_at=v.submitted_at,
        reviewed_at=v.reviewed_at,
    )


def serialize_product(product: Product) -> ProductOut:
    farmer = product.farmer
    fp = farmer.farmer_profile
    return ProductOut(
        id=product.id,
        farmer_id=product.farmer_id,
        category_id=product.category_id,
        category_name=product.category.name if product.category else "",
        name=product.name,
        description=product.description,
        image_url=product.image_url,
        price=float(product.price),
        price_unit=product.price_unit,
        available_quantity=float(product.available_quantity),
        quantity_unit=product.quantity_unit,
        harvest_date=product.harvest_date,
        state=product.state,
        district=product.district,
        village=product.village,
        product_location=product.product_location,
        availability_status=product.availability_status,
        is_active=product.is_active,
        created_at=product.created_at,
        updated_at=product.updated_at,
        farmer=ProductFarmerSummary(
            user_id=farmer.id,
            full_name=farmer.full_name,
            state=fp.state if fp else product.state,
            district=fp.district if fp else product.district,
            village=fp.village if fp else product.village,
            is_verified=bool(fp.is_verified) if fp else False,
            average_rating=float(fp.average_rating or 0) if fp else 0.0,
            total_reviews=fp.total_reviews if fp else 0,
            profile_image_url=fp.profile_image_url if fp else None,
            bio=fp.bio if fp else None,
        ),
    )


def serialize_order(order: Order) -> OrderOut:
    fp = order.farmer.farmer_profile if order.farmer else None
    farmer_loc = f"{fp.village}, {fp.district}, {fp.state}" if fp else ""
    return OrderOut(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        customer_name=order.customer.full_name if order.customer else "",
        farmer_id=order.farmer_id,
        farmer_name=order.farmer.full_name if order.farmer else "",
        farmer_location=farmer_loc,
        delivery_name=order.delivery_name,
        delivery_mobile=order.delivery_mobile,
        delivery_state=order.delivery_state,
        delivery_district=order.delivery_district,
        delivery_address=order.delivery_address,
        delivery_notes=order.delivery_notes,
        payment_method=order.payment_method,
        payment_status=order.payment_status,
        subtotal_amount=float(order.subtotal_amount),
        total_amount=float(order.total_amount),
        status=order.status,
        rejection_reason=order.rejection_reason,
        cancellation_reason=order.cancellation_reason,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[
            OrderItemOut(
                id=item.id,
                product_id=item.product_id,
                product_name_snapshot=item.product_name_snapshot,
                unit_price_snapshot=float(item.unit_price_snapshot),
                price_unit_snapshot=item.price_unit_snapshot,
                quantity=float(item.quantity),
                quantity_unit_snapshot=item.quantity_unit_snapshot,
                line_total=float(item.line_total),
                image_url=item.product.image_url if item.product else None,
            )
            for item in order.items
        ],
        status_history=[
            OrderStatusHistoryOut(
                id=h.id,
                status=h.status,
                changed_by=h.changed_by,
                changed_by_name=h.changer.full_name if h.changer else "",
                notes=h.notes,
                created_at=h.created_at,
            )
            for h in order.status_history
        ],
    )


def serialize_post(post: CommunityPost, liked_by_me: bool = False) -> CommunityPostOut:
    author = post.author
    fp = author.farmer_profile if author else None
    loc = f"{fp.village}, {fp.district}, {fp.state}" if fp else ""
    return CommunityPostOut(
        id=post.id,
        author_id=post.author_id,
        author_name=author.full_name if author else "",
        author_location=loc,
        author_profile_image_url=fp.profile_image_url if fp else None,
        author_is_verified=bool(fp.is_verified) if fp else False,
        category_id=post.category_id,
        category_name=post.category.name if post.category else "",
        requires_pesticide_disclaimer=bool(post.category.requires_pesticide_disclaimer) if post.category else False,
        title=post.title,
        description=post.description,
        image_url=post.image_url,
        likes_count=post.likes_count,
        comments_count=post.comments_count,
        liked_by_me=liked_by_me,
        is_active=post.is_active,
        created_at=post.created_at,
        updated_at=post.updated_at,
    )


def build_comment_tree(comments: List[PostComment]) -> List[PostCommentOut]:
    nodes = {}
    roots: List[PostCommentOut] = []
    for c in comments:
        if not c.is_active:
            continue
        author = c.author
        fp = author.farmer_profile if author else None
        cp = author.customer_profile if author else None
        img = fp.profile_image_url if fp else (cp.profile_image_url if cp else None)
        nodes[c.id] = PostCommentOut(
            id=c.id,
            post_id=c.post_id,
            author_id=c.author_id,
            author_name=author.full_name if author else "",
            author_role=author.role if author else "",
            author_is_verified=bool(fp.is_verified) if fp else False,
            author_profile_image_url=img,
            parent_comment_id=c.parent_comment_id,
            content=c.content,
            created_at=c.created_at,
            replies=[],
        )
    for c in comments:
        if c.id not in nodes:
            continue
        node = nodes[c.id]
        if c.parent_comment_id and c.parent_comment_id in nodes:
            nodes[c.parent_comment_id].replies.append(node)
        else:
            roots.append(node)
    return roots


def serialize_review(review: Review) -> ReviewOut:
    return ReviewOut(
        id=review.id,
        order_id=review.order_id,
        customer_id=review.customer_id,
        customer_name=review.customer.full_name if review.customer else "",
        farmer_id=review.farmer_id,
        farmer_name=review.farmer.full_name if review.farmer else "",
        product_id=review.product_id,
        product_name=review.product.name if review.product else "",
        rating=review.rating,
        description=review.description,
        is_active=review.is_active,
        created_at=review.created_at,
        updated_at=review.updated_at,
    )
