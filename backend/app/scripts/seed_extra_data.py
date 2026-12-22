"""Idempotently populate expanded realistic farmers, customers, produce, orders, reviews, and community posts."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path

from sqlalchemy import select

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
    Review,
    User,
)
from app.routers.reviews import recalculate_farmer_rating
from app.scripts.seed import seed_admin, seed_categories
from app.scripts.seed_demo import _create_private_pdf
from app.security.auth_security import hash_password


MANIFEST_PATH = Path(__file__).resolve().parent / "extra_image_manifest.json"


EXTRA_FARMERS = [
    {
        "full_name": "Lakshmi Narayana",
        "email": "lakshmi.farmer@agri.in",
        "mobile": "9848011106",
        "state": "Andhra Pradesh",
        "district": "Chittoor",
        "village": "Madanapalle",
        "farm_address": "Sy No. 214/B, Horsley Foothills Road, Madanapalle",
        "bio": "Highland horticulture farmer growing crimson Bhagwa pomegranates, bell peppers, guavas, and vine-fresh vegetables using drip fertigation.",
        "exp": "12 years",
        "type": "Horticulture & Vegetables",
        "status": "approved",
        "rejection_reason": None,
    },
    {
        "full_name": "Mallikarjun Patil",
        "email": "mallikarjun.farmer@agri.in",
        "mobile": "9848011107",
        "state": "Karnataka",
        "district": "Haveri",
        "village": "Byadgi",
        "farm_address": "Plot 9, Spice Growers Colony, Byadgi",
        "bio": "Spice and rain-fed pulse grower specializing in black peppercorns, whole coriander seeds, desi chickpeas, and unpolished moong.",
        "exp": "16 years",
        "type": "Spices & Rain-fed Pulses",
        "status": "approved",
        "rejection_reason": None,
    },
    {
        "full_name": "Saraswathi Devi",
        "email": "saraswathi.farmer@agri.in",
        "mobile": "9848011108",
        "state": "Tamil Nadu",
        "district": "Madurai",
        "village": "Thirumangalam",
        "farm_address": "Flower Valley Plot 14, Thirumangalam",
        "bio": "Floriculture and traditional nutrition grower cultivating fragrant Madurai jasmine buds, roses, moringa drumsticks, and cold-pressed oil.",
        "exp": "10 years",
        "type": "Floriculture & Traditional Crops",
        "status": "approved",
        "rejection_reason": None,
    },
    {
        "full_name": "Harish Chandra",
        "email": "harish.farmer@agri.in",
        "mobile": "9848011109",
        "state": "Telangana",
        "district": "Mahabubnagar",
        "village": "Jadcherla",
        "farm_address": "Sy No. 77, Millet Collective Farm, Jadcherla",
        "bio": "Dryland millet and natural sweetener collective promoter cultivating white jowar, bajra pearl millet, ginger, and cane jaggery.",
        "exp": "15 years",
        "type": "Millets & Natural Sweeteners",
        "status": "approved",
        "rejection_reason": None,
    },
    {
        "full_name": "Prabhakar Rao",
        "email": "prabhakar.pending@agri.in",
        "mobile": "9848011110",
        "state": "Karnataka",
        "district": "Belagavi",
        "village": "Gokak",
        "farm_address": "Canal Side Survey 19, Gokak",
        "bio": "Sugarcane and seasonal vegetable farmer awaiting document verification.",
        "exp": "8 years",
        "type": "Sugarcane & Vegetables",
        "status": "pending",
        "rejection_reason": None,
    },
    {
        "full_name": "Nagamani Bai",
        "email": "nagamani.rejected@agri.in",
        "mobile": "9848011111",
        "state": "Telangana",
        "district": "Khammam",
        "village": "Madhira",
        "farm_address": "Block C-5, Red Earth Plot, Madhira",
        "bio": "Vegetables and regional dryland grower preparing updated land records.",
        "exp": "6 years",
        "type": "Vegetables & Mixed Farming",
        "status": "rejected",
        "rejection_reason": "Uploaded 1B land extract scan is blurry; please re-upload a clear copy with visible survey number.",
    },
]

EXTRA_CUSTOMERS = [
    {
        "full_name": "Raghavendra Kulkarni",
        "email": "raghav.customer@agri.in",
        "mobile": "9123450004",
        "state": "Karnataka",
        "district": "Bengaluru",
        "address": "No. 24, 3rd Cross, Indiranagar, Bengaluru",
    },
    {
        "full_name": "Divya Deshmukh",
        "email": "divya.customer@agri.in",
        "mobile": "9123450005",
        "state": "Maharashtra",
        "district": "Pune",
        "address": "Flat 7B, Kothrud Enclave, Pune",
    },
    {
        "full_name": "Sai Prasad",
        "email": "sai.customer@agri.in",
        "mobile": "9123450006",
        "state": "Andhra Pradesh",
        "district": "Visakhapatnam",
        "address": "Plot 19, MVP Colony Sector 4, Visakhapatnam",
    },
]

EXTRA_PRODUCTS = [
    ("lakshmi.farmer@agri.in", "Fruits", "Bhagwa Red Pomegranates", "Sweet ruby-red Bhagwa pomegranates hand-picked at peak maturity with zero wax coating.", 155.0, "per kg", 140.0, "kg", 2),
    ("lakshmi.farmer@agri.in", "Vegetables", "Purple Glossy Brinjal (Eggplant)", "Fresh tender Madanapalle brinjals harvested at dawn, crisp seeds and thin glossy skin.", 48.0, "per kg", 95.0, "kg", 0),
    ("lakshmi.farmer@agri.in", "Fruits", "Nuzvid Allahabad Safeda Guavas", "Aromatic crisp-sweet orchard guavas rich in vitamin C, naturally tree-ripened.", 72.0, "per kg", 110.0, "kg", 1),
    ("lakshmi.farmer@agri.in", "Vegetables", "Fresh Bell Peppers (Mixed Capsicums)", "Thick-walled crunchy red, yellow, and green capsicums grown under shade-net beds.", 90.0, "per kg", 60.0, "kg", 1),
    ("mallikarjun.farmer@agri.in", "Spices", "Idukki Whole Black Peppercorns", "Bold sun-dried Malabar & Byadgi whole peppercorns packed with natural piperine aroma.", 640.0, "per kg", 40.0, "kg", 15),
    ("mallikarjun.farmer@agri.in", "Spices", "Whole Dry Coriander Seeds (Dhania)", "Fragrant golden harvest coriander seeds naturally cleaned without artificial polishing.", 165.0, "per kg", 85.0, "kg", 18),
    ("mallikarjun.farmer@agri.in", "Pulses", "Desi Kabuli & Brown Chickpeas", "Protein-rich farm-dried chickpeas cleaned and graded directly from Haveri plots.", 115.0, "per kg", 160.0, "kg", 20),
    ("mallikarjun.farmer@agri.in", "Pulses", "Whole Green Moong Dal", "Split and whole farm-fresh green gram grown organically in rotation with chillies.", 132.0, "per kg", 130.0, "kg", 12),
    ("saraswathi.farmer@agri.in", "Flowers", "Fresh Madurai Jasmine Buds", "Unopened morning-picked Madurai Malli jasmine buds packed in cool banana leaves.", 320.0, "per kg", 25.0, "kg", 0),
    ("saraswathi.farmer@agri.in", "Vegetables", "Tender Moringa Drumsticks", "Fleshy green farm drumsticks harvested fresh from irrigated Moringa oleifera groves.", 68.0, "per bunch", 75.0, "bunch", 1),
    ("saraswathi.farmer@agri.in", "Other Agricultural Products", "Wood-Pressed Groundnut Cooking Oil", "Traditional marachekku cold-pressed peanut oil extracted gently at low temperature.", 295.0, "per litre", 55.0, "litre", 5),
    ("saraswathi.farmer@agri.in", "Flowers", "Hand-Bunched Pink Rose Bouquets", "Dewey fragrant pink country roses bundled straight from Thirumangalam flower beds.", 120.0, "per bunch", 40.0, "bunch", 0),
    ("harish.farmer@agri.in", "Grains", "White Jowar (Sorghum) Whole Grain", "Clean sun-dried whole sorghum millet grain ideal for rotis and traditional bhakri.", 58.0, "per kg", 320.0, "kg", 22),
    ("harish.farmer@agri.in", "Millets", "Kambu Bajra (Pearl Millet)", "Wholesome iron-rich pearl millet harvested naturally in Jadcherla drylands.", 64.0, "per kg", 240.0, "kg", 25),
    ("harish.farmer@agri.in", "Other Agricultural Products", "Natural Chemical-Free Cane Jaggery", "Golden single-estate sugarcane jaggery blocks prepared without sulphur or whitening agents.", 85.0, "per kg", 175.0, "kg", 8),
    ("harish.farmer@agri.in", "Spices", "Fresh Farm Ginger Rhizomes", "Juicy aromatic organic ginger roots brushed clean with red soil trace freshness.", 130.0, "per kg", 70.0, "kg", 3),
]

EXTRA_POSTS = [
    (
        "lakshmi.farmer@agri.in",
        "Modern Farming",
        "Low-cost solar insect traps for brinjal and tomato plots",
        "We installed two yellow sticky pheromone and solar light traps per acre in Madanapalle. Fruit borer damage dropped dramatically within two weeks without spraying heavy chemicals.",
        True,
        "We added solar light traps beside our ridge gourd trellis too—cut fruit fly damage by half.",
    ),
    (
        "mallikarjun.farmer@agri.in",
        "Fertilizers",
        "Vermicompost vs poultry manure application schedule before sowing",
        "Sharing our basal soil nutrition split for chilli and chickpea plots: 2 tonnes well-decomposed vermicompost 15 days before transplanting gives steady root establishment without leaf burn.",
        False,
        "Agreed—applying cured vermicompost two weeks early keeps chilli seedlings steady without root heat stress.",
    ),
    (
        "saraswathi.farmer@agri.in",
        "Crop Cultivation",
        "Pruning jasmine bushes right after winter harvest for double flush",
        "Light pruning at 45 cm height followed by neem cake application and basin irrigation triggers synchronized bud burst in Madurai jasmine within 38 days.",
        True,
        "We prune in late January and mulch with coconut husk; the spring flush doubles flower weight.",
    ),
    (
        "harish.farmer@agri.in",
        "General Discussions",
        "Direct transport pooling among neighboring villages to reduce spoilage",
        "Four farmers from Jadcherla now share a single morning tempo to Hyderabad markets, saving nearly 35 percent per kg on freight and delivering fresher millets and produce.",
        False,
        "Count me in for the Tuesday morning tempo route toward Hyderabad Bowenpally yard!",
    ),
]


def load_image_manifest() -> dict:
    if not MANIFEST_PATH.exists():
        return {}
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def seed_extra_data() -> None:
    db = SessionLocal()
    try:
        seed_categories(db)
        seed_admin(db)
        manifest = load_image_manifest()
        admin = db.scalar(select(User).where(User.role == "admin"))
        now = datetime.now(timezone.utc)

        farmer_pw = hash_password("Farmer@123")
        cust_pw = hash_password("Customer@123")

        farmers_by_email: dict[str, tuple[User, FarmerProfile]] = {}
        for spec in EXTRA_FARMERS:
            u = db.scalar(select(User).where(User.email == spec["email"]))
            if not u:
                u = User(
                    full_name=spec["full_name"],
                    email=spec["email"],
                    mobile_number=spec["mobile"],
                    password_hash=farmer_pw,
                    role="farmer",
                    is_active=True,
                    is_suspended=False,
                    preferred_language="en",
                )
                db.add(u)
                db.flush()

            fp = db.scalar(select(FarmerProfile).where(FarmerProfile.user_id == u.id))
            if not fp:
                prof_entry = manifest.get("farmer_profiles", {}).get(spec["full_name"])
                fp = FarmerProfile(
                    user_id=u.id,
                    state=spec["state"],
                    district=spec["district"],
                    village=spec["village"],
                    farm_address=spec["farm_address"],
                    profile_image_url=prof_entry["path"] if prof_entry else None,
                    bio=spec["bio"],
                    verification_status=spec["status"],
                    is_verified=(spec["status"] == "approved"),
                    average_rating=Decimal("0.00"),
                    total_reviews=0,
                )
                db.add(fp)
                db.flush()

            ver = db.scalar(
                select(FarmerVerification).where(FarmerVerification.farmer_profile_id == fp.id)
            )
            if not ver:
                farm_entry = manifest.get("farm_photos", {}).get(f"{spec['full_name']} Farm")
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
                    farm_photo_urls=[farm_entry["path"]] if farm_entry else [],
                    status=spec["status"],
                    rejection_reason=spec["rejection_reason"],
                    reviewed_by=admin.id if (admin and spec["status"] != "pending") else None,
                    reviewed_at=now - timedelta(days=3) if spec["status"] != "pending" else None,
                    submitted_at=now - timedelta(days=4),
                )
                db.add(ver)

            farmers_by_email[spec["email"]] = (u, fp)

        db.flush()

        customers_by_email: dict[str, tuple[User, CustomerProfile]] = {}
        for cspec in EXTRA_CUSTOMERS:
            cu = db.scalar(select(User).where(User.email == cspec["email"]))
            if not cu:
                cu = User(
                    full_name=cspec["full_name"],
                    email=cspec["email"],
                    mobile_number=cspec["mobile"],
                    password_hash=cust_pw,
                    role="customer",
                    is_active=True,
                    is_suspended=False,
                    preferred_language="en",
                )
                db.add(cu)
                db.flush()
            cp = db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == cu.id))
            if not cp:
                cp = CustomerProfile(
                    user_id=cu.id,
                    state=cspec["state"],
                    district=cspec["district"],
                    address=cspec["address"],
                )
                db.add(cp)
            if not db.scalar(select(Cart).where(Cart.customer_id == cu.id)):
                db.add(Cart(customer_id=cu.id))
            customers_by_email[cspec["email"]] = (cu, cp)

        db.flush()

        cats = {c.name: c for c in db.scalars(select(ProductCategory)).all()}
        products_by_name: dict[str, Product] = {}
        for f_email, cat_name, name, desc, price, p_unit, qty, q_unit, days_ago in EXTRA_PRODUCTS:
            farmer_u, fp = farmers_by_email[f_email]
            p = db.scalar(
                select(Product).where(Product.farmer_id == farmer_u.id, Product.name == name)
            )
            if not p:
                p_entry = manifest.get("products", {}).get(name)
                p = Product(
                    farmer_id=farmer_u.id,
                    category_id=cats[cat_name].id,
                    name=name,
                    description=desc,
                    image_url=p_entry["path"] if p_entry else None,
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
            products_by_name[name] = p

        db.flush()

        orders_spec = [
            ("SFC-DEMO-2001", "raghav.customer@agri.in", "Bhagwa Red Pomegranates", 4, "delivered", "Packed fresh in ventilated crates and delivered.", 5, "Juicy ruby arils and super sweet taste. Straight from Chittoor orchard."),
            ("SFC-DEMO-2002", "divya.customer@agri.in", "Idukki Whole Black Peppercorns", 2, "delivered", "Delivered sealed burlap pouch via local courier.", 5, "Strong aroma and bold corns. Best whole pepper we have bought."),
            ("SFC-DEMO-2003", "sai.customer@agri.in", "Fresh Madurai Jasmine Buds", 3, "delivered", "Early morning express delivery completed.", 5, "Fragrant buds stayed fresh till evening ceremony."),
            ("SFC-DEMO-2004", "raghav.customer@agri.in", "Natural Chemical-Free Cane Jaggery", 5, "delivered", "COD completed neatly at gate.", 4, "Clean golden blocks with authentic sugarcane flavour and zero grit."),
            ("SFC-DEMO-2005", "divya.customer@agri.in", "Wood-Pressed Groundnut Cooking Oil", 2, "processing", "Filtering cold-pressed oil batch for dispatch.", None, None),
            ("SFC-DEMO-2006", "sai.customer@agri.in", "White Jowar (Sorghum) Whole Grain", 8, "accepted", "Weighing and stitching 8 kg grain sack.", None, None),
        ]

        for order_num, c_email, p_name, qty, status_val, note, rating_val, r_desc in orders_spec:
            if db.scalar(select(Order).where(Order.order_number == order_num)):
                continue
            cust, cp = customers_by_email[c_email]
            prod = products_by_name[p_name]
            unit_p = Decimal(str(prod.price))
            q_dec = Decimal(str(qty))
            total = (unit_p * q_dec).quantize(Decimal("0.01"))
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
            db.flush()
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
            if rating_val and r_desc:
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
        for fu, _ in farmers_by_email.values():
            recalculate_farmer_rating(db, fu.id)

        post_cats = {c.name: c for c in db.scalars(select(PostCategory)).all()}
        for author_email, cat_name, title, desc, with_img in EXTRA_POSTS:
            author, _ = farmers_by_email[author_email]
            existing_post = db.scalar(
                select(CommunityPost).where(CommunityPost.author_id == author.id, CommunityPost.title == title)
            )
            if existing_post:
                continue
            c_entry = manifest.get("community", {}).get(title) if with_img else None
            post = CommunityPost(
                author_id=author.id,
                category_id=post_cats[cat_name].id,
                title=title,
                description=desc,
                image_url=c_entry["path"] if c_entry else None,
                is_active=True,
                likes_count=2,
                comments_count=1,
            )
            db.add(post)
            db.flush()
            db.add(PostLike(post_id=post.id, user_id=farmers_by_email["lakshmi.farmer@agri.in"][0].id if author_email != "lakshmi.farmer@agri.in" else farmers_by_email["mallikarjun.farmer@agri.in"][0].id))
            db.add(PostLike(post_id=post.id, user_id=customers_by_email["raghav.customer@agri.in"][0].id))
            db.add(
                PostComment(
                    post_id=post.id,
                    author_id=farmers_by_email["harish.farmer@agri.in"][0].id if author_email != "harish.farmer@agri.in" else farmers_by_email["saraswathi.farmer@agri.in"][0].id,
                    content="Practical tip! We observed strong results with this schedule in our district too.",
                    is_active=True,
                )
            )

        # Direct conversation & notifications for extra farmers/customers
        raghav = customers_by_email["raghav.customer@agri.in"][0]
        lakshmi = farmers_by_email["lakshmi.farmer@agri.in"][0]
        existing_conv = db.scalar(
            select(Conversation).where(Conversation.customer_id == raghav.id, Conversation.farmer_id == lakshmi.id)
        )
        if not existing_conv:
            conv = Conversation(
                customer_id=raghav.id,
                farmer_id=lakshmi.id,
                product_id=products_by_name["Bhagwa Red Pomegranates"].id,
                last_message_at=now - timedelta(minutes=15),
            )
            db.add(conv)
            db.flush()
            db.add_all(
                [
                    Message(
                        conversation_id=conv.id,
                        sender_id=raghav.id,
                        content="Namaskaram Lakshmi garu, can you include two extra guavas with next week's pomegranate crate?",
                        is_read=True,
                        read_at=now - timedelta(minutes=18),
                    ),
                    Message(
                        conversation_id=conv.id,
                        sender_id=lakshmi.id,
                        content="Certainly Raghav garu! Our Allahabad Safeda trees just yielded a fresh sweet batch.",
                        is_read=False,
                    ),
                ]
            )
            db.add_all(
                [
                    Notification(
                        user_id=lakshmi.id,
                        type="new_review",
                        title="New 5-Star Customer Review",
                        message="Raghavendra Kulkarni rated Bhagwa Red Pomegranates 5 stars.",
                        link_url="/farmer/profile",
                        is_read=False,
                    ),
                    Notification(
                        user_id=farmers_by_email["nagamani.rejected@agri.in"][0].id,
                        type="verification_rejected",
                        title="Verification Needs Resubmission",
                        message="Your 1B land extract image was unclear. Please upload a sharper scan and resubmit.",
                        link_url="/farmer/verification",
                        is_read=False,
                    ),
                ]
            )

        db.commit()
        print("Expanded realistic agricultural data seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_extra_data()
