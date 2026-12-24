# SchemeSathi – Personalized Government Scheme Awareness and Recommendation Portal

**Tagline:** *"Discover Benefits. Know Your Eligibility. Access Your Schemes."*

SchemeSathi is a full-stack e-governance web application built with **Python (Flask)**, **MySQL 8.0**, **Flask-SQLAlchemy**, **Flask-Login**, **Bootstrap 5**, and **JavaScript**. It helps citizens discover Telangana State Government and Central Government welfare schemes tailored to their profile in **English, Telugu (తెలుగు), and Hindi (हिन्दी)**.

---

## Problem Statement

Many citizens miss out on government scholarships, agricultural support, health insurance, housing grants, and pensions because:
1. Information is fragmented across dozens of departmental portals.
2. Eligibility rules, exceptions, and income ceilings are hard to interpret.
3. Regional language access and required document preparation checklists are often missing.

## Objectives

- Centralize verified Telangana State & Central Government schemes in a normalized MySQL database.
- Provide a transparent, **database-driven rule-based recommendation engine** supporting mandatory/optional criteria, `AND`/`OR` logic groups, exclusions/exceptions, and missing-detail prompts.
- Support **English, Telugu, and Hindi** with translations stored separately for admin review.
- Allow citizens to browse freely, check document checklists, save schemes, and manually track applications.
- Offer a secure, separate **Admin Console** for managing schemes, eligibility rules, documents, categories, translations, users, and messages.

---

## Key Features

- **Home Page**: Hero banner, quick eligibility previews, category grid, How It Works, Featured Verified Schemes, live database statistics, and disclaimer.
- **Public Scheme Explorer**: Keyword search + filters by Category, State, Central/State type, and Active/Expired status.
- **Scheme Details Page**: Overview, benefits, eligibility criteria, structured rule logic preview, step-by-step process, **interactive document checklist** (DB-synced for logged-in users, `localStorage` for guests), official URL button, and last verified date.
- **Personalized Recommendation Engine** (`services/recommendation_engine.py` + `services/eligibility_checker.py`):
  - Works for both guests and logged-in users.
  - Reads eligibility rules dynamically from MySQL.
  - Distinguishes `STRONG_MATCH`, `PARTIAL_MATCH`, `NEEDS_INFO`, and `NOT_ELIGIBLE`.
  - Handles exceptions (e.g., income tax payers excluded from PM-KISAN & APY).
  - Never claims guaranteed approval.
- **Authentication & Profile**: Secure registration/login/logout with Werkzeug password hashing, duplicate email prevention, CSRF protection, and optional privacy-respecting eligibility fields.
- **Saved Schemes & Application Tracker**: Bookmark schemes and manually track statuses (`Planning to Apply`, `Documents Prepared`, `Submitted`, `Under Review`, `Approved`, `Rejected`), reference IDs, submission dates, and personal notes.
- **Multilingual UI & Content**: Switch seamlessly between English, Telugu, and Hindi.
- **Admin Portal** (`/admin/login`): Separate admin authentication, dashboard analytics, full scheme CRUD, archive/delete confirmations, eligibility rule builder, document requirements manager, EN/TE/HI translation editor, categories manager, registered users list, and contact messages inbox.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5.3, Bootstrap Icons |
| Backend | Python, Flask 3.1, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Werkzeug |
| Database | MySQL 8.0 (`utf8mb4_unicode_ci` via PyMySQL) |
| Testing | pytest |

---

## Folder Structure

