"""Populate realistic sample farmers, customers, products, orders, community posts, messages, and reviews."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import random
import uuid

from PIL import Image, ImageDraw, ImageFont
from sqlalchemy import select

from app.config import get_settings
from app.database import SessionLocal
from app.models import (
    Cart,
    CommunityPost,
    Conversation,
    CustomerProfile,
    FarmerProfile,
    FarmerVerification,
    Message,
    Notification,
    Order,
    OrderItem,
    OrderStatusHistory,
    PostCategory,
    PostComment,
    PostLike,
    Product,
    ProductCategory,
    Report,
    Review,
    User,
)
from app.routers.reviews import recalculate_farmer_rating
from app.scripts.seed import seed_admin, seed_categories
from app.security.auth_security import hash_password


def _load_font(size: int):
    for candidate in (
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ):
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _create_badge_image(folder: str, title: str, subtitle: str, bg_top: tuple, bg_bottom: tuple) -> str:
    settings = get_settings()
    out_dir = settings.public_upload_path / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.png"
    target = out_dir / filename

    w, h = 640, 420
    img = Image.new("RGB", (w, h), bg_top)
    draw = ImageDraw.Draw(img)

    # Smooth vertical gradient
    for y in range(h):
        ratio = y / max(1, h - 1)
        r = int(bg_top[0] * (1 - ratio) + bg_bottom[0] * ratio)
        g = int(bg_top[1] * (1 - ratio) + bg_bottom[1] * ratio)
        b = int(bg_top[2] * (1 - ratio) + bg_bottom[2] * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    # Decorative agricultural circle emblem
    draw.ellipse([245, 70, 395, 220], fill=(255, 255, 255), outline=(220, 252, 231), width=6)
    draw.ellipse([275, 100, 365, 190], fill=bg_top)
    draw.polygon([(320, 112), (350, 152), (320, 178), (290, 152)], fill=(240, 253, 244))

    title_font = _load_font(30)
    sub_font = _load_font(19)
    draw.text((w // 2, 265), title[:34], fill=(255, 255, 255), font=title_font, anchor="mm")
    draw.text((w // 2, 315), subtitle[:48], fill=(220, 252, 231), font=sub_font, anchor="mm")

    img.save(target, format="PNG")
    return f"/uploads/{folder}/{filename}"


def _create_private_pdf() -> str:
    settings = get_settings()
    settings.private_doc_path.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.pdf"
    (settings.private_doc_path / filename).write_bytes(
        b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF"
    )
    return f"private://{filename}"


def seed_demo_data() -> None:
    db = SessionLocal()
    try:
        seed_categories(db)
        seed_admin(db)

        if db.scalar(select(User).where(User.email == "ramesh.farmer@agri.in")):
            print("Demo data already exists in database.")
            return

        admin = db.scalar(select(User).where(User.role == "admin"))
        now = datetime.now(timezone.utc)

        # 1. Create Farmers (4 verified, 1 pending verification, 1 rejected)
        farmers_spec = [
            {
                "full_name": "Ramesh Naidu",
                "email": "ramesh.farmer@agri.in",
                "mobile": "9848011101",
                "state": "Andhra Pradesh",
                "district": "Guntur",
                "village": "Mangalagiri",
                "farm_address": "Survey 42/A, Green Canal Road, Mangalagiri",
                "bio": "Third-generation vegetable and spice grower practicing natural mulching and drip irrigation.",
                "exp": "14 years",
                "type": "Organic Vegetables & Spices",
                "status": "approved",
                "colors": ((21, 128, 61), (20, 83, 45)),
            },
            {
                "full_name": "Kavitha Reddy",
                "email": "kavitha.farmer@agri.in",
                "mobile": "9848011102",
                "state": "Telangana",
                "district": "Warangal",
                "village": "Parkal",
                "farm_address": "Plot 18, Red Soil Fields, Parkal",
                "bio": "Specializing in traditional millets, turmeric, and chemical-free pulses.",
                "exp": "9 years",
                "type": "Millets, Pulses & Turmeric",
                "status": "approved",
                "colors": ((22, 101, 52), (6, 95, 70)),
            },
            {
                "full_name": "Venkateswara Rao",
                "email": "venkat.farmer@agri.in",
                "mobile": "9848011103",
                "state": "Andhra Pradesh",
                "district": "East Godavari",
                "village": "Kadiyam",
                "farm_address": "Godavari Orchard Road, Kadiyam",
                "bio": "Orchard fruit and fresh flower cultivator supplying directly from Kadiyam nurseries.",
                "exp": "18 years",
                "type": "Orchard Fruits & Floriculture",
                "status": "approved",
                "colors": ((5, 150, 105), (17, 94, 89)),
            },
            {
                "full_name": "Suresh Goud",
                "email": "suresh.farmer@agri.in",
                "mobile": "9848011104",
                "state": "Telangana",
                "district": "Nizamabad",
                "village": "Bodhan",
                "farm_address": "Sy No 112, Nizamsagar Road, Bodhan",
                "bio": "Growing aromatic sona masoori paddy, jaggery, and pure farm honey.",
                "exp": "11 years",
                "type": "Grains & Allied Produce",
                "status": "approved",
                "colors": ((101, 163, 13), (63, 98, 18)),
            },
            {
                "full_name": "Padma Kumari",
                "email": "padma.pending@agri.in",
                "mobile": "9848011105",
                "state": "Andhra Pradesh",
                "district": "Krishna",
                "village": "Nuzvid",
                "farm_address": "Mango Orchard Lane 4, Nuzvid",
                "bio": "Nuzvid mango and vegetable farmer awaiting verification approval.",
                "exp": "7 years",
                "type": "Fruits & Vegetables",
                "status": "pending",
                "colors": ((217, 119, 6), (146, 64, 14)),
            },
        ]

        farmer_users = []
        farmer_pw_hash = hash_password("Farmer@123")
        for spec in farmers_spec:
            avatar = _create_badge_image(
                "farmer_profiles",
                spec["full_name"],
                f"{spec['village']}, {spec['district']}",
                spec["colors"][0],
                spec["colors"][1],
            )
            u = User(
                full_name=spec["full_name"],
                email=spec["email"],
                mobile_number=spec["mobile"],
                password_hash=farmer_pw_hash,
                role="farmer",
                is_active=True,
                is_suspended=False,
                preferred_language="en",
            )
            db.add(u)
            db.flush()
            fp = FarmerProfile(
                user_id=u.id,
                state=spec["state"],
                district=spec["district"],
                village=spec["village"],
                farm_address=spec["farm_address"],
                profile_image_url=avatar,
                bio=spec["bio"],
                verification_status=spec["status"],
                is_verified=(spec["status"] == "approved"),
            )
            db.add(fp)
            db.flush()

            farm_photo = _create_badge_image(
                "farm_photos",
                f"{spec['full_name']} Farm",
                spec["type"],
                spec["colors"][0],
                spec["colors"][1],
            )
            ver = FarmerVerification(
                farmer_profile_id=fp.id,
                farmer_name=spec["full_name"],
                mobile_number=spec["mobile"],
                farm_location=spec["farm_address"],
                village=spec["village"],
                district=spec["district"],
                farming_experience=spec["exp"],
                type_of_farming=spec["type"],
                identity_document_ref=_create_private_pdf(),
                identity_document_mime="application/pdf",
                land_1b_document_ref=_create_private_pdf(),
                land_1b_document_mime="application/pdf",
                farm_photo_urls=[farm_photo],
                status=spec["status"],
                reviewed_by=admin.id if spec["status"] == "approved" and admin else None,
                reviewed_at=now - timedelta(days=5) if spec["status"] == "approved" else None,
                submitted_at=now - timedelta(days=6),
            )
            db.add(ver)
            farmer_users.append((u, fp))

        # 2. Create Customers (3 customers)
        customers_spec = [
            {
                "full_name": "Ananya Sharma",
                "email": "ananya.customer@agri.in",
                "mobile": "9123450001",
                "state": "Telangana",
                "district": "Hyderabad",
                "address": "Flat 402, Kondapur Main Road, Hyderabad",
            },
            {
                "full_name": "Karthikeya Varma",
                "email": "karthik.customer@agri.in",
                "mobile": "9123450002",
                "state": "Andhra Pradesh",
                "district": "Vijayawada",
                "address": "Door 12-4, Benz Circle, Vijayawada",
            },
            {
                "full_name": "Meenakshi Iyer",
                "email": "meenakshi.customer@agri.in",
                "mobile": "9123450003",
                "state": "Telangana",
                "district": "Secunderabad",
                "address": "Plot 88, Sainikpuri, Secunderabad",
            },
        ]
        customer_users = []
        cust_pw_hash = hash_password("Customer@123")
        for cspec in customers_spec:
            cu = User(
                full_name=cspec["full_name"],
                email=cspec["email"],
                mobile_number=cspec["mobile"],
                password_hash=cust_pw_hash,
                role="customer",
                is_active=True,
                is_suspended=False,
                preferred_language="en",
            )
            db.add(cu)
            db.flush()
            cp = CustomerProfile(
                user_id=cu.id,
                state=cspec["state"],
                district=cspec["district"],
                address=cspec["address"],
            )
            db.add(cp)
            db.add(Cart(customer_id=cu.id))
            customer_users.append(cu)

        db.flush()

        # 3. Create Products across all 8 categories
        cats = {c.name: c for c in db.scalars(select(ProductCategory)).all()}
        products_spec = [
            (0, "Vegetables", "Fresh Organic Roma Tomatoes", "Sun-ripened red tomatoes cultivated with vermicompost and zero synthetic sprays.", 42.0, "per kg", 120.0, "kg", 1, ((220, 38, 38), (153, 27, 27))),
            (0, "Spices", "Guntur Teja Red Chillies", "Sun-dried whole Guntur Teja red chillies known for rich color and bold heat.", 240.0, "per kg", 65.0, "kg", 4, ((185, 28, 28), (127, 29, 29))),
            (0, "Vegetables", "Crisp Green Okra (Bhindi)", "Tender morning-harvested okra ideal for daily cooking.", 55.0, "per kg", 80.0, "kg", 0, ((21, 128, 61), (20, 83, 45))),
            (1, "Millets", "Unpolished Foxtail Millet (Korralu)", "Traditional rain-fed foxtail millet rich in fiber and minerals.", 95.0, "per kg", 150.0, "kg", 10, ((180, 83, 9), (120, 53, 15))),
            (1, "Pulses", "Organic Toor Dal (Red Gram)", "Stone-milled unpolished red gram dal directly from Warangal farms.", 145.0, "per kg", 90.0, "kg", 14, ((217, 119, 6), (146, 64, 14))),
            (1, "Spices", "High-Curcumin Lakadong Turmeric", "Aromatic sun-cured farm turmeric powder packed fresh in small batches.", 280.0, "per kg", 45.0, "kg", 7, ((202, 138, 4), (133, 77, 14))),
            (2, "Fruits", "Sweet Banganapalli Mangoes", "Naturally tree-ripened carbide-free Banganapalli mangoes.", 110.0, "per kg", 200.0, "kg", 2, ((234, 179, 8), (161, 98, 7))),
            (2, "Flowers", "Fresh Kadiyam Marigold Garlands", "Bright golden marigold blooms harvested early morning for festivals and events.", 75.0, "per kg", 50.0, "kg", 0, ((234, 88, 12), (154, 52, 18))),
            (2, "Fruits", "Fresh Chakkarakeli Bananas", "Sweet Godavari valley Chakkarakeli bananas harvested in bunches.", 65.0, "per dozen", 90.0, "dozen", 1, ((101, 163, 13), (63, 98, 18))),
            (3, "Grains", "Aged Sona Masoori Raw Rice", "Naturally aged lightweight aromatic Sona Masoori rice directly from Bodhan.", 62.0, "per kg", 400.0, "kg", 30, ((22, 163, 74), (21, 128, 61))),
            (3, "Other Agricultural Products", "Raw Multiflora Forest Honey", "Unheated raw farm honey harvested ethically from Bodhan apiaries.", 460.0, "per bottle", 35.0, "bottle (500g)", 12, ((180, 83, 9), (113, 63, 18))),
            (3, "Millets", "Finger Millet (Ragi) Grain", "Nutrient-dense whole finger millet cleaned and sun-dried on tarps.", 68.0, "per kg", 180.0, "kg", 20, ((124, 45, 18), (67, 20, 7))),
        ]

        created_products = []
        for f_idx, cat_name, name, desc, price, p_unit, qty, q_unit, days_ago, cols in products_spec:
            farmer_u, fp = farmer_users[f_idx]
            img_url = _create_badge_image("products", name, f"₹{price:.0f} {p_unit} • {fp.district}", cols[0], cols[1])
            p = Product(
                farmer_id=farmer_u.id,
                category_id=cats[cat_name].id,
                name=name,
                description=desc,
                image_url=img_url,
                price=Decimal(str(price)),
                price_unit=p_unit,
                available_quantity=Decimal(str(qty)),
                quantity_unit=q_unit,
                harvest_date=date.today() - timedelta(days=days_ago),
                state=fp.state,
                district=fp.district,
                village=fp.village,
                product_location=f"{fp.village}, {fp.district}, {fp.state}",
                availability_status="available",
                is_active=True,
            )
            db.add(p)
            created_products.append(p)
        db.flush()

        # 4. Create Realistic Orders (Delivered, Shipped, Accepted, Pending) & Reviews
        orders_spec = [
            (customer_users[0], created_products[0], 5, "delivered", "Cash on Delivery completed seamlessly."),
            (customer_users[0], created_products[3], 4, "delivered", "Delivered to Kondapur address."),
            (customer_users[1], created_products[6], 6, "delivered", "Handed over fresh mangoes directly."),
            (customer_users[1], created_products[9], 10, "shipped", "Dispatched via local farm transport."),
            (customer_users[2], created_products[1], 2, "accepted", "Packing sun-dried Guntur chillies."),
            (customer_users[2], created_products[10], 2, "pending", "Order placed via COD."),
        ]

        delivered_records = []
        for idx, (cust, prod, qty, status_val, note) in enumerate(orders_spec, start=1):
            unit_p = Decimal(str(prod.price))
            q_dec = Decimal(str(qty))
            total = (unit_p * q_dec).quantize(Decimal("0.01"))
            order_num = f"SFC-DEMO-{1000 + idx}"
            cp = db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == cust.id))
            order = Order(
                order_number=order_num,
                customer_id=cust.id,
                farmer_id=prod.farmer_id,
                delivery_name=cust.full_name,
                delivery_mobile=cust.mobile_number,
                delivery_state=cp.state,
                delivery_district=cp.district,
                delivery_address=cp.address,
                payment_method="cod",
                payment_status="paid" if status_val == "delivered" else "pending",
                subtotal_amount=total,
                total_amount=total,
                status=status_val,
            )
            db.add(order)
            db.flush()
            oi = OrderItem(
                order_id=order.id,
                product_id=prod.id,
                product_name_snapshot=prod.name,
                unit_price_snapshot=unit_p,
                price_unit_snapshot=prod.price_unit,
                quantity=q_dec,
                quantity_unit_snapshot=prod.quantity_unit,
                line_total=total,
            )
            db.add(oi)
            db.add(
                OrderStatusHistory(
                    order_id=order.id,
                    status="pending",
                    changed_by=cust.id,
                    notes="Order placed via COD.",
                )
            )
            if status_val != "pending":
                db.add(
                    OrderStatusHistory(
                        order_id=order.id,
                        status=status_val,
                        changed_by=prod.farmer_id,
                        notes=note,
                    )
                )
            if status_val == "delivered":
                delivered_records.append((order, oi, cust, prod))

        db.flush()

        review_texts = [
            (5, "Incredibly fresh, juicy tomatoes! Much better than supermarket produce."),
            (5, "Cleanly packed unpolished foxtail millet. Will definitely reorder."),
            (4, "Sweet and naturally ripened Banganapalli mangoes directly from the orchard."),
        ]
        for (order, oi, cust, prod), (rating_val, r_desc) in zip(delivered_records, review_texts):
            db.add(
                Review(
                    order_id=order.id,
                    order_item_id=oi.id,
                    customer_id=cust.id,
                    farmer_id=prod.farmer_id,
                    product_id=prod.id,
                    rating=rating_val,
                    description=r_desc,
                    is_active=True,
                )
            )
        db.flush()
        for fu, _ in farmer_users:
            recalculate_farmer_rating(db, fu.id)

        # 5. Create Community Posts, Comments, Replies, Likes & 1 Sample Report
        post_cats = {c.name: c for c in db.scalars(select(PostCategory)).all()}
        posts_spec = [
            (
                farmer_users[0][0],
                "Crop Diseases",
                "Yellow spots appearing on my tomato plants",
                "Yellow spots appearing on the lower leaves of my 45-day tomato plants after recent humidity. Has anyone experienced this early blight pattern? Please share organic or field-tested suggestions.",
                True,
                ((202, 138, 4), (21, 128, 61)),
            ),
            (
                farmer_users[1][0],
                "Pesticide Information",
                "Safe neem oil spray timing for chilli thrips",
                "Sharing our experience spraying cold-pressed neem kernel extract during late evening hours to avoid harming honeybees. Always follow official product dilution labels.",
                False,
                ((21, 128, 61), (15, 118, 110)),
            ),
            (
                farmer_users[2][0],
                "Irrigation",
                "Drip irrigation water savings in orchard cultivation",
                "Switching to inline drip lines reduced our summer water usage by nearly 40% while keeping fruit size uniform across the orchard.",
                True,
                ((2, 132, 199), (3, 105, 161)),
            ),
            (
                farmer_users[3][0],
                "Organic Farming",
                "Preparing Jeevamrutham for paddy soil health",
                "Using cow dung, urine, jaggery, and pulse flour fermented for 48 hours boosted earthworm activity across our Bodhan paddy fields.",
                False,
                ((22, 163, 74), (20, 83, 45)),
            ),
        ]

        created_posts = []
        for author, cat_name, title, desc, with_img, cols in posts_spec:
            img_url = _create_badge_image("community", title[:28], cat_name, cols[0], cols[1]) if with_img else None
            post = CommunityPost(
                author_id=author.id,
                category_id=post_cats[cat_name].id,
                title=title,
                description=desc,
                image_url=img_url,
                is_active=True,
                likes_count=0,
                comments_count=0,
            )
            db.add(post)
            created_posts.append(post)
        db.flush()

        # Likes & nested comments on first post
        for liker in [farmer_users[1][0], farmer_users[2][0], customer_users[0]]:
            db.add(PostLike(post_id=created_posts[0].id, user_id=liker.id))
            created_posts[0].likes_count += 1
        db.add(PostLike(post_id=created_posts[2].id, user_id=farmer_users[0][0].id))
        created_posts[2].likes_count += 1

        c1 = PostComment(
            post_id=created_posts[0].id,
            author_id=farmer_users[1][0].id,
            content="Remove the affected bottom leaves early in the morning and improve spacing for airflow.",
            is_active=True,
        )
        db.add(c1)
        db.flush()
        c2 = PostComment(
            post_id=created_posts[0].id,
            author_id=farmer_users[0][0].id,
            parent_comment_id=c1.id,
            content="Thank you Kavitha garu! Pruned the lower leaves today and reduced overhead watering.",
            is_active=True,
        )
        db.add(c2)
        created_posts[0].comments_count = 2

        # 6. Direct Messaging Conversations
        conv = Conversation(
            customer_id=customer_users[0].id,
            farmer_id=farmer_users[0][0].id,
            product_id=created_products[0].id,
            last_message_at=now - timedelta(minutes=25),
        )
        db.add(conv)
        db.flush()
        db.add_all(
            [
                Message(
                    conversation_id=conv.id,
                    sender_id=customer_users[0].id,
                    content="Hello Ramesh garu, are the organic Roma tomatoes harvested today?",
                    is_read=True,
                    read_at=now - timedelta(minutes=30),
                ),
                Message(
                    conversation_id=conv.id,
                    sender_id=farmer_users[0][0].id,
                    content="Namaste Ananya! Yes, harvested fresh at 6 AM this morning in Mangalagiri.",
                    is_read=False,
                ),
            ]
        )

        # 7. Notifications & 1 Sample Report for Admin queue
        db.add_all(
            [
                Notification(
                    user_id=farmer_users[0][0].id,
                    type="verification_approved",
                    title="Farmer Verification Approved!",
                    message="Your farmer profile is verified. Your listings display the Verified Farmer badge.",
                    link_url="/farmer/products",
                    is_read=False,
                ),
                Notification(
                    user_id=customer_users[0].id,
                    type="new_message",
                    title="New Message from Ramesh Naidu",
                    message="Namaste Ananya! Yes, harvested fresh at 6 AM this morning in Mangalagiri.",
                    link_url=f"/customer/messages?conversation={conv.id}",
                    is_read=False,
                ),
            ]
        )
        if admin:
            db.add(
                Notification(
                    user_id=admin.id,
                    type="verification_submitted",
                    title="Pending Verification: Padma Kumari",
                    message="Padma Kumari (Krishna district) submitted verification documents for review.",
                    link_url="/admin/verifications",
                    is_read=False,
                )
            )
        db.add(
            Report(
                reporter_id=customer_users[1].id,
                target_type="community_post",
                target_id=created_posts[1].id,
                reason="Routine moderation check on dosage guideline clarity",
                details="Please verify label advisory visibility.",
                status="pending",
            )
        )

        db.commit()
        print("Demo data seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
