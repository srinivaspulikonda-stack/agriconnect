from datetime import date

from app.config import get_settings
from tests.conftest import make_test_pdf_bytes, make_test_png_bytes


API = "/api/v1"


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_full_platform_workflows(client):
    settings = get_settings()

    # 1. Health & Categories
    r = client.get(f"{API}/health")
    assert r.status_code == 200
    assert r.json()["database"] == "connected"

    prod_cats = client.get(f"{API}/products/categories").json()
    assert len(prod_cats) == 8
    veg_cat_id = next(c["id"] for c in prod_cats if c["name"] == "Vegetables")

    post_cats = client.get(f"{API}/community/categories").json()
    assert len(post_cats) == 8
    pesticide_cat_id = next(c["id"] for c in post_cats if c["name"] == "Pesticide Information")
    disease_cat_id = next(c["id"] for c in post_cats if c["name"] == "Crop Diseases")

    # 2. Registration validation & Auth (Farmer + Customer + Admin)
    # Missing mandatory 1B and Aadhaar documents blocked
    missing_docs = client.post(
        f"{API}/auth/register/farmer",
        data={
            "full_name": "Ramesh Kumar",
            "email": "ramesh@farm.in",
            "mobile_number": "9876543210",
            "password": "Farmer@123",
            "confirm_password": "Farmer@123",
            "state": "Andhra Pradesh",
            "district": "Guntur",
            "village": "Mangalagiri",
            "farm_address": "Survey 42, Green Road",
        },
    )
    assert missing_docs.status_code == 422

    bad_pw = client.post(
        f"{API}/auth/register/farmer",
        data={
            "full_name": "Ramesh Kumar",
            "email": "ramesh@farm.in",
            "mobile_number": "9876543210",
            "password": "weak",
            "confirm_password": "weak",
            "state": "Andhra Pradesh",
            "district": "Guntur",
            "village": "Mangalagiri",
            "farm_address": "Survey 42, Green Road",
        },
        files=[
            ("aadhaar_document", ("aadhaar.pdf", make_test_pdf_bytes(), "application/pdf")),
            ("land_1b_document", ("land_1b.pdf", make_test_pdf_bytes(), "application/pdf")),
        ],
    )
    assert bad_pw.status_code == 422

    bad_file = client.post(
        f"{API}/auth/register/farmer",
        data={
            "full_name": "Ramesh Kumar",
            "email": "ramesh@farm.in",
            "mobile_number": "9876543210",
            "password": "Farmer@123",
            "confirm_password": "Farmer@123",
            "state": "Andhra Pradesh",
            "district": "Guntur",
            "village": "Mangalagiri",
            "farm_address": "Survey 42, Green Road",
        },
        files=[
            ("aadhaar_document", ("evil.pdf", b"not-a-pdf", "application/pdf")),
            ("land_1b_document", ("land_1b.pdf", make_test_pdf_bytes(), "application/pdf")),
        ],
    )
    assert bad_file.status_code == 400

    farmer_reg = client.post(
        f"{API}/auth/register/farmer",
        data={
            "full_name": "Ramesh Kumar",
            "email": "ramesh@farm.in",
            "mobile_number": "9876543210",
            "password": "Farmer@123",
            "confirm_password": "Farmer@123",
            "state": "Andhra Pradesh",
            "district": "Guntur",
            "village": "Mangalagiri",
            "farm_address": "Survey 42, Green Road",
        },
        files=[
            ("aadhaar_document", ("aadhaar.pdf", make_test_pdf_bytes(), "application/pdf")),
            ("land_1b_document", ("land_1b.pdf", make_test_png_bytes(), "image/png")),
        ],
    )
    assert farmer_reg.status_code == 201
    farmer_token = farmer_reg.json()["access_token"]
    farmer_id = farmer_reg.json()["user"]["id"]
    assert farmer_reg.json()["user"]["verification_status"] == "pending"

    # Duplicate email & mobile blocked
    dup_email = client.post(
        f"{API}/auth/register/customer",
        json={
            "full_name": "Dup User",
            "email": "ramesh@farm.in",
            "mobile_number": "9876543211",
            "password": "User@1234",
            "confirm_password": "User@1234",
            "state": "Telangana",
            "district": "Hyderabad",
            "address": "Plot 12, Jubilee Hills",
        },
    )
    assert dup_email.status_code == 409

    dup_mobile = client.post(
        f"{API}/auth/register/customer",
        json={
            "full_name": "Dup Mobile",
            "email": "other@cust.in",
            "mobile_number": "9876543210",
            "password": "User@1234",
            "confirm_password": "User@1234",
            "state": "Telangana",
            "district": "Hyderabad",
            "address": "Plot 12, Jubilee Hills",
        },
    )
    assert dup_mobile.status_code == 409

    cust_reg = client.post(
        f"{API}/auth/register/customer",
        json={
            "full_name": "Sita Devi",
            "email": "sita@customer.in",
            "mobile_number": "9123456789",
            "password": "Customer@123",
            "confirm_password": "Customer@123",
            "state": "Telangana",
            "district": "Hyderabad",
            "address": "Flat 304, Madhapur",
        },
    )
    assert cust_reg.status_code == 201
    cust_token = cust_reg.json()["access_token"]
    cust_id = cust_reg.json()["user"]["id"]

    # Second customer for isolation checks
    cust2_reg = client.post(
        f"{API}/auth/register/customer",
        json={
            "full_name": "Arjun Rao",
            "email": "arjun@customer.in",
            "mobile_number": "9123456780",
            "password": "Customer@123",
            "confirm_password": "Customer@123",
            "state": "Telangana",
            "district": "Warangal",
            "address": "House 19, Hanamkonda",
        },
    )
    assert cust2_reg.status_code == 201
    cust2_token = cust2_reg.json()["access_token"]
    cust2_id = cust2_reg.json()["user"]["id"]

    # Invalid login
    bad_login = client.post(
        f"{API}/auth/login", json={"email": "sita@customer.in", "password": "WrongPassword1"}
    )
    assert bad_login.status_code == 401

    # Admin login
    admin_login = client.post(
        f"{API}/auth/login",
        json={"email": settings.ADMIN_EMAIL, "password": settings.ADMIN_PASSWORD},
    )
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Unauthorized admin check
    assert client.get(f"{API}/admin/stats").status_code == 401
    assert client.get(f"{API}/admin/stats", headers=auth_headers(farmer_token)).status_code == 403
    assert client.get(f"{API}/admin/stats", headers=auth_headers(cust_token)).status_code == 403

    # Logout & Password Reset
    logout_res = client.post(f"{API}/auth/logout", headers=auth_headers(cust2_token))
    assert logout_res.status_code == 200
    assert client.get(f"{API}/auth/me", headers=auth_headers(cust2_token)).status_code == 401

    forgot_res = client.post(f"{API}/auth/forgot-password", json={"email": "arjun@customer.in"})
    assert forgot_res.status_code == 200
    reset_tok = forgot_res.json()["dev_reset_token"]
    assert reset_tok
    reset_res = client.post(
        f"{API}/auth/reset-password",
        json={
            "token": reset_tok,
            "new_password": "NewCust@123",
            "confirm_password": "NewCust@123",
        },
    )
    assert reset_res.status_code == 200
    cust2_login = client.post(
        f"{API}/auth/login", json={"email": "arjun@customer.in", "password": "NewCust@123"}
    )
    assert cust2_login.status_code == 200
    cust2_token = cust2_login.json()["access_token"]

    # 3. Unverified farmer cannot add products
    unverified_prod = client.post(
        f"{API}/products",
        headers=auth_headers(farmer_token),
        json={
            "category_id": veg_cat_id,
            "name": "Fresh Organic Tomatoes",
            "description": "Sun ripened tomatoes grown with vermicompost.",
            "price": 40.0,
            "price_unit": "per kg",
            "available_quantity": 50.0,
            "quantity_unit": "kg",
        },
    )
    assert unverified_prod.status_code == 403

    # 4. Farmer Verification Workflow
    # Reject invalid spoofed document bytes
    bad_doc = client.post(
        f"{API}/verification/submit",
        headers=auth_headers(farmer_token),
        data={
            "farmer_name": "Ramesh Kumar",
            "mobile_number": "9876543210",
            "farm_location": "Survey 42, Green Road",
            "village": "Mangalagiri",
            "district": "Guntur",
            "farming_experience": "8 years",
            "type_of_farming": "Organic Vegetables",
        },
        files={"identity_document": ("evil.pdf", b"not-a-real-pdf-or-image", "application/pdf")},
    )
    assert bad_doc.status_code == 400

    submit_ver = client.post(
        f"{API}/verification/submit",
        headers=auth_headers(farmer_token),
        data={
            "farmer_name": "Ramesh Kumar",
            "mobile_number": "9876543210",
            "farm_location": "Survey 42, Green Road",
            "village": "Mangalagiri",
            "district": "Guntur",
            "farming_experience": "8 years",
            "type_of_farming": "Organic Vegetables",
        },
        files=[
            ("identity_document", ("aadhaar.pdf", make_test_pdf_bytes(), "application/pdf")),
            ("farm_photos", ("farm.png", make_test_png_bytes(), "image/png")),
        ],
    )
    assert submit_ver.status_code == 201
    ver_id = submit_ver.json()["id"]
    assert submit_ver.json()["status"] == "pending"

    # Private document access control (Aadhaar & 1B)
    assert client.get(f"{API}/verification/{ver_id}/document").status_code == 401
    assert client.get(f"{API}/verification/{ver_id}/document", headers=auth_headers(cust_token)).status_code == 403
    assert client.get(f"{API}/verification/{ver_id}/document?doc_type=aadhaar", headers=auth_headers(farmer_token)).status_code == 200
    assert client.get(f"{API}/verification/{ver_id}/document?doc_type=land_1b", headers=auth_headers(farmer_token)).status_code == 200
    assert client.get(f"{API}/verification/{ver_id}/document?doc_type=aadhaar", headers=auth_headers(admin_token)).status_code == 200
    assert client.get(f"{API}/verification/{ver_id}/document?doc_type=land_1b", headers=auth_headers(admin_token)).status_code == 200

    # Admin rejects first -> farmer notified -> farmer resubmits -> admin approves
    rej_res = client.patch(
        f"{API}/admin/verifications/{ver_id}/decision",
        headers=auth_headers(admin_token),
        json={"action": "reject", "rejection_reason": "Please confirm full survey number."},
    )
    assert rej_res.status_code == 200
    assert rej_res.json()["status"] == "rejected"

    farmer_notifs = client.get(f"{API}/notifications", headers=auth_headers(farmer_token)).json()
    assert farmer_notifs["unread_count"] >= 1

    resubmit_ver = client.post(
        f"{API}/verification/submit",
        headers=auth_headers(farmer_token),
        data={
            "farmer_name": "Ramesh Kumar",
            "mobile_number": "9876543210",
            "farm_location": "Survey 42/B, Green Road",
            "village": "Mangalagiri",
            "district": "Guntur",
            "farming_experience": "8 years",
            "type_of_farming": "Organic Vegetables",
        },
    )
    assert resubmit_ver.status_code == 201
    assert resubmit_ver.json()["status"] == "pending"

    app_res = client.patch(
        f"{API}/admin/verifications/{ver_id}/decision",
        headers=auth_headers(admin_token),
        json={"action": "approve", "admin_notes": "Verified cleanly."},
    )
    assert app_res.status_code == 200
    assert app_res.json()["status"] == "approved"

    # 5. Verified Farmer Product CRUD & Marketplace Search/Filter
    img_upload = client.post(
        f"{API}/products/upload-image",
        headers=auth_headers(farmer_token),
        files={"file": ("tomato.png", make_test_png_bytes(), "image/png")},
    )
    assert img_upload.status_code == 200
    prod_img_url = img_upload.json()["image_url"]

    bad_neg = client.post(
        f"{API}/products",
        headers=auth_headers(farmer_token),
        json={
            "category_id": veg_cat_id,
            "name": "Negative Item",
            "description": "Invalid price product",
            "price": -10,
            "available_quantity": 5,
        },
    )
    assert bad_neg.status_code == 422

    prod_create = client.post(
        f"{API}/products",
        headers=auth_headers(farmer_token),
        json={
            "category_id": veg_cat_id,
            "name": "Fresh Organic Tomatoes",
            "description": "Naturally grown juicy red tomatoes harvested this morning.",
            "image_url": prod_img_url,
            "price": 45.0,
            "price_unit": "per kg",
            "available_quantity": 20.0,
            "quantity_unit": "kg",
            "harvest_date": str(date.today()),
        },
    )
    assert prod_create.status_code == 201
    prod_id = prod_create.json()["id"]

    # Update product & search
    upd_prod = client.put(
        f"{API}/products/{prod_id}",
        headers=auth_headers(farmer_token),
        json={"price": 50.0},
    )
    assert upd_prod.status_code == 200
    assert upd_prod.json()["price"] == 50.0

    search_res = client.get(
        f"{API}/products",
        params={"search": "Tomatoes", "district": "Guntur", "min_price": 30, "max_price": 60, "sort_by": "price_asc"},
    )
    assert search_res.status_code == 200
    assert search_res.json()["total"] == 1

    # 6. Shopping Cart & Transactional Orders
    over_stock = client.post(
        f"{API}/cart/items",
        headers=auth_headers(cust_token),
        json={"product_id": prod_id, "quantity": 25},
    )
    assert over_stock.status_code == 400

    add_cart = client.post(
        f"{API}/cart/items",
        headers=auth_headers(cust_token),
        json={"product_id": prod_id, "quantity": 4},
    )
    assert add_cart.status_code == 201
    assert add_cart.json()["subtotal_amount"] == 200.0

    # Separate cart isolation
    cust2_cart = client.get(f"{API}/cart", headers=auth_headers(cust2_token)).json()
    assert cust2_cart["total_items"] == 0

    # Idempotent checkout
    checkout_payload = {
        "delivery_name": "Sita Devi",
        "delivery_mobile": "9123456789",
        "delivery_state": "Telangana",
        "delivery_district": "Hyderabad",
        "delivery_address": "Flat 304, Madhapur",
        "payment_method": "cod",
        "idempotency_key": "idem-order-001",
    }
    co1 = client.post(f"{API}/orders/checkout", headers=auth_headers(cust_token), json=checkout_payload)
    assert co1.status_code == 201
    order_id = co1.json()[0]["id"]
    assert co1.json()[0]["total_amount"] == 200.0

    co_dup = client.post(f"{API}/orders/checkout", headers=auth_headers(cust_token), json=checkout_payload)
    assert co_dup.status_code == 201
    assert co_dup.json()[0]["id"] == order_id

    # Verify stock decremented from 20 -> 16
    assert client.get(f"{API}/products/{prod_id}").json()["available_quantity"] == 16.0

    # Unauthorized order access blocked
    assert client.get(f"{API}/orders/{order_id}", headers=auth_headers(cust2_token)).status_code == 403

    # Farmer fulfills order -> accepted -> processing -> shipped -> delivered
    for next_st in ("accepted", "processing", "shipped", "delivered"):
        st_res = client.patch(
            f"{API}/orders/{order_id}/status",
            headers=auth_headers(farmer_token),
            json={"status": next_st, "notes": f"Moved to {next_st}"},
        )
        assert st_res.status_code == 200
        assert st_res.json()["status"] == next_st

    # Test cancellation stock restoration on a second order
    client.post(f"{API}/cart/items", headers=auth_headers(cust2_token), json={"product_id": prod_id, "quantity": 6})
    co2 = client.post(
        f"{API}/orders/checkout",
        headers=auth_headers(cust2_token),
        json={
            "delivery_name": "Arjun Rao",
            "delivery_mobile": "9123456780",
            "delivery_state": "Telangana",
            "delivery_district": "Warangal",
            "delivery_address": "House 19, Hanamkonda",
            "payment_method": "offline",
        },
    )
    order2_id = co2.json()[0]["id"]
    assert client.get(f"{API}/products/{prod_id}").json()["available_quantity"] == 10.0
    cancel_res = client.patch(
        f"{API}/orders/{order2_id}/status",
        headers=auth_headers(cust2_token),
        json={"status": "cancelled", "reason": "Ordered by mistake"},
    )
    assert cancel_res.status_code == 200
    assert client.get(f"{API}/products/{prod_id}").json()["available_quantity"] == 16.0

    # 7. Reviews & Ratings
    # Customer 2 whose order was cancelled cannot review
    bad_rev = client.post(
        f"{API}/reviews",
        headers=auth_headers(cust2_token),
        json={"order_id": order2_id, "product_id": prod_id, "rating": 5, "description": "Not delivered yet"},
    )
    assert bad_rev.status_code == 400

    good_rev = client.post(
        f"{API}/reviews",
        headers=auth_headers(cust_token),
        json={"order_id": order_id, "product_id": prod_id, "rating": 5, "description": "Very fresh tomatoes and timely delivery!"},
    )
    assert good_rev.status_code == 201
    assert good_rev.json()["rating"] == 5

    # Prevent duplicate review
    dup_rev = client.post(
        f"{API}/reviews",
        headers=auth_headers(cust_token),
        json={"order_id": order_id, "product_id": prod_id, "rating": 4, "description": "Duplicate attempt"},
    )
    assert dup_rev.status_code == 409

    # Farmer rating updated
    farmer_pub = client.get(f"{API}/farmers/public/{farmer_id}").json()
    assert farmer_pub["average_rating"] == 5.0
    assert farmer_pub["total_reviews"] == 1

    # 8. Farmer Community
    # Customer cannot create post
    cust_post = client.post(
        f"{API}/community/posts",
        headers=auth_headers(cust_token),
        json={"category_id": disease_cat_id, "title": "Customer post", "description": "Should be blocked"},
    )
    assert cust_post.status_code == 403

    post_res = client.post(
        f"{API}/community/posts",
        headers=auth_headers(farmer_token),
        json={
            "category_id": pesticide_cat_id,
            "title": "Yellow spots appearing on tomato leaves",
            "description": "Yellow spots appearing on my tomato plants. Has anyone experienced this problem? Please share your suggestions.",
        },
    )
    assert post_res.status_code == 201
    post_id = post_res.json()["id"]
    assert post_res.json()["requires_pesticide_disclaimer"] is True

    # Like & Comment & Reply
    like1 = client.post(f"{API}/community/posts/{post_id}/toggle-like", headers=auth_headers(cust_token))
    assert like1.status_code == 200 and like1.json()["likes_count"] == 1
    like2 = client.post(f"{API}/community/posts/{post_id}/toggle-like", headers=auth_headers(cust_token))
    assert like2.status_code == 200 and like2.json()["likes_count"] == 0

    c1 = client.post(
        f"{API}/community/posts/{post_id}/comments",
        headers=auth_headers(farmer_token),
        json={"content": "Check underside of leaves for early blight or whiteflies."},
    )
    assert c1.status_code == 201
    comment_id = c1.json()["id"]

    c2 = client.post(
        f"{API}/community/posts/{post_id}/comments",
        headers=auth_headers(cust_token),
        json={"content": "Thank you for sharing this practical tip!", "parent_comment_id": comment_id},
    )
    assert c2.status_code == 201
    post_detail = client.get(f"{API}/community/posts/{post_id}").json()
    assert len(post_detail["comments"]) == 1
    assert len(post_detail["comments"][0]["replies"]) == 1

    # Report & Admin moderation
    rep_res = client.post(
        f"{API}/community/reports",
        headers=auth_headers(cust_token),
        json={"target_type": "community_post", "target_id": post_id, "reason": "Spam check test"},
    )
    assert rep_res.status_code == 201
    report_id = rep_res.json()["id"]
    assert client.post(
        f"{API}/community/reports",
        headers=auth_headers(cust_token),
        json={"target_type": "community_post", "target_id": post_id, "reason": "Duplicate report"},
    ).status_code == 409

    # 9. Direct Messaging
    conv_res = client.post(
        f"{API}/messages/conversations",
        headers=auth_headers(cust_token),
        json={"farmer_id": farmer_id, "product_id": prod_id, "initial_message": "Are organic tomatoes harvested daily?"},
    )
    assert conv_res.status_code == 201
    conv_id = conv_res.json()["id"]

    # Farmer checks unread, reads, replies
    assert client.get(f"{API}/messages/unread-count", headers=auth_headers(farmer_token)).json()["unread_count"] == 1
    assert client.get(f"{API}/messages/conversations/{conv_id}/messages", headers=auth_headers(cust2_token)).status_code == 403
    msgs = client.get(f"{API}/messages/conversations/{conv_id}/messages", headers=auth_headers(farmer_token)).json()
    assert len(msgs) == 1
    assert client.get(f"{API}/messages/unread-count", headers=auth_headers(farmer_token)).json()["unread_count"] == 0

    reply_msg = client.post(
        f"{API}/messages/conversations/{conv_id}/messages",
        headers=auth_headers(farmer_token),
        json={"content": "Yes! Harvested fresh every morning at 6 AM."},
    )
    assert reply_msg.status_code == 201

    # 10. Public stats & Admin moderation & suspension
    pub_stats = client.get(f"{API}/public/stats").json()
    assert pub_stats["registered_farmers"] >= 1
    assert pub_stats["verified_farmers"] >= 1
    assert pub_stats["completed_orders"] >= 1

    admin_stats = client.get(f"{API}/admin/stats", headers=auth_headers(admin_token)).json()
    assert admin_stats["pending_reports"] >= 1

    resolve_res = client.patch(
        f"{API}/admin/reports/{report_id}",
        headers=auth_headers(admin_token),
        json={"status": "resolved", "resolution_notes": "Reviewed and cleared", "deactivate_target": False},
    )
    assert resolve_res.status_code == 200 and resolve_res.json()["status"] == "resolved"

    susp_res = client.patch(
        f"{API}/admin/users/{cust2_id}/status",
        headers=auth_headers(admin_token),
        json={"is_suspended": True, "reason": "Test suspension"},
    )
    assert susp_res.status_code == 200
    assert client.get(f"{API}/auth/me", headers=auth_headers(cust2_token)).status_code == 401