```text
schemesathi/
├── app.py                     # Flask app factory & entry point
├── config.py                  # Environment-based MySQL & test configs
├── extensions.py              # db, login_manager, csrf instances
├── requirements.txt
├── .env.example
├── models/
│   ├── user.py                # User, UserProfile, AdminUser, ContactMessage
│   ├── category.py            # Category (EN/TE/HI)
│   ├── scheme.py              # Scheme, SchemeTranslation, RuleGroups, Rules, Documents
│   └── application.py         # Recommendation, SavedScheme, Application, UserDocumentChecklist
├── routes/
│   ├── main.py                # Home, About, Contact, Dashboard, Language switch
│   ├── auth.py                # Citizen register/login/logout
│   ├── profile.py             # Profile management
│   ├── schemes.py             # Explore, details, checklist toggle, saved, applications
│   ├── recommendations.py     # Find My Schemes & results
│   └── admin.py               # Separate Admin Console CRUD
├── services/
│   ├── constants.py           # States, 33 Telangana districts, occupations, rule fields
│   ├── i18n.py                # English, Telugu & Hindi UI translation dictionary
│   ├── eligibility_checker.py # AND / OR / Exception rule evaluator
│   ├── recommendation_engine.py
│   └── seed_service.py        # 9 categories, 19 verified schemes + 1 labeled demo expired record
├── templates/                 # Public & Admin Jinja2 templates
├── static/                    # css/, js/, images/ (logo.svg, hero-pattern.svg)
├── database/
│   ├── schema.sql             # Normalized MySQL 8.0 DDL (14 tables)
│   ├── seed.sql               # SQL seed script (UTF-8 / EN+TE+HI)
│   └── init_db.py             # Python DB initializer & SQL exporter
├── docs/
│   └── diagrams.md            # Mermaid ER, Architecture & Workflow diagrams
└── tests/                     # Full pytest suite
```

---

## Setup & Installation (Windows 11 + VS Code)

### 1. Open Project & Activate Virtual Environment

```powershell
cd c:\Users\Dell\Desktop\schemesathi
.venv\Scripts\activate
```

*(If creating a fresh venv: `python -m venv .venv` then `pip install -r requirements.txt`.)*

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and update your MySQL credentials:

```powershell
Copy-Item .env.example .env
```

Edit `.env`:
```env
SECRET_KEY=your-strong-random-secret-key
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=schemesathi

ADMIN_DEFAULT_USERNAME=admin
ADMIN_DEFAULT_EMAIL=admin@schemesathi.gov.in
ADMIN_DEFAULT_PASSWORD=ChangeMe@2026
```

### 3. Initialize MySQL Database

**Option A – Using MySQL CLI + Python Seeder (Recommended):**
```powershell
& "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p -e "SOURCE database/schema.sql;"
python database/init_db.py
```

**Option B – Import Schema & Seed SQL Directly in MySQL Workbench:**
1. Open MySQL Workbench and connect to your local MySQL 8.0 server.
2. Run `database/schema.sql`.
3. Run `database/seed.sql`.
4. Run `python database/init_db.py` once to create the hashed default admin user.

**Quick Demo Without MySQL (Optional SQLite Mode):**
```powershell
$env:DATABASE_URL="sqlite:///schemesathi.db"
python database/init_db.py
```

### 4. Run the Application

```powershell
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

---

## Admin Account Setup

When you run `python database/init_db.py`, the default administrator account is created from `.env`:

- **Admin Portal URL:** `http://127.0.0.1:5000/admin/login`
- **Username:** value of `ADMIN_DEFAULT_USERNAME` (default: `admin`)
- **Password:** value of `ADMIN_DEFAULT_PASSWORD` (fallback dev default: `Admin@12345` — **change in production!**)

---

## Verified Data Policy & Seed Summary

- Seeded with **9 welfare categories**, **19 verified real Telangana State & Central Government schemes** (with official government URLs verified as of `2026-12-24`), and **1 clearly labeled fictional expired demonstration record** (`DEMO-EXPIRED-SAMPLE`) strictly to demonstrate the Active/Expired filter and Admin archival workflow.
- Full **English, Telugu, and Hindi** translations are stored separately in `scheme_translations`, `categories`, and `scheme_documents`.

---

## Running Tests

```powershell
.venv\Scripts\python.exe -m pytest -v
```

---

## Diagrams

See [docs/diagrams.md](docs/diagrams.md) for:
- Database ER Diagram (14 tables)
- System Architecture Diagram
- Recommendation Engine Workflow Diagram

---

## Disclaimer

SchemeSathi is an awareness and recommendation portal for educational and informational purposes. Recommendations indicate potential suitability and do **not** guarantee government approval. Always confirm final eligibility and apply on official government websites.
