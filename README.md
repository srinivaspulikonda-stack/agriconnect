# Smart Farmer Connect

**Secure Farmer-to-Customer Marketplace and Agricultural Knowledge-Sharing Platform**

---

## 1. Project Introduction
**Smart Farmer Connect** is a full-stack web application designed to connect verified agricultural producers directly with customers while providing a collaborative knowledge-sharing community for farmers. By removing intermediaries, enforcing administrator document verification, and offering real-time inventory and order management, the platform empowers farmers with fair farm-gate pricing and guarantees customers transparent, trustworthy access to fresh produce.

## 2. Problem Statement
Traditional agricultural supply chains involve multiple intermediaries that reduce farmer profit margins and increase retail prices for consumers. Meanwhile, consumers lack assurance about the authenticity of farm sellers, and farmers often lack a dedicated digital space to discuss crop diseases, organic practices, fertilizers, and irrigation challenges with peers.

## 3. Project Objectives
- Eliminate unnecessary middlemen through a direct farmer-to-customer marketplace.
- Establish buyer trust via mandatory administrator verification of farmer identity documents and farm details.
- Protect farmer privacy by storing identity verification documents in access-controlled storage never exposed publicly.
- Provide complete shopping cart, stock-validated transactional checkout, and order status tracking workflows.
- Foster an agricultural knowledge-sharing community with category filters, crop photos, nested comments, likes, and safety advisories on pesticide discussions.
- Enable direct farmer-customer communication, verified purchase reviews, in-app notifications, and multilingual support (English & Telugu).

## 4. Features
- **Public Landing & Marketplace:** Hero section, 3-step workflow, platform features, featured products, verified farmers directory, live PostgreSQL statistics, location & price filters, and sorting.
- **Role-Based Authentication & Security:** Separate registration for Farmers and Customers, bcrypt password hashing, JWT authentication with server-side `token_version` logout/suspension invalidation, password reset tokens, and rate limiting.
- **Farmer Verification Workflow:** Upload identity document & optional farm photos, administrator review/approval/rejection with feedback, resubmission support, and automatic Verified Farmer badge.
- **Farmer Portal (11 Modules):** Overview statistics, Profile & photo upload, Verification status, My Products, Add Product (restricted to verified farmers), Manage Orders, Direct Messages, Farmer Community, Notifications, Settings, and Logout.
- **Customer Portal:** Dashboard overview, Shopping Cart with stock validation, Transactional Checkout (COD / Offline arrangement), Order tracking & cancellation, Delivered-order Ratings & Reviews, Direct Messages, Notifications, and Profile.
- **Farmer Community:** 8 agricultural categories, crop image uploads, likes, nested comments/replies, search, spam/abuse reporting, and mandatory expert-consultation disclaimer on Pesticide Information posts.
- **Administrator Control Center (12 Modules):** Live stats, Farmer & Customer account management (suspend/reactivate), Verification Queue & private document inspection, Product & Order monitoring, Community & Review moderation, Complaints resolution, and Notifications.
- **Bilingual UI:** Seamless switching between **English** and **తెలుగు (Telugu)** from the navigation bar and user settings.

## 5. Technology Stack
- **Frontend:** React.js (Vite), Tailwind CSS, React Router, Axios, Lucide React icons
- **Backend:** Python 3.10+, FastAPI, SQLAlchemy ORM 2.0, Pydantic v2, Alembic, python-jose (JWT), bcrypt
- **Database:** PostgreSQL
- **Media Storage:** Cloudinary SDK (with secure local file storage fallback when Cloudinary credentials are blank)
- **Testing & API Tooling:** Pytest, FastAPI TestClient, Playwright, Postman (`SmartFarmerConnect.postman_collection.json`)

## 6. Project Architecture
```text
AGRICONNECT/
├── backend/
│   ├── alembic/                  # Database migrations
│   ├── app/
│   │   ├── dependencies/         # JWT auth & RBAC guards
│   │   ├── models/               # Normalized SQLAlchemy ORM models (21 tables)
│   │   ├── routers/              # Modular FastAPI REST API routers
│   │   ├── schemas/              # Pydantic request/response schemas
│   │   ├── scripts/              # Seed script (categories & admin bootstrap)
│   │   ├── security/             # Bcrypt hashing, JWT & password reset helpers
│   │   ├── services/             # Shared serializers & notification services
│   │   ├── utils/                # File validation/storage & sliding-window rate limiter
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── scripts/pg_local.ps1      # Optional isolated PostgreSQL 19 cluster helper (port 5433)
│   ├── tests/                    # End-to-end & security integration tests
│   ├── .env.example
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/           # Navbar, Footer, ProductCard, Badges, ProtectedRoute
│   │   ├── context/              # AuthContext, CartContext, LanguageContext, ToastContext
│   │   ├── layouts/              # PublicLayout & DashboardLayout
│   │   ├── locales/              # en.js & te.js translation files
│   │   ├── pages/
│   │   │   ├── public/           # Home, Marketplace, ProductDetail, Community, Auth, Info
│   │   │   ├── farmer/           # Overview, Profile, Verification, Products, AddProduct, Orders
│   │   │   ├── customer/         # Overview, Cart, Orders, Reviews, Profile
│   │   │   ├── admin/            # Dashboard, Farmers, Verifications, Customers, Products, Orders, Community, Reviews, Complaints
│   │   │   └── shared/           # Messages, Notifications, Settings
│   │   ├── services/             # Axios instance with JWT & 401 handling
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── SmartFarmerConnect.postman_collection.json
├── .gitignore
└── README.md
```

