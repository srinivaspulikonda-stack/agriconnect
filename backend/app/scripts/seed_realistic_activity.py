"""Idempotently populate realistic supplemental marketplace, community, messaging, cart, review, notification, and report activity."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import (
    Cart,
    CartItem,
    CommunityPost,
    Conversation,
    CustomerProfile,
    Message,
    Notification,
    Order,
    OrderItem,
    OrderStatusHistory,
    PostCategory,
    PostComment,
    PostLike,
    Product,
    Report,
    Review,
    User,
)
from app.routers.reviews import recalculate_farmer_rating
from app.security.auth_security import hash_password


MORE_CUSTOMERS = [
    {
        "full_name": "Bhavana Rao",
        "email": "bhavana.customer@agri.in",
        "mobile": "9123450007",
        "state": "Tamil Nadu",
        "district": "Chennai",
        "address": "No. 15, 2nd Main Road, Adyar, Chennai",
    },
    {
        "full_name": "Arjun Menon",
        "email": "arjun.customer@agri.in",
        "mobile": "9123450008",
        "state": "Kerala",
        "district": "Kochi",
        "address": "Villa 8, Panampilly Nagar, Ernakulam, Kochi",
    },
    {
        "full_name": "Swathi Reddy",
        "email": "swathi.customer@agri.in",
        "mobile": "9123450009",
        "state": "Telangana",
        "district": "Warangal",
        "address": "H.No. 3-5-118, Subedari Road, Hanamkonda, Warangal",
    },
    {
        "full_name": "Nikhil Deshpande",
        "email": "nikhil.customer@agri.in",
        "mobile": "9123450010",
        "state": "Maharashtra",
        "district": "Nagpur",
        "address": "Flat 301, Dharampeth Extension, Nagpur",
    },
    {
        "full_name": "Pooja Hegde",
        "email": "pooja.customer@agri.in",
        "mobile": "9123450011",
        "state": "Karnataka",
        "district": "Mysuru",
        "address": "No. 42, Gokulam 3rd Stage, Mysuru",
    },
    {
        "full_name": "Teja Kishore",
        "email": "teja.customer@agri.in",
        "mobile": "9123450012",
        "state": "Andhra Pradesh",
        "district": "Tirupati",
        "address": "D.No. 18-2-64, Korlagunta, Tirupati",
    },
]


# Each order: (order_number, customer_email, farmer_email, items[(product_name, qty)],
#              status, payment_method, days_ago, delivery_notes, final_note, reason)
MORE_ORDERS = [
    (
        "SFC-DEMO-3001",
        "bhavana.customer@agri.in",
        "suresh.farmer@agri.in",
        [("Aged Sona Masoori Raw Rice", 10), ("Raw Multiflora Forest Honey", 2)],
        "delivered",
        "cod",
        28,
        "Please call 10 minutes before reaching Adyar gate.",
        "Delivered cleanly in woven cotton rice sack and bubble-wrapped honey jars.",
        None,
    ),
    (
        "SFC-DEMO-3002",
        "arjun.customer@agri.in",
        "kavitha.farmer@agri.in",
        [("High-Curcumin Lakadong Turmeric", 1), ("Organic Toor Dal (Red Gram)", 3)],
        "delivered",
        "offline",
        24,
        "UPI paid directly after confirming package weight.",
        "Handed over sealed kraft pouches at Kochi parcel pickup point.",
        None,
    ),
    (
        "SFC-DEMO-3003",
        "swathi.customer@agri.in",
        "ramesh.farmer@agri.in",
        [("Guntur Teja Red Chillies", 3), ("Crisp Green Okra (Bhindi)", 2)],
        "delivered",
        "cod",
        21,
        "Morning delivery preferred before 10 AM.",
        "Cash collected on delivery; okra harvested same dawn.",
        None,
    ),
    (
        "SFC-DEMO-3004",
        "nikhil.customer@agri.in",
        "mallikarjun.farmer@agri.in",
        [("Desi Kabuli & Brown Chickpeas", 4), ("Whole Dry Coriander Seeds (Dhania)", 2)],
        "delivered",
        "cod",
        19,
        "Leave with apartment security if unreachable.",
        "Delivered intact in moisture-lined burlap bags.",
        None,
    ),
    (
        "SFC-DEMO-3005",
        "pooja.customer@agri.in",
        "lakshmi.farmer@agri.in",
        [("Nuzvid Allahabad Safeda Guavas", 4), ("Fresh Bell Peppers (Mixed Capsicums)", 2)],
        "delivered",
        "cod",
        16,
        "Prefer slightly firm guavas for 4-day ripening.",
        "Delivered fresh in ventilated cardboard tray.",
        None,
    ),
    (
        "SFC-DEMO-3006",
        "teja.customer@agri.in",
        "venkat.farmer@agri.in",
        [("Fresh Kadiyam Marigold Garlands", 4), ("Fresh Chakkarakeli Bananas", 3)],
        "delivered",
        "cod",
        14,
        "Needed for morning puja at Tirupati home.",
        "Delivered by 7:15 AM wrapped in cool banana leaf.",
        None,
    ),
    (
        "SFC-DEMO-3007",
        "ananya.customer@agri.in",
        "harish.farmer@agri.in",
        [("Kambu Bajra (Pearl Millet)", 5), ("Fresh Farm Ginger Rhizomes", 1)],
        "delivered",
        "offline",
        12,
        "Arranged direct bank transfer upon farm dispatch photo.",
        "Delivered cleanly; ginger brushed fresh with minimal soil.",
        None,
    ),
    (
        "SFC-DEMO-3008",
        "meenakshi.customer@agri.in",
        "suresh.farmer@agri.in",
        [("Finger Millet (Ragi) Grain", 6)],
        "delivered",
        "cod",
        9,
        "Sainikpuri gate entry code shared over message.",
        "COD completed smoothly at doorstep.",
        None,
    ),
    (
        "SFC-DEMO-3009",
        "pooja.customer@agri.in",
        "saraswathi.farmer@agri.in",
        [("Wood-Pressed Groundnut Cooking Oil", 3), ("Tender Moringa Drumsticks", 2)],
        "shipped",
        "cod",
        4,
        "Keep oil tins upright during transit.",
        "Dispatched via Mysuru highway cargo van; ETA tomorrow morning.",
        None,
    ),
    (
        "SFC-DEMO-3010",
        "karthik.customer@agri.in",
        "mallikarjun.farmer@agri.in",
        [("Whole Green Moong Dal", 5), ("Idukki Whole Black Peppercorns", 1)],
        "shipped",
        "offline",
        3,
        "Please share weigh-scale picture before shipping.",
        "Weighed, sealed, and handed to regional transport hub.",
        None,
    ),
    (
        "SFC-DEMO-3011",
        "bhavana.customer@agri.in",
        "saraswathi.farmer@agri.in",
        [("Hand-Bunched Pink Rose Bouquets", 3), ("Fresh Madurai Jasmine Buds", 1)],
        "processing",
        "cod",
        2,
        "Bundle stems damp for Friday morning celebration.",
        "Harvest scheduled before sunrise; preparing insulated box.",
        None,
    ),
    (
        "SFC-DEMO-3012",
        "nikhil.customer@agri.in",
        "harish.farmer@agri.in",
        [("White Jowar (Sorghum) Whole Grain", 10), ("Natural Chemical-Free Cane Jaggery", 3)],
        "processing",
        "cod",
        2,
        "Double-stitch grain sack for long-distance transit.",
        "Sun-drying batch check complete; bagging in progress.",
        None,
    ),
    (
        "SFC-DEMO-3013",
        "teja.customer@agri.in",
        "lakshmi.farmer@agri.in",
        [("Bhagwa Red Pomegranates", 5), ("Purple Glossy Brinjal (Eggplant)", 3)],
        "accepted",
        "cod",
        1,
        "Afternoon delivery between 2 PM and 5 PM works best.",
        "Confirmed harvest slot for tomorrow morning pick.",
        None,
    ),
    (
        "SFC-DEMO-3014",
        "arjun.customer@agri.in",
        "venkat.farmer@agri.in",
        [("Sweet Banganapalli Mangoes", 8)],
        "pending",
        "cod",
        0,
        "Send naturally mature green-yellow mangoes suitable for 3-day travel.",
        None,
        None,
    ),
    (
        "SFC-DEMO-3015",
        "swathi.customer@agri.in",
        "kavitha.farmer@agri.in",
        [("Unpolished Foxtail Millet (Korralu)", 4)],
        "pending",
        "offline",
        0,
        "Will collect via local Hanamkonda carrier on confirmation.",
        None,
        None,
    ),
    (
        "SFC-DEMO-3016",
        "raghav.customer@agri.in",
        "ramesh.farmer@agri.in",
        [("Crisp Green Okra (Bhindi)", 12)],
        "rejected",
        "cod",
        11,
        "Urgent catering order needed by same evening.",
        "Unable to fulfill 12 kg fresh okra on same-day cutoff after morning harvest ended.",
        "Same-day harvest lot exhausted; please place bulk okra requests 24 hours ahead.",
    ),
    (
        "SFC-DEMO-3017",
        "divya.customer@agri.in",
        "suresh.farmer@agri.in",
        [("Raw Multiflora Forest Honey", 3)],
        "cancelled",
        "cod",
        8,
        "Travelling out of Pune for a week.",
        "Customer cancelled before dispatch; inventory remains available.",
        "Changed travel dates; will reorder next week.",
    ),
    (
        "SFC-DEMO-3018",
        "sai.customer@agri.in",
        "lakshmi.farmer@agri.in",
        [("Fresh Bell Peppers (Mixed Capsicums)", 6)],
        "cancelled",
        "offline",
        6,
        "Restaurant trial batch.",
        "Cancelled due to unseasonal hail damaging polyhouse outer rows.",
        "Fresh shade-net capsicum batch delayed by 4 days due to local rain.",
    ),
]


# (order_number, product_name, rating, description, days_after_delivery)
MORE_REVIEWS = [
    ("SFC-DEMO-3001", "Aged Sona Masoori Raw Rice", 5, "Cooks fluffy with separate grains and subtle natural aroma—clearly well-aged Bodhan paddy.", 1),
    ("SFC-DEMO-3001", "Raw Multiflora Forest Honey", 5, "Thick, floral, and crystallizes gently in cool weather just like real raw unheated honey.", 2),
    ("SFC-DEMO-3002", "High-Curcumin Lakadong Turmeric", 5, "Rich deep golden colour; even half a teaspoon brings strong aroma to curries.", 1),
    ("SFC-DEMO-3002", "Organic Toor Dal (Red Gram)", 4, "Clean unpolished dal with sweet nutty taste. Took 10 minutes extra to pressure-cook, worth it.", 2),
    ("SFC-DEMO-3003", "Guntur Teja Red Chillies", 5, "Authentic fiery Guntur heat and bright crimson skin with almost no broken stems.", 1),
    ("SFC-DEMO-3003", "Crisp Green Okra (Bhindi)", 4, "Very tender pods harvested the same morning. Two pods at the bottom were slightly bent in transit.", 1),
    ("SFC-DEMO-3004", "Desi Kabuli & Brown Chickpeas", 5, "Zero stones or dust, uniform size, soaked and boiled evenly for chana masala.", 2),
    ("SFC-DEMO-3004", "Whole Dry Coriander Seeds (Dhania)", 4, "Fresh citrusy smell when roasted dry. Neat double-sealed pouch prevented any dampness.", 2),
    ("SFC-DEMO-3005", "Nuzvid Allahabad Safeda Guavas", 5, "Crisp, fragrant, and sweet without any waxy shine—reminded us of orchard fruit back home.", 1),
    ("SFC-DEMO-3005", "Fresh Bell Peppers (Mixed Capsicums)", 3, "Good crunch and bright colours, though red capsicum size was smaller than expected this week.", 2),
    ("SFC-DEMO-3006", "Fresh Kadiyam Marigold Garlands", 5, "Vibrant golden blooms arrived on time for our morning function and stayed fresh all day.", 1),
    ("SFC-DEMO-3006", "Fresh Chakkarakeli Bananas", 5, "Naturally sweet Godavari bananas with rich texture—no artificial carbide taste at all.", 1),
    ("SFC-DEMO-3007", "Kambu Bajra (Pearl Millet)", 4, "Clean dryland bajra grain; ground smoothly into fresh flour for rotis.", 1),
    ("SFC-DEMO-3008", "Finger Millet (Ragi) Grain", 5, "Sun-dried clean ragi ready straight for sprouting and malt preparation. Fast COD handover.", 1),
]


MORE_POSTS = [
    (
        "ramesh.farmer@agri.in",
        "Crop Diseases",
        "Managing powdery mildew in okra during post-monsoon dew",
        "When night temperatures dip and morning dew stays on bhindi leaves past 8 AM, white powdery patches spread quickly. Removing heavily affected older leaves, maintaining 45 cm row spacing, and spraying diluted wettable sulphur or potassium bicarbonate early in the cycle keeps pods clean.",
        31,
    ),
    (
        "venkat.farmer@agri.in",
        "Pesticide Information",
        "Pre-harvest waiting interval checklist for vegetable plots",
        "Keeping a simple whiteboard at the shed with spray date, active ingredient, and minimum waiting interval before harvest helps protect both pickers and customers. Always follow CIB&RC approved label rates and wear basic PPE during mixing.",
        27,
    ),
    (
        "kavitha.farmer@agri.in",
        "Organic Farming",
        "Making neem seed kernel extract (NSKE 5%) at farm level",
        "Shade-dried neem seeds crushed lightly (50 g per litre of water), soaked overnight in muslin cloth, filtered well, and mixed with a small drop of mild soap solution works reliably against early sucking pests on chillies and pulses.",
        23,
    ),
    (
        "venkat.farmer@agri.in",
        "Fertilizers",
        "Micronutrient zinc and boron foliar spray schedule for mango orchards",
        "In East Godavari sandy loam orchards, checking leaf deficiency signs before flowering matters most. A split foliar spray of chelated zinc and solubor at panicle initiation improved fruit set and reduced button drop noticeably last season.",
        20,
    ),
    (
        "suresh.farmer@agri.in",
        "Irrigation",
        "Mulching with dry paddy straw to halve borewell pumping hours",
        "Spreading a 3-inch layer of leftover paddy straw around turmeric and ginger beds lowered surface soil temperature by 4 to 5 degrees Celsius and allowed us to shift from daily watering to every third day during peak heat.",
        17,
    ),
    (
        "lakshmi.farmer@agri.in",
        "Modern Farming",
        "Using soil moisture tensiometers to automate drip valve timing",
        "We placed two simple ceramic-tip tensiometers at 15 cm and 30 cm root depth in our pomegranate block. Irrigating only when suction crosses 25–30 kPa saved electricity and cut blossom-end cracking significantly.",
        13,
    ),
    (
        "harish.farmer@agri.in",
        "Crop Cultivation",
        "Intercropping red gram with foxtail millet in dryland red soils",
        "Following a 4:1 ratio of foxtail millet and red gram gave us steady early millet grain in 85 days while deep-rooted red gram used residual subsoil moisture and fixed nitrogen for the next rotation.",
        9,
    ),
    (
        "saraswathi.farmer@agri.in",
        "General Discussions",
        "Cold-box packing tips that kept our jasmine buds crisp for 18 hours",
        "Lining bamboo baskets with slightly moistened banana leaves and placing a wrapped frozen gel pack in the centre prevented Madurai Malli buds from opening prematurely during overnight transport to Chennai.",
        5,
    ),
]


# Comments attached by post title: list of (author_email, content, days_ago, optional reply tuple (reply_author_email, reply_content))
POST_COMMENTS_SPEC = {
    "Safe neem oil spray timing for chilli thrips": [
        (
            "ramesh.farmer@agri.in",
            "Spraying after 5:30 PM really makes a difference. We also add a teaspoon of soapnut liquid as a natural spreader.",
            18,
            ("kavitha.farmer@agri.in", "Yes, soapnut works much gentler on tender shoots than detergent."),
        ),
        (
            "ananya.customer@agri.in",
            "Great to see farmers protecting honeybees too. This is why we prefer ordering directly here.",
            15,
            None,
        ),
    ],
    "Drip irrigation water savings in orchard cultivation": [
        (
            "lakshmi.farmer@agri.in",
            "Adding a simple screen filter cleaning routine every Sunday keeps emitter clogging almost zero in Chittoor.",
            14,
            ("venkat.farmer@agri.in", "100% agree—weekly backwashing saves hours of replacing clogged drippers."),
        ),
    ],
    "Preparing Jeevamrutham for paddy soil health": [
        (
            "harish.farmer@agri.in",
            "Stirring clockwise twice a day during fermentation keeps odor mild and boosts microbial count.",
            12,
            None,
        ),
        (
            "mallikarjun.farmer@agri.in",
            "We apply 200 litres per acre along the irrigation channel every 15 days in chickpeas with very strong results.",
            10,
            ("suresh.farmer@agri.in", "Same cadence here—soil softness improves noticeably within two crops."),
        ),
    ],
    "Low-cost solar insect traps for brinjal and tomato plots": [
        (
            "ramesh.farmer@agri.in",
            "Hanging yellow traps 15 cm above the crop canopy caught far more whiteflies than placing them near soil level.",
            7,
            None,
        ),
    ],
    "Vermicompost vs poultry manure application schedule before sowing": [
        (
            "kavitha.farmer@agri.in",
            "Always make sure poultry manure is fully composted for 6 weeks; fresh manure brought weed seeds into our plot once.",
            6,
            None,
        ),
    ],
    "Managing powdery mildew in okra during post-monsoon dew": [
        (
            "saraswathi.farmer@agri.in",
            "Switching from overhead sprinkling to furrow irrigation stopped mildew from moving down our rows.",
            25,
            ("ramesh.farmer@agri.in", "Dry leaf surfaces overnight really make the biggest difference."),
        ),
    ],
    "Pre-harvest waiting interval checklist for vegetable plots": [
        (
            "lakshmi.farmer@agri.in",
            "Brilliant habit. We print the waiting-interval sheet in Telugu and keep it near the pump house door.",
            22,
            None,
        ),
    ],
    "Making neem seed kernel extract (NSKE 5%) at farm level": [
        (
            "mallikarjun.farmer@agri.in",
            "Double filtering through fine sari cloth avoids blocking hollow-cone sprayer nozzles.",
            19,
            None,
        ),
    ],
    "Micronutrient zinc and boron foliar spray schedule for mango orchards": [
        (
            "lakshmi.farmer@agri.in",
            "Did you notice better fruit skin gloss as well? We plan to test this timing before next flowering.",
            16,
            ("venkat.farmer@agri.in", "Yes, much cleaner peel and far fewer cracked young fruits."),
        ),
    ],
    "Mulching with dry paddy straw to halve borewell pumping hours": [
        (
            "harish.farmer@agri.in",
            "Works wonderfully for ginger! Just keep a small 2-inch gap around tender shoots to discourage termites.",
            13,
            None,
        ),
    ],
    "Using soil moisture tensiometers to automate drip valve timing": [
        (
            "ramesh.farmer@agri.in",
            "What approximate cost per gauge did you pay? Thinking of installing two in our chilli block.",
            10,
            ("lakshmi.farmer@agri.in", "Around ₹1,800 each at the local horticulture store—recovered in one season."),
        ),
    ],
    "Intercropping red gram with foxtail millet in dryland red soils": [
        (
            "kavitha.farmer@agri.in",
            "That 4:1 ratio matches our Warangal soil trial too. Bonus red gram harvest helps cover labour costs.",
            7,
            None,
        ),
    ],
    "Cold-box packing tips that kept our jasmine buds crisp for 18 hours": [
        (
            "bhavana.customer@agri.in",
            "Can confirm as a Chennai buyer—jasmine from Madurai packed this way stayed fresh till late evening!",
            3,
            ("saraswathi.farmer@agri.in", "Thank you Bhavana garu, happy the morning packing worked well."),
        ),
    ],
}


CONVERSATIONS_SPEC = [
    (
        "ananya.customer@agri.in",
        "kavitha.farmer@agri.in",
        "Unpolished Foxtail Millet (Korralu)",
        [
            ("customer", "Hello Kavitha garu, is this season's foxtail millet stone-dehusked without polishing?", 96),
            ("farmer", "Namaskaram Ananya garu! Yes, we use a small village rubber-roll mill so the bran layer remains intact.", 92),
            ("customer", "Wonderful, I'll order 4 kg along with Lakadong turmeric this weekend.", 88),
            ("farmer", "Happy to pack both together cleanly in kraft pouches. Let me know your preferred delivery slot.", 85),
        ],
    ),
    (
        "karthik.customer@agri.in",
        "venkat.farmer@agri.in",
        "Sweet Banganapalli Mangoes",
        [
            ("customer", "Namaste Venkat garu, can you supply 2 crates of half-ripe Banganapalli mangoes for Vijayawada pickup?", 72),
            ("farmer", "Namaskaram Karthikeya garu! Yes, we are harvesting a fresh lot tomorrow morning with zero carbide.", 69),
            ("customer", "Perfect, please reserve semi-mature fruit so they ripen naturally over 3–4 days.", 64),
        ],
    ),
    (
        "meenakshi.customer@agri.in",
        "suresh.farmer@agri.in",
        "Raw Multiflora Forest Honey",
        [
            ("customer", "Hi Suresh garu, my earlier honey jar crystallized slightly—is that normal?", 60),
            ("farmer", "Namaste Meenakshi garu! Yes, pure raw unheated honey naturally granulates in cool winter weather. Just place the jar in warm water for 5 minutes.", 55),
            ("customer", "Good to know, thank you! The flavour is lovely—ordering ragi grain too.", 50),
        ],
    ),
    (
        "divya.customer@agri.in",
        "mallikarjun.farmer@agri.in",
        "Idukki Whole Black Peppercorns",
        [
            ("customer", "Hello Mallikarjun garu, what is the harvest month for the current whole black peppercorn lot?", 40),
            ("farmer", "Namaste Divya garu, these are sun-dried bold corns from the latest harvest—packed airtight to retain piperine oil.", 36),
            ("customer", "Great! Combining it with 5 kg moong dal in my next order.", 30),
        ],
    ),
    (
        "bhavana.customer@agri.in",
        "saraswathi.farmer@agri.in",
        "Fresh Madurai Jasmine Buds",
        [
            ("customer", "Vanakkam Saraswathi amma, can you pack pink roses and Madurai jasmine together for Friday morning?", 18),
            ("farmer", "Vanakkam Bhavana! Yes, we pick buds at 4:30 AM and wrap them separately inside a cool banana-leaf box.", 14),
            ("customer", "Awesome, I placed the order SFC-DEMO-3011—thank you so much!", 10),
        ],
    ),
]


CART_SEEDS = [
    ("ananya.customer@agri.in", [("High-Curcumin Lakadong Turmeric", 1), ("Aged Sona Masoori Raw Rice", 5)]),
    ("raghav.customer@agri.in", [("Idukki Whole Black Peppercorns", 1), ("Raw Multiflora Forest Honey", 1)]),
    ("bhavana.customer@agri.in", [("Bhagwa Red Pomegranates", 2), ("Wood-Pressed Groundnut Cooking Oil", 1)]),
]


def _get_user(db, email: str) -> Optional[User]:
    return db.scalar(select(User).where(User.email == email))


def _get_product(db, name: str) -> Optional[Product]:
    return db.scalar(select(Product).where(Product.name == name))


def _build_status_history(order: Order, customer_id: int, farmer_id: int, base_ts: datetime, final_status: str, final_note: Optional[str], reason: Optional[str]) -> list[OrderStatusHistory]:
    entries = [
        OrderStatusHistory(
            order_id=order.id,
            status="pending",
            changed_by=customer_id,
            notes=f"Order placed via {order.payment_method.upper()}.",
            created_at=base_ts,
            updated_at=base_ts,
        )
    ]
    if final_status == "pending":
        return entries

    if final_status == "rejected":
        t1 = base_ts + timedelta(hours=3)
        entries.append(
            OrderStatusHistory(
                order_id=order.id,
                status="rejected",
                changed_by=farmer_id,
                notes=reason or final_note,
                created_at=t1,
                updated_at=t1,
            )
        )
        return entries

    if final_status == "cancelled":
        t1 = base_ts + timedelta(hours=5)
        entries.append(
            OrderStatusHistory(
                order_id=order.id,
                status="accepted",
                changed_by=farmer_id,
                notes="Order confirmed by farm.",
                created_at=base_ts + timedelta(hours=2),
                updated_at=base_ts + timedelta(hours=2),
            )
        )
        changer = customer_id if order.order_number == "SFC-DEMO-3017" else farmer_id
        entries.append(
            OrderStatusHistory(
                order_id=order.id,
                status="cancelled",
                changed_by=changer,
                notes=reason or final_note,
                created_at=t1,
                updated_at=t1,
            )
        )
        return entries

    steps = ["accepted", "processing", "shipped", "delivered"]
    offsets = [timedelta(hours=3), timedelta(hours=14), timedelta(days=1, hours=8), timedelta(days=2, hours=12)]
    for step, off in zip(steps, offsets):
        ts = base_ts + off
        note = final_note if step == final_status else {
            "accepted": "Order accepted; harvest lot reserved.",
            "processing": "Freshly weighed, graded, and packed.",
            "shipped": "Dispatched via regional farm carrier.",
        }[step]
        entries.append(
            OrderStatusHistory(
                order_id=order.id,
                status=step,
                changed_by=farmer_id,
                notes=note,
                created_at=ts,
                updated_at=ts,
            )
        )
        if step == final_status:
            break
    return entries


def seed_realistic_activity() -> None:
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        admin = db.scalar(select(User).where(User.role == "admin"))
        cust_pw = hash_password("Customer@123")

        # 1. Additional Customers
        for cspec in MORE_CUSTOMERS:
            cu = _get_user(db, cspec["email"])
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
                    created_at=now - timedelta(days=34),
                    updated_at=now - timedelta(days=34),
                )
                db.add(cu)
                db.flush()
            if not db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == cu.id)):
                db.add(
                    CustomerProfile(
                        user_id=cu.id,
                        state=cspec["state"],
                        district=cspec["district"],
                        address=cspec["address"],
                    )
                )
            if not db.scalar(select(Cart).where(Cart.customer_id == cu.id)):
                db.add(Cart(customer_id=cu.id))
        db.flush()

        # 2. Additional Multi-item & Single-item Orders across all statuses
        order_meta: dict[str, tuple[Order, datetime]] = {}
        for order_num, c_email, f_email, items_spec, status_val, pay_method, days_ago, del_notes, final_note, reason in MORE_ORDERS:
            existing = db.scalar(select(Order).where(Order.order_number == order_num))
            if existing:
                order_meta[order_num] = (existing, existing.created_at)
                continue
            cust = _get_user(db, c_email)
            farmer = _get_user(db, f_email)
            if not cust or not farmer:
                continue
            cp = db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == cust.id))
            base_ts = now - timedelta(days=days_ago, hours=3)

            item_rows = []
            subtotal = Decimal("0.00")
            for p_name, qty in items_spec:
                prod = _get_product(db, p_name)
                if not prod:
                    continue
                unit_p = Decimal(str(prod.price))
                q_dec = Decimal(str(qty))
                lt = (unit_p * q_dec).quantize(Decimal("0.01"))
                subtotal += lt
                item_rows.append((prod, unit_p, q_dec, lt))
            if not item_rows:
                continue

            if status_val == "delivered":
                pay_status = "paid"
            elif pay_method == "offline":
                pay_status = "offline_arranged"
            else:
                pay_status = "pending"

            order_updated = base_ts + timedelta(days=2, hours=12) if status_val == "delivered" else base_ts + timedelta(hours=6)
            if order_updated > now:
                order_updated = now - timedelta(minutes=5)

            order = Order(
                order_number=order_num,
                customer_id=cust.id,
                farmer_id=farmer.id,
                delivery_name=cust.full_name,
                delivery_mobile=cust.mobile_number,
                delivery_state=cp.state,
                delivery_district=cp.district,
                delivery_address=cp.address,
                delivery_notes=del_notes,
                payment_method=pay_method,
                payment_status=pay_status,
                subtotal_amount=subtotal,
                total_amount=subtotal,
                status=status_val,
                rejection_reason=reason if status_val == "rejected" else None,
                cancellation_reason=reason if status_val == "cancelled" else None,
                created_at=base_ts,
                updated_at=order_updated,
            )
            db.add(order)
            db.flush()

            for prod, unit_p, q_dec, lt in item_rows:
                db.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=prod.id,
                        product_name_snapshot=prod.name,
                        unit_price_snapshot=unit_p,
                        price_unit_snapshot=prod.price_unit,
                        quantity=q_dec,
                        quantity_unit_snapshot=prod.quantity_unit,
                        line_total=lt,
                        created_at=base_ts,
                        updated_at=base_ts,
                    )
                )
            for hist in _build_status_history(order, cust.id, farmer.id, base_ts, status_val, final_note, reason):
                db.add(hist)
            order_meta[order_num] = (order, order_updated)
        db.flush()

        # 3. Verified Reviews linked to delivered orders
        for order_num, p_name, rating_val, desc, days_after in MORE_REVIEWS:
            if order_num not in order_meta:
                continue
            order, delivered_ts = order_meta[order_num]
            prod = _get_product(db, p_name)
            if not prod or order.status != "delivered":
                continue
            exists = db.scalar(
                select(Review).where(
                    Review.order_id == order.id,
                    Review.product_id == prod.id,
                    Review.customer_id == order.customer_id,
                )
            )
            if exists:
                continue
            oi = db.scalar(
                select(OrderItem).where(OrderItem.order_id == order.id, OrderItem.product_id == prod.id)
            )
            r_ts = min(now - timedelta(hours=2), delivered_ts + timedelta(days=days_after))
            db.add(
                Review(
                    order_id=order.id,
                    order_item_id=oi.id if oi else None,
                    customer_id=order.customer_id,
                    farmer_id=order.farmer_id,
                    product_id=prod.id,
                    rating=rating_val,
                    description=desc,
                    is_active=True,
                    created_at=r_ts,
                    updated_at=r_ts,
                )
            )
        db.flush()

        all_farmers = db.scalars(select(User).where(User.role == "farmer")).all()
        for f in all_farmers:
            recalculate_farmer_rating(db, f.id)

        # 4. Community Posts across all 8 categories
        post_cats = {c.name: c for c in db.scalars(select(PostCategory)).all()}
        for author_email, cat_name, title, desc, days_ago in MORE_POSTS:
            author = _get_user(db, author_email)
            if not author or cat_name not in post_cats:
                continue
            existing_post = db.scalar(
                select(CommunityPost).where(CommunityPost.author_id == author.id, CommunityPost.title == title)
            )
            if existing_post:
                continue
            pts = now - timedelta(days=days_ago, hours=4)
            db.add(
                CommunityPost(
                    author_id=author.id,
                    category_id=post_cats[cat_name].id,
                    title=title,
                    description=desc,
                    image_url=None,
                    is_active=True,
                    likes_count=0,
                    comments_count=0,
                    created_at=pts,
                    updated_at=pts,
                )
            )
        db.flush()

        # 5. Threaded Comments & Replies across community posts
        for post_title, comments_list in POST_COMMENTS_SPEC.items():
            post = db.scalar(select(CommunityPost).where(CommunityPost.title == post_title))
            if not post:
                continue
            for author_email, content, days_ago, reply_spec in comments_list:
                author = _get_user(db, author_email)
                if not author:
                    continue
                comment = db.scalar(
                    select(PostComment).where(
                        PostComment.post_id == post.id,
                        PostComment.author_id == author.id,
                        PostComment.content == content,
                    )
                )
                c_ts = now - timedelta(days=days_ago)
                if not comment:
                    comment = PostComment(
                        post_id=post.id,
                        author_id=author.id,
                        content=content,
                        is_active=True,
                        created_at=c_ts,
                        updated_at=c_ts,
                    )
                    db.add(comment)
                    db.flush()
                if reply_spec:
                    r_email, r_content = reply_spec
                    r_author = _get_user(db, r_email)
                    if r_author and not db.scalar(
                        select(PostComment).where(
                            PostComment.post_id == post.id,
                            PostComment.parent_comment_id == comment.id,
                            PostComment.author_id == r_author.id,
                            PostComment.content == r_content,
                        )
                    ):
                        r_ts = min(now - timedelta(hours=1), c_ts + timedelta(hours=6))
                        db.add(
                            PostComment(
                                post_id=post.id,
                                author_id=r_author.id,
                                parent_comment_id=comment.id,
                                content=r_content,
                                is_active=True,
                                created_at=r_ts,
                                updated_at=r_ts,
                            )
                        )
        db.flush()

        # 6. Realistic Likes across all posts and resync likes_count / comments_count
        all_posts = db.scalars(select(CommunityPost).order_by(CommunityPost.id)).all()
        liker_pool = [
            u for u in db.scalars(select(User).where(User.role.in_(["farmer", "customer"]))).all()
            if u.email not in {"nagamani.rejected@agri.in"}
        ]
        for idx, post in enumerate(all_posts):
            target_likers = []
            # Deterministic varied set of 2-6 likes per post
            count = 2 + (idx % 5)
            for offset in range(count):
                cand = liker_pool[(idx * 3 + offset) % len(liker_pool)]
                if cand.id != post.author_id:
                    target_likers.append(cand)
            for liker in target_likers:
                if not db.scalar(
                    select(PostLike).where(PostLike.post_id == post.id, PostLike.user_id == liker.id)
                ):
                    db.add(PostLike(post_id=post.id, user_id=liker.id))
        db.flush()

        for post in all_posts:
            post.likes_count = db.scalar(
                select(func.count(PostLike.id)).where(PostLike.post_id == post.id)
            ) or 0
            post.comments_count = db.scalar(
                select(func.count(PostComment.id)).where(
                    PostComment.post_id == post.id,
                    PostComment.is_active.is_(True),
                )
            ) or 0

        # 7. Direct Conversations & Messages
        for c_email, f_email, p_name, msgs in CONVERSATIONS_SPEC:
            cust = _get_user(db, c_email)
            farmer = _get_user(db, f_email)
            if not cust or not farmer:
                continue
            existing_conv = db.scalar(
                select(Conversation).where(Conversation.customer_id == cust.id, Conversation.farmer_id == farmer.id)
            )
            if existing_conv:
                continue
            prod = _get_product(db, p_name)
            last_ts = now - timedelta(hours=msgs[-1][2])
            conv = Conversation(
                customer_id=cust.id,
                farmer_id=farmer.id,
                product_id=prod.id if prod else None,
                last_message_at=last_ts,
                created_at=now - timedelta(hours=msgs[0][2]),
                updated_at=last_ts,
            )
            db.add(conv)
            db.flush()
            for i, (who, text, hrs_ago) in enumerate(msgs):
                sender_id = cust.id if who == "customer" else farmer.id
                m_ts = now - timedelta(hours=hrs_ago)
                is_last = i == len(msgs) - 1
                db.add(
                    Message(
                        conversation_id=conv.id,
                        sender_id=sender_id,
                        content=text,
                        is_read=not is_last,
                        read_at=None if is_last else m_ts + timedelta(minutes=12),
                        created_at=m_ts,
                        updated_at=m_ts,
                    )
                )

        # 8. Active Cart Items (only when cart is currently empty)
        for c_email, entries in CART_SEEDS:
            cust = _get_user(db, c_email)
            if not cust:
                continue
            cart = db.scalar(select(Cart).where(Cart.customer_id == cust.id))
            if not cart:
                cart = Cart(customer_id=cust.id)
                db.add(cart)
                db.flush()
            existing_count = db.scalar(select(func.count(CartItem.id)).where(CartItem.cart_id == cart.id)) or 0
            if existing_count > 0:
                continue
            for p_name, qty in entries:
                prod = _get_product(db, p_name)
                if prod and prod.is_active and Decimal(str(prod.available_quantity)) >= Decimal(str(qty)):
                    db.add(CartItem(cart_id=cart.id, product_id=prod.id, quantity=Decimal(str(qty))))

        # 9. Notifications (mix of read & unread across roles)
        notifications_spec = [
            ("ramesh.farmer@agri.in", "order_rejected", "Order SFC-DEMO-3016 Rejected", "You declined order SFC-DEMO-3016 (same-day harvest cutoff).", "/farmer/orders", True, 10),
            ("suresh.farmer@agri.in", "new_review", "New 5-Star Customer Review", "Bhavana Rao rated Aged Sona Masoori Raw Rice 5 stars.", "/farmer/profile", True, 27),
            ("suresh.farmer@agri.in", "new_review", "New 5-Star Customer Review", "Meenakshi Iyer rated Finger Millet (Ragi) Grain 5 stars.", "/farmer/profile", False, 8),
            ("kavitha.farmer@agri.in", "new_order", "New Order Received", "Swathi Reddy placed order SFC-DEMO-3015 for Unpolished Foxtail Millet.", "/farmer/orders", False, 1),
            ("venkat.farmer@agri.in", "new_order", "New Order Received", "Arjun Menon placed order SFC-DEMO-3014 for Sweet Banganapalli Mangoes.", "/farmer/orders", False, 2),
            ("saraswathi.farmer@agri.in", "new_message", "New Message from Bhavana Rao", "Awesome, I placed the order SFC-DEMO-3011—thank you so much!", "/farmer/messages", False, 10),
            ("bhavana.customer@agri.in", "order_processing", "Order SFC-DEMO-3011 Processing", "Saraswathi Devi scheduled your flower harvest for early morning.", "/customer/orders", False, 20),
            ("pooja.customer@agri.in", "order_shipped", "Order SFC-DEMO-3009 Shipped", "Your order SFC-DEMO-3009 is en route via Mysuru cargo van.", "/customer/orders", False, 30),
            ("karthik.customer@agri.in", "order_shipped", "Order SFC-DEMO-3010 Shipped", "Mallikarjun Patil dispatched your moong dal and peppercorns order.", "/customer/orders", False, 26),
            ("teja.customer@agri.in", "order_accepted", "Order SFC-DEMO-3013 Accepted", "Lakshmi Narayana confirmed your pomegranate and brinjal harvest slot.", "/customer/orders", False, 18),
            ("meenakshi.customer@agri.in", "order_delivered", "Order SFC-DEMO-3008 Delivered", "Finger Millet (Ragi) Grain delivered via COD.", "/customer/orders", True, 210),
            ("ananya.customer@agri.in", "new_message", "New Message from Kavitha Reddy", "Happy to pack both together cleanly in kraft pouches.", "/customer/messages", True, 84),
        ]
        if admin:
            notifications_spec.extend([
                (admin.email, "verification_submitted", "Pending Verification: Prabhakar Rao", "Prabhakar Rao (Belagavi district) submitted farm documents for review.", "/admin/verifications", False, 72),
                (admin.email, "contact_inquiry", "Contact Inquiry: Bulk School Kitchen Supply", "From Prasad Murthy (prasad@vidyamandir.edu.in): Looking for weekly millet supply in Hyderabad.", "/admin/notifications", False, 16),
                (admin.email, "contact_inquiry", "Contact Inquiry: Organic Certification Upload Help", "From Nagamani Bai (nagamani.rejected@agri.in): Re-scanning my 1B land extract today, thank you for the note.", "/admin/notifications", True, 48),
                (admin.email, "report_submitted", "New Content Report Pending", "A customer flagged a listing price entry for quick admin verification.", "/admin/complaints", False, 12),
            ])
        for u_email, n_type, title, msg, link, is_read, hrs_ago in notifications_spec:
            u = _get_user(db, u_email)
            if not u:
                continue
            if db.scalar(select(Notification).where(Notification.user_id == u.id, Notification.type == n_type, Notification.title == title)):
                continue
            n_ts = now - timedelta(hours=hrs_ago)
            db.add(
                Notification(
                    user_id=u.id,
                    type=n_type,
                    title=title,
                    message=msg,
                    link_url=link,
                    is_read=is_read,
                    read_at=n_ts + timedelta(minutes=25) if is_read else None,
                    created_at=n_ts,
                    updated_at=n_ts,
                )
            )

        # 10. Reports / Complaints (pending, resolved, dismissed)
        def _first_id(stmt):
            return db.scalar(stmt)

        tomato_id = _first_id(select(Product.id).where(Product.name == "Fresh Organic Roma Tomatoes"))
        mango_post_id = _first_id(select(CommunityPost.id).where(CommunityPost.title == "Pre-harvest waiting interval checklist for vegetable plots"))
        sample_review_id = _first_id(select(Review.id).where(Review.rating == 3))
        sample_comment_id = _first_id(select(PostComment.id).where(PostComment.content.ilike("%sari cloth%")))
        okra_id = _first_id(select(Product.id).where(Product.name == "Crisp Green Okra (Bhindi)"))

        reports_spec = [
            ("raghav.customer@agri.in", "product", tomato_id, "Listed price appears unusually high compared to local mandi", "Checked Roma Tomatoes listing and it shows ₹777/kg—might be a typo by the seller.", "pending", None, 12),
            ("swathi.customer@agri.in", "review", sample_review_id, "Requesting verification of sizing feedback", "Wanted to confirm whether weight matched order pack details.", "pending", None, 28),
            ("pooja.customer@agri.in", "community_post", mango_post_id, "Check pesticide safety disclaimer banner", "Confirming advisory banner shows clearly on mobile screens.", "resolved", "Verified disclaimer banner renders cleanly across desktop and mobile views.", 140),
            ("arjun.customer@agri.in", "post_comment", sample_comment_id, "Clarify filtration advice safety", "Routine moderation review of spray preparation tip.", "dismissed", "Comment contains helpful non-hazardous nozzle maintenance advice; no policy violation.", 190),
            ("nikhil.customer@agri.in", "product", okra_id, "Harvest date label looked older during cache refresh", "Refreshed browser later and date appeared accurate.", "resolved", "Verified live harvest date matches farmer dashboard record; ticket closed.", 240),
        ]
        for rep_email, t_type, t_id, reason, details, st, res_notes, hrs_ago in reports_spec:
            reporter = _get_user(db, rep_email)
            if not reporter or not t_id:
                continue
            if db.scalar(
                select(Report).where(
                    Report.reporter_id == reporter.id,
                    Report.target_type == t_type,
                    Report.target_id == t_id,
                )
            ):
                continue
            r_ts = now - timedelta(hours=hrs_ago)
            db.add(
                Report(
                    reporter_id=reporter.id,
                    target_type=t_type,
                    target_id=t_id,
                    reason=reason,
                    details=details,
                    status=st,
                    resolved_by=admin.id if (admin and st in ("resolved", "dismissed")) else None,
                    resolution_notes=res_notes,
                    created_at=r_ts,
                    updated_at=r_ts + timedelta(hours=2) if st != "pending" else r_ts,
                )
            )

        db.commit()
        print("Supplemental realistic activity seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_realistic_activity()
