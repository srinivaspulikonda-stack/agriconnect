"""Idempotently seed additional realistic tomatoes, fresh vegetables, farmers, customers, and random marketplace/community activity."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import (
    Cart,
    CartItem,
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
from app.scripts.seed_demo import _create_private_pdf
from app.security.auth_security import hash_password


MANIFEST_PATH = Path(__file__).resolve().parent / "tomato_veggie_manifest.json"


NEW_FARMERS = [
    {
        "full_name": "Subba Rao Kothapalli",
        "email": "subbarao.farmer@agri.in",
        "mobile": "9848011112",
        "state": "Andhra Pradesh",
        "district": "Guntur",
        "village": "Tenali",
        "farm_address": "Sy No. 88/C, Polyhouse Tomato Lane, Tenali",
        "bio": "Protected-cultivation specialist growing firm plum tomatoes, green raw tomatoes, and tender ridge gourds with black mulch and drip fertigation.",
        "exp": "17 years",
        "type": "Tomatoes & Polyhouse Vegetables",
        "status": "approved",
        "rejection_reason": None,
    },
    {
        "full_name": "Anitha Yadav",
        "email": "anitha.farmer@agri.in",
        "mobile": "9848011113",
        "state": "Telangana",
        "district": "Rangareddy",
        "village": "Shamshabad",
        "farm_address": "Plot 21, Green Leaf Organic Beds, Shamshabad",
        "bio": "Urban-fringe organic grower supplying red & yellow cherry tomatoes, crisp cauliflowers, and freshly bunched spinach harvested every dawn.",
        "exp": "9 years",
        "type": "Cherry Tomatoes & Leafy Greens",
        "status": "approved",
        "rejection_reason": None,
    },
    {
        "full_name": "Basavaraj Gowda",
        "email": "basavaraj.farmer@agri.in",
        "mobile": "9848011114",
        "state": "Karnataka",
        "district": "Kolar",
        "village": "Malur",
        "farm_address": "Red Soil Block 12, Nati Tomato Belt, Malur",
        "bio": "Second-generation Kolar tomato grower specializing in tangy Desi Nati heirloom tomatoes, farm-fresh red onions, and crunchy French beans.",
        "exp": "20 years",
        "type": "Heirloom Tomatoes & Highland Vegetables",
        "status": "approved",
        "rejection_reason": None,
    },
    {
        "full_name": "Meena Sundaram",
        "email": "meena.farmer@agri.in",
        "mobile": "9848011115",
        "state": "Tamil Nadu",
        "district": "Coimbatore",
        "village": "Pollachi",
        "farm_address": "Coconut Grove Road 6, Pollachi",
        "bio": "Cool-belt root vegetable supplier delivering freshly lifted orange carrots and earthy sweet potatoes directly from Pollachi beds.",
        "exp": "11 years",
        "type": "Root Vegetables & Farm Produce",
        "status": "approved",
        "rejection_reason": None,
    },
    {
        "full_name": "Revathi Naidu",
        "email": "revathi.pending@agri.in",
        "mobile": "9848011116",
        "state": "Andhra Pradesh",
        "district": "Visakhapatnam",
        "village": "Anakapalli",
        "farm_address": "Plot 11, Coastal Vegetable Road, Anakapalli",
        "bio": "Seasonal kitchen-vegetable and leafy greens grower awaiting land document verification.",
        "exp": "6 years",
        "type": "Seasonal Vegetables & Greens",
        "status": "pending",
        "rejection_reason": None,
    },
]

NEW_CUSTOMERS = [
    {
        "full_name": "Kiran Kumar",
        "email": "kiran.customer@agri.in",
        "mobile": "9123450013",
        "state": "Telangana",
        "district": "Hyderabad",
        "address": "Flat 205, Madhapur Residency, Hyderabad",
    },
    {
        "full_name": "Shravya Nair",
        "email": "shravya.customer@agri.in",
        "mobile": "9123450014",
        "state": "Karnataka",
        "district": "Bengaluru",
        "address": "No. 18, HSR Layout Sector 2, Bengaluru",
    },
    {
        "full_name": "Pradeep Joshi",
        "email": "pradeep.customer@agri.in",
        "mobile": "9123450015",
        "state": "Maharashtra",
        "district": "Mumbai",
        "address": "B-14, Powai Vihar Complex, Mumbai",
    },
    {
        "full_name": "Lakshmi Priya",
        "email": "lakshmipriya.customer@agri.in",
        "mobile": "9123450016",
        "state": "Tamil Nadu",
        "district": "Coimbatore",
        "address": "No. 71, RS Puram West, Coimbatore",
    },
]

NEW_PRODUCTS = [
    ("basavaraj.farmer@agri.in", "Vegetables", "Desi Nati Red Tomatoes", "Classic tangy Kolar country tomatoes with thin glossy skin and rich juice—perfect for daily curries, dal, and rasam.", 38.0, "per kg", 260.0, "kg", 0),
    ("anitha.farmer@agri.in", "Vegetables", "Hydroponic Cherry Tomatoes (Red & Yellow)", "Sweet crisp vine-harvested red and golden-yellow cherry tomatoes grown pesticide-free inside a Shamshabad shade-house.", 145.0, "per kg", 45.0, "kg", 0),
    ("subbarao.farmer@agri.in", "Vegetables", "Vine-Ripened Hybrid Plum Tomatoes", "Firm, meaty oblong plum tomatoes with low seed count and deep red pulp—ideal for gravies, chutneys, and homemade puree.", 44.0, "per kg", 310.0, "kg", 1),
    ("subbarao.farmer@agri.in", "Vegetables", "Heirloom Green Raw Tomatoes (Pachhi Tomato)", "Crisp, pleasantly tart raw green tomatoes freshly picked for traditional Andhra pachadi, stir-fries, and pickles.", 40.0, "per kg", 120.0, "kg", 0),
    ("basavaraj.farmer@agri.in", "Vegetables", "Farm-Fresh Red Onions (Nashik/Pune Grade)", "Freshly pulled crisp purple-red onions with bold flavour and naturally cured skins direct from Malur beds.", 36.0, "per kg", 480.0, "kg", 2),
    ("anitha.farmer@agri.in", "Vegetables", "Fresh Crisp Cauliflower Heads", "Snowy-white tightly packed cauliflower florets shielded inside tender green outer leaves, zero chemical dip.", 42.0, "per kg", 130.0, "kg", 0),
    ("anitha.farmer@agri.in", "Vegetables", "Organic Fresh Spinach Bunches (Palak)", "Tender dark-green palak leaves harvested at sunrise and tied cleanly in generous household bunches.", 22.0, "per bunch", 180.0, "bunch", 0),
    ("basavaraj.farmer@agri.in", "Vegetables", "Fresh Green French Beans", "Slender snap-fresh green beans hand-sorted for uniform tenderness straight from Malur red-soil beds.", 68.0, "per kg", 95.0, "kg", 1),
    ("meena.farmer@agri.in", "Vegetables", "Ooty Orange Fresh Carrots", "Sweet crunchy deep-orange carrots freshly washed with light earth dusting and leafy crowns intact.", 58.0, "per kg", 150.0, "kg", 1),
    ("subbarao.farmer@agri.in", "Vegetables", "Fresh Ridge Gourd (Turai / Beerakaya)", "Crisp ribbed green ridge gourds with zero bitterness, harvested daily from Tenali trellis beds.", 52.0, "per kg", 85.0, "kg", 0),
    ("meena.farmer@agri.in", "Vegetables", "Freshly Dug Sweet Potatoes (Chilakada Dumpa)", "Naturally sweet red-skinned farm sweet potatoes dug fresh in Pollachi with earthy aroma—great for roasting and boiling.", 46.0, "per kg", 210.0, "kg", 2),
]

NEW_POSTS = [
    (
        "subbarao.farmer@agri.in",
        "Crop Cultivation",
        "Staking and pruning vine tomatoes for higher yield",
        "Training indeterminate hybrid plum tomatoes onto bamboo stakes and removing early lower suckers boosted airflow in Tenali. We recorded cleaner glossy fruit and nearly 22% higher marketable crate weight.",
        True,
        "Staking vine tomato lines early saved half our crop during heavy monsoon winds!",
        14,
    ),
    (
        "anitha.farmer@agri.in",
        "Crop Diseases",
        "Preventing tomato leaf curl virus with insect-proof netting",
        "Covering young tomato nursery trays under 40-mesh white insect-proof netting for the first 28 days blocked whiteflies completely and kept our cherry tomato transplant beds healthy without heavy sprays.",
        True,
        "Forty-mesh nursery nets plus yellow sticky traps right after transplanting works best.",
        11,
    ),
    (
        "basavaraj.farmer@agri.in",
        "General Discussions",
        "Grading Desi Nati vs hybrid tomatoes before packing wooden crates",
        "Separating slightly soft red country tomatoes for same-day local sales and firm breaker-stage tomatoes for inter-district vans cut transit bruising dramatically across our Kolar harvest loads.",
        False,
        "Simple colour-stage sorting at the shed cuts spoilage almost to zero during summer heat.",
        8,
    ),
    (
        "basavaraj.farmer@agri.in",
        "Irrigation",
        "Curing red onions under shaded bamboo racks after harvest",
        "Stopping irrigation 12 days before lifting and curing bulbs in ventilated slatted sheds gives tight outer papery layers that store cleanly for months without sprouting.",
        False,
        "Holding water in the last two weeks makes a massive difference to shelf life.",
        6,
    ),
    (
        "meena.farmer@agri.in",
        "Organic Farming",
        "Growing sweet tender carrots in raised compost-rich beds",
        "Loosening Pollachi sandy-loam beds to 25 cm and mixing aged farmyard compost keeps roots straight and fork-free without adding synthetic granules.",
        False,
        "Screening fresh compost before bed prep avoids forked carrot tips completely.",
        4,
    ),
]

NEW_ORDERS = [
    ("SFC-DEMO-4001", "kiran.customer@agri.in", "basavaraj.farmer@agri.in", [("Desi Nati Red Tomatoes", 4), ("Fresh Green French Beans", 2)], "delivered", "cod", 20, "Call security before entering Madhapur block.", "Delivered crisp morning-picked tomatoes and beans.", None),
    ("SFC-DEMO-4002", "shravya.customer@agri.in", "anitha.farmer@agri.in", [("Hydroponic Cherry Tomatoes (Red & Yellow)", 1), ("Organic Fresh Spinach Bunches (Palak)", 4), ("Fresh Crisp Cauliflower Heads", 2)], "delivered", "offline", 18, "UPI paid on crate photo confirmation.", "Handed over chilled organic greens box in HSR Layout.", None),
    ("SFC-DEMO-4003", "pradeep.customer@agri.in", "subbarao.farmer@agri.in", [("Vine-Ripened Hybrid Plum Tomatoes", 6), ("Fresh Ridge Gourd (Turai / Beerakaya)", 2)], "delivered", "cod", 15, "Weekend puree prep batch—firm red tomatoes preferred.", "Delivered fresh in ventilated carton with zero bruising.", None),
    ("SFC-DEMO-4004", "lakshmipriya.customer@agri.in", "meena.farmer@agri.in", [("Ooty Orange Fresh Carrots", 3), ("Freshly Dug Sweet Potatoes (Chilakada Dumpa)", 4)], "delivered", "cod", 13, "Leave near veranda bench if out.", "COD completed neatly at RS Puram home.", None),
    ("SFC-DEMO-4005", "ananya.customer@agri.in", "basavaraj.farmer@agri.in", [("Farm-Fresh Red Onions (Nashik/Pune Grade)", 8), ("Desi Nati Red Tomatoes", 3)], "delivered", "cod", 11, "Prefer dry medium-sized onions.", "Clean breathable mesh bag handover completed.", None),
    ("SFC-DEMO-4006", "raghav.customer@agri.in", "subbarao.farmer@agri.in", [("Heirloom Green Raw Tomatoes (Pachhi Tomato)", 3)], "delivered", "offline", 9, "Crisp raw green tomatoes for pachadi.", "Delivered same evening from Tenali morning van.", None),
    ("SFC-DEMO-4007", "bhavana.customer@agri.in", "subbarao.farmer@agri.in", [("Fresh Ridge Gourd (Turai / Beerakaya)", 3), ("Vine-Ripened Hybrid Plum Tomatoes", 4)], "delivered", "cod", 7, "Fresh tender ridge gourds please.", "Cash collected at Adyar gate; harvest date same day.", None),
    ("SFC-DEMO-4008", "pooja.customer@agri.in", "anitha.farmer@agri.in", [("Hydroponic Cherry Tomatoes (Red & Yellow)", 2), ("Organic Fresh Spinach Bunches (Palak)", 3)], "delivered", "cod", 5, "Early delivery preferred for salad prep.", "Packed in perforated kraft clamshell.", None),
    ("SFC-DEMO-4009", "kiran.customer@agri.in", "basavaraj.farmer@agri.in", [("Farm-Fresh Red Onions (Nashik/Pune Grade)", 10), ("Fresh Green French Beans", 2)], "shipped", "cod", 2, "Keep sack dry inside van.", "Dispatched on Hyderabad overnight carrier.", None),
    ("SFC-DEMO-4010", "shravya.customer@agri.in", "meena.farmer@agri.in", [("Ooty Orange Fresh Carrots", 4), ("Freshly Dug Sweet Potatoes (Chilakada Dumpa)", 3)], "shipped", "offline", 2, "Notify arrival 15 minutes ahead.", "Shipped via Coimbatore–Bengaluru morning shuttle.", None),
    ("SFC-DEMO-4011", "pradeep.customer@agri.in", "subbarao.farmer@agri.in", [("Vine-Ripened Hybrid Plum Tomatoes", 10), ("Heirloom Green Raw Tomatoes (Pachhi Tomato)", 2)], "processing", "cod", 1, "Hotel kitchen stock—deep red firm lot.", "Sorting firm plum tomatoes into 5 kg crates.", None),
    ("SFC-DEMO-4012", "lakshmipriya.customer@agri.in", "basavaraj.farmer@agri.in", [("Desi Nati Red Tomatoes", 3), ("Fresh Green French Beans", 1.5)], "accepted", "cod", 1, "Evening drop after 5 PM.", "Harvest slot confirmed for tomorrow morning.", None),
    ("SFC-DEMO-4013", "swathi.customer@agri.in", "anitha.farmer@agri.in", [("Fresh Crisp Cauliflower Heads", 3), ("Organic Fresh Spinach Bunches (Palak)", 5)], "pending", "cod", 0, "Include roots trimmed neatly.", None, None),
    ("SFC-DEMO-4014", "karthik.customer@agri.in", "subbarao.farmer@agri.in", [("Fresh Ridge Gourd (Turai / Beerakaya)", 4)], "pending", "offline", 0, "Will coordinate Vijayawada highway pickup.", None, None),
    ("SFC-DEMO-4015", "nikhil.customer@agri.in", "meena.farmer@agri.in", [("Freshly Dug Sweet Potatoes (Chilakada Dumpa)", 12)], "rejected", "cod", 8, "Needed urgent same-day Nagpur flight cargo.", "Current fresh harvest reserved for regional orders; unable to expedite air freight.", "Same-day inter-state cargo unavailable for 12 kg fresh sweet potato lot."),
    ("SFC-DEMO-4016", "meenakshi.customer@agri.in", "subbarao.farmer@agri.in", [("Heirloom Green Raw Tomatoes (Pachhi Tomato)", 4)], "cancelled", "cod", 6, "Making bulk tomato chutney later this month.", "Customer cancelled before morning harvest.", "Postponed chutney batch to next weekend."),
]

NEW_REVIEWS = [
    ("SFC-DEMO-4001", "Desi Nati Red Tomatoes", 5, "Genuine tangy country tomatoes—made our sambar and rasam smell like home again!", 1),
    ("SFC-DEMO-4001", "Fresh Green French Beans", 4, "Snappy crisp beans with zero strings. Freshly packed with minimal moisture.", 1),
    ("SFC-DEMO-4002", "Hydroponic Cherry Tomatoes (Red & Yellow)", 5, "Pop-in-mouth sweet cherry tomatoes! Both red and yellow arrived spotless on the vine.", 1),
    ("SFC-DEMO-4002", "Organic Fresh Spinach Bunches (Palak)", 5, "Dark lush palak bunches with zero mud or yellow leaves—stayed crisp for 4 days.", 2),
    ("SFC-DEMO-4002", "Fresh Crisp Cauliflower Heads", 4, "Tight white head, zero insects inside. Very clean farm harvest.", 2),
    ("SFC-DEMO-4003", "Vine-Ripened Hybrid Plum Tomatoes", 5, "Thick meaty pulp and barely any excess water—turned into gorgeous glossy puree.", 1),
    ("SFC-DEMO-4003", "Fresh Ridge Gourd (Turai / Beerakaya)", 5, "Super tender beerakaya with soft ridges and zero bitterness.", 1),
    ("SFC-DEMO-4004", "Ooty Orange Fresh Carrots", 5, "Crunchy and naturally sweet—kids ate half of them raw right after washing!", 1),
    ("SFC-DEMO-4004", "Freshly Dug Sweet Potatoes (Chilakada Dumpa)", 4, "Naturally sweet earthy roots; roasted evenly with thin tender skin.", 2),
    ("SFC-DEMO-4005", "Farm-Fresh Red Onions (Nashik/Pune Grade)", 5, "Crisp red bulbs, bold aroma, not a single soft onion in all 8 kg.", 2),
    ("SFC-DEMO-4005", "Desi Nati Red Tomatoes", 5, "Consistent Kolar quality—rich red flesh and bright natural acidity.", 1),
    ("SFC-DEMO-4006", "Heirloom Green Raw Tomatoes (Pachhi Tomato)", 4, "Perfect sharp tang for Andhra pachhi tomato pachadi. One tomato was slightly turning pale.", 1),
    ("SFC-DEMO-4007", "Fresh Ridge Gourd (Turai / Beerakaya)", 5, "Fresh dawn pick, cooked quickly with great sweetness.", 1),
    ("SFC-DEMO-4008", "Hydroponic Cherry Tomatoes (Red & Yellow)", 5, "Kids loved the golden yellow ones in lunchbox salads. Fast doorstep drop.", 1),
]

NEW_CONVERSATIONS = [
    (
        "kiran.customer@agri.in",
        "basavaraj.farmer@agri.in",
        "Desi Nati Red Tomatoes",
        [
            ("customer", "Namaskaram Basavaraj garu, can I get 5 kg semi-ripe Desi Nati tomatoes every Monday?", 42),
            ("farmer", "Namaskaram Kiran garu! Yes, we harvest Sunday evening and Monday dawn in Malur—happy to set up a weekly crate.", 38),
            ("customer", "Great, placing my first weekly trial order right away.", 34),
        ],
    ),
    (
        "shravya.customer@agri.in",
        "anitha.farmer@agri.in",
        "Hydroponic Cherry Tomatoes (Red & Yellow)",
        [
            ("customer", "Hi Anitha garu, are the red and yellow cherry tomatoes packed mixed in one box?", 30),
            ("farmer", "Hello Shravya! Yes, 50/50 vine-attached mix in breathable punnets, zero chemical spray.", 26),
            ("customer", "Awesome—added palak bunches and cauliflower too!", 24),
        ],
    ),
    (
        "pradeep.customer@agri.in",
        "subbarao.farmer@agri.in",
        "Vine-Ripened Hybrid Plum Tomatoes",
        [
            ("customer", "Hello Subba Rao garu, we run a small kitchen in Mumbai—do these plum tomatoes hold well for 3 days?", 20),
            ("farmer", "Namaste Pradeep garu, yes! Firm thick-walled hybrid plum variety picked at breaker-red stage handles transit very well.", 17),
            ("customer", "Perfect, thank you for confirming. Ordering 10 kg today.", 14),
        ],
    ),
    (
        "lakshmipriya.customer@agri.in",
        "meena.farmer@agri.in",
        "Ooty Orange Fresh Carrots",
        [
            ("customer", "Vanakkam Meena akka, are the carrots freshly dug with leafy tops?", 12),
            ("farmer", "Vanakkam Lakshmi Priya! Yes, lifted early morning with light soil left on to lock in crispness.", 9),
        ],
    ),
]

NEW_CARTS = [
    ("kiran.customer@agri.in", [("Desi Nati Red Tomatoes", 2), ("Organic Fresh Spinach Bunches (Palak)", 3), ("Farm-Fresh Red Onions (Nashik/Pune Grade)", 3)]),
    ("shravya.customer@agri.in", [("Hydroponic Cherry Tomatoes (Red & Yellow)", 1), ("Ooty Orange Fresh Carrots", 2)]),
]

NEW_NOTIFICATIONS = [
    ("subbarao.farmer@agri.in", "new_order", "New Order Received", "Pradeep Joshi placed order SFC-DEMO-4011 for Vine-Ripened Hybrid Plum Tomatoes.", "/farmer/orders", False, 5),
    ("subbarao.farmer@agri.in", "new_review", "New 5-Star Customer Review", "Pradeep Joshi rated Vine-Ripened Hybrid Plum Tomatoes 5 stars.", "/farmer/profile", False, 14),
    ("anitha.farmer@agri.in", "new_order", "New Order Received", "Swathi Reddy placed order SFC-DEMO-4013 for Cauliflower & Spinach.", "/farmer/orders", False, 1),
    ("anitha.farmer@agri.in", "new_review", "New 5-Star Customer Review", "Shravya Nair rated Hydroponic Cherry Tomatoes 5 stars.", "/farmer/profile", True, 36),
    ("basavaraj.farmer@agri.in", "new_message", "New Message from Kiran Kumar", "Great, placing my first weekly trial order right away.", "/farmer/messages", False, 34),
    ("meena.farmer@agri.in", "new_order", "New Order Rejected", "Order SFC-DEMO-4015 was declined (same-day inter-state cargo unavailable).", "/farmer/orders", True, 90),
    ("kiran.customer@agri.in", "order_shipped", "Order SFC-DEMO-4009 Shipped", "Basavaraj Gowda dispatched your red onions and French beans.", "/customer/orders", False, 20),
    ("shravya.customer@agri.in", "order_shipped", "Order SFC-DEMO-4010 Shipped", "Meena Sundaram dispatched your carrots and sweet potatoes.", "/customer/orders", False, 18),
    ("admin@smartfarmerconnect.org", "verification_submitted", "Pending Verification: Revathi Naidu", "Revathi Naidu (Visakhapatnam district) submitted vegetable farm documents.", "/admin/verifications", False, 4),
    ("admin@smartfarmerconnect.org", "contact_inquiry", "Contact Inquiry: Weekly Tomato Crate Subscription", "From Sneha Rao (sneha@freshcafe.in): Interested in weekly Kolar Nati tomato crates for our Bengaluru cafe.", "/admin/notifications", False, 7),
]


def load_manifest() -> dict:
    if not MANIFEST_PATH.exists():
        return {}
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def seed_tomatoes_veggies() -> None:
    db = SessionLocal()
    try:
        manifest = load_manifest()
        admin = db.scalar(select(User).where(User.role == "admin"))
        now = datetime.now(timezone.utc)
        farmer_pw = hash_password("Farmer@123")
        cust_pw = hash_password("Customer@123")

        farmers_by_email: dict[str, User] = {}
        for spec in NEW_FARMERS:
            u = db.scalar(select(User).where(User.email == spec["email"]))
            if not u:
                u = User(
                    full_name=spec["full_name"], email=spec["email"], mobile_number=spec["mobile"],
                    password_hash=farmer_pw, role="farmer", is_active=True, is_suspended=False, preferred_language="en",
                )
                db.add(u)
                db.flush()
            fp = db.scalar(select(FarmerProfile).where(FarmerProfile.user_id == u.id))
            if not fp:
                prof = manifest.get("farmer_profiles", {}).get(spec["full_name"])
                fp = FarmerProfile(
                    user_id=u.id, state=spec["state"], district=spec["district"], village=spec["village"],
                    farm_address=spec["farm_address"], profile_image_url=prof["path"] if prof else None,
                    bio=spec["bio"], verification_status=spec["status"], is_verified=(spec["status"] == "approved"),
                    average_rating=Decimal("0.00"), total_reviews=0,
                )
                db.add(fp)
                db.flush()
            if not db.scalar(select(FarmerVerification).where(FarmerVerification.farmer_profile_id == fp.id)):
                farm = manifest.get("farm_photos", {}).get(f"{spec['full_name']} Farm")
                db.add(
                    FarmerVerification(
                        farmer_profile_id=fp.id, farmer_name=spec["full_name"], mobile_number=spec["mobile"],
                        farm_location=spec["farm_address"], village=spec["village"], district=spec["district"],
                        farming_experience=spec["exp"], type_of_farming=spec["type"],
                        identity_document_ref=_create_private_pdf(), identity_document_mime="application/pdf",
                        land_1b_document_ref=_create_private_pdf(), land_1b_document_mime="application/pdf",
                        farm_photo_urls=[farm["path"]] if farm else [], status=spec["status"],
                        rejection_reason=spec["rejection_reason"],
                        reviewed_by=admin.id if (admin and spec["status"] != "pending") else None,
                        reviewed_at=now - timedelta(days=2) if spec["status"] != "pending" else None,
                        submitted_at=now - timedelta(days=3),
                    )
                )
            farmers_by_email[spec["email"]] = u

        for cspec in NEW_CUSTOMERS:
            cu = db.scalar(select(User).where(User.email == cspec["email"]))
            if not cu:
                cu = User(
                    full_name=cspec["full_name"], email=cspec["email"], mobile_number=cspec["mobile"],
                    password_hash=cust_pw, role="customer", is_active=True, is_suspended=False, preferred_language="en",
                )
                db.add(cu)
                db.flush()
            if not db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == cu.id)):
                db.add(CustomerProfile(user_id=cu.id, state=cspec["state"], district=cspec["district"], address=cspec["address"]))
            if not db.scalar(select(Cart).where(Cart.customer_id == cu.id)):
                db.add(Cart(customer_id=cu.id))
        db.flush()

        cats = {c.name: c for c in db.scalars(select(ProductCategory)).all()}
        for f_email, cat_name, name, desc, price, p_unit, qty, q_unit, days_ago in NEW_PRODUCTS:
            fu = farmers_by_email[f_email]
            fp = db.scalar(select(FarmerProfile).where(FarmerProfile.user_id == fu.id))
            if not db.scalar(select(Product).where(Product.farmer_id == fu.id, Product.name == name)):
                p_entry = manifest.get("products", {}).get(name)
                db.add(
                    Product(
                        farmer_id=fu.id, category_id=cats[cat_name].id, name=name, description=desc,
                        image_url=p_entry["path"] if p_entry else None, price=Decimal(str(price)),
                        price_unit=p_unit, available_quantity=Decimal(str(qty)), quantity_unit=q_unit,
                        harvest_date=date.today() - timedelta(days=days_ago),
                        state=fp.state, district=fp.district, village=fp.village,
                        product_location=f"{fp.village}, {fp.district}, {fp.state}",
                        availability_status="available", is_active=True,
                    )
                )
        db.flush()
        db.commit()
        print("Tomatoes, vegetables, farmers, customers seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_tomatoes_veggies()