## 7. Database Design (PostgreSQL)
Normalized relational schema managed via Alembic migrations:
1. `users` (accounts, roles, `token_version`, `is_suspended`)
2. `password_reset_tokens` (SHA-256 hashed single-use reset tokens)
3. `farmer_profiles` (location, verification flags, aggregated rating)
4. `customer_profiles` (delivery location & contact profile)
5. `farmer_verifications` (private document reference, farm photos, admin review)
6. `product_categories` (8 seeded agricultural categories)
7. `products` (non-negative price/stock constraints, indexed location & catalog filters)
8. `carts`
9. `cart_items` (unique per cart & product, positive quantity constraint)
10. `orders` (per-farmer orders, idempotency protection, COD/offline payment)
11. `order_items` (price & unit snapshots at checkout time)
12. `order_status_history` (full status audit trail)
13. `post_categories` (8 seeded categories, pesticide disclaimer flag)
14. `community_posts`
15. `post_comments` (supports nested replies via `parent_comment_id`)
16. `post_likes` (unique per post & user)
17. `conversations` (unique per customer & farmer pair)
18. `messages` (read receipts & timestamps)
19. `reviews` (1–5 rating constraint, unique per delivered order + product + customer)
20. `notifications`
21. `reports` (unique per reporter + target)

---

## 8. Installation & Setup Instructions (Windows PowerShell)

### Prerequisites
- Python 3.10+
- Node.js 20+ and npm
- PostgreSQL 16+ (or PostgreSQL 19 installed at `C:\Program Files\PostgreSQL\19\bin`)

### Step 1: Clone / Open Project Directory
```powershell
cd C:\Users\srini\Downloads\AGRICONNECT
```

### Step 2: Backend Environment Setup
```powershell
cd backend
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `backend\.env` with your PostgreSQL credentials (`DATABASE_URL` and `TEST_DATABASE_URL`), a strong random `JWT_SECRET_KEY`, `ADMIN_PASSWORD`, and optional `CLOUDINARY_*` keys.

> **Quick Local PostgreSQL Cluster Option:** If you want an isolated project-local PostgreSQL 19 cluster on port `5433` without modifying your system PostgreSQL instance:
> ```powershell
> cd C:\Users\srini\Downloads\AGRICONNECT
> powershell -ExecutionPolicy Bypass -File .\backend\scripts\pg_local.ps1 -Action start
> ```
> Then set `DATABASE_URL=postgresql+psycopg://postgres@127.0.0.1:5433/smart_farmer_connect` in `backend\.env`.

### Step 3: Run Database Migrations & Seed Initial Data
```powershell
cd C:\Users\srini\Downloads\AGRICONNECT\backend
alembic upgrade head
python -m app.scripts.seed
```
This creates all tables, seeds the 8 product categories and 8 community categories, and creates the initial administrator account configured in `.env`.

### Step 4: Frontend Setup
```powershell
cd C:\Users\srini\Downloads\AGRICONNECT\frontend
npm install
```

---

## 9. Running the Application (Windows PowerShell)

### Start Backend API Server
```powershell
cd C:\Users\srini\Downloads\AGRICONNECT\backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- FastAPI Swagger UI: `http://127.0.0.1:8000/docs`
- FastAPI ReDoc: `http://127.0.0.1:8000/redoc`

### Start Frontend Development Server
Open a second PowerShell terminal:
```powershell
cd C:\Users\srini\Downloads\AGRICONNECT\frontend
npm run dev
```
- Application URL: `http://localhost:5173`

---

## 10. API Documentation Summary (`/api/v1`)
- **Auth:** `/auth/register/farmer`, `/auth/register/customer`, `/auth/login`, `/auth/logout`, `/auth/me`, `/auth/forgot-password`, `/auth/reset-password`, `/auth/change-password`
- **Farmers & Customers:** `/farmers/public`, `/farmers/me/profile`, `/farmers/me/dashboard`, `/customers/me/profile`
- **Verification:** `/verification/me`, `/verification/submit`, `/verification/{id}/document` (RBAC-restricted)
- **Products:** `/products/categories`, `/products`, `/products/mine`, `/products/{id}`, `/products/{id}/availability`
- **Cart & Orders:** `/cart`, `/cart/items`, `/orders/checkout`, `/orders/customer`, `/orders/farmer`, `/orders/{id}/status`
- **Community:** `/community/categories`, `/community/posts`, `/community/posts/{id}/toggle-like`, `/community/posts/{id}/comments`, `/community/reports`
- **Messaging, Reviews, Notifications:** `/messages/conversations`, `/reviews/product/{id}`, `/reviews`, `/notifications`
- **Admin:** `/admin/stats`, `/admin/verifications`, `/admin/verifications/{id}/decision`, `/admin/farmers`, `/admin/customers`, `/admin/users/{id}/status`, `/admin/products`, `/admin/orders`, `/admin/community/posts`, `/admin/reviews`, `/admin/reports`

Import `SmartFarmerConnect.postman_collection.json` into Postman for interactive endpoint testing.

---

## 11. Testing Instructions
Run the backend integration & security test suite against PostgreSQL:
```powershell
cd C:\Users\srini\Downloads\AGRICONNECT\backend
pytest -v
```
Build the frontend for production:
```powershell
cd C:\Users\srini\Downloads\AGRICONNECT\frontend
npm run build
```
#   a g r i c o n n e c t  
 