# SchemeSathi – Diagrams

## 1. Database Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o| USER_PROFILES : has
    USERS ||--o{ SAVED_SCHEMES : saves
    USERS ||--o{ APPLICATIONS : tracks
    USERS ||--o{ RECOMMENDATIONS : receives
    USERS ||--o{ USER_DOCUMENT_CHECKLISTS : checks

    CATEGORIES ||--o{ SCHEMES : classifies
    SCHEMES ||--o{ SCHEME_TRANSLATIONS : translated_in
    SCHEMES ||--o{ ELIGIBILITY_RULE_GROUPS : defines
    ELIGIBILITY_RULE_GROUPS ||--o{ ELIGIBILITY_RULES : contains
    SCHEMES ||--o{ SCHEME_DOCUMENTS : requires
    SCHEMES ||--o{ SAVED_SCHEMES : bookmarked_as
    SCHEMES ||--o{ APPLICATIONS : tracked_in
    SCHEMES ||--o{ RECOMMENDATIONS : matched_in
    SCHEME_DOCUMENTS ||--o{ USER_DOCUMENT_CHECKLISTS : marked_in

    USERS {
        int id PK
        string full_name
        string email UK
        string password_hash
        bool is_active
        datetime created_at
        datetime updated_at
    }

    USER_PROFILES {
        int id PK
        int user_id FK
        string state
        string district
        int age
        string occupation
        string education_level
        string income_range
        string social_category
        bool has_disability
        string preferred_language
    }

    ADMIN_USERS {
        int id PK
        string username UK
        string email UK
        string full_name
        string password_hash
        string role
        datetime last_login_at
    }

    CATEGORIES {
        int id PK
        string slug UK
        string name_en
        string name_te
        string name_hi
        string icon
        int display_order
    }

    SCHEMES {
        int id PK
        string code UK
        int category_id FK
        string scheme_type
        string state
        string department
        string status
        string official_url
        date application_deadline
        date last_verified_date
        bool is_verified
    }

    SCHEME_TRANSLATIONS {
        int id PK
        int scheme_id FK
        string language_code
        string name
        text description
        text benefits
        text eligibility_summary
        text application_process
    }

    ELIGIBILITY_RULE_GROUPS {
        int id PK
        int scheme_id FK
        string group_name
        string logic_operator
        bool is_mandatory
        bool is_exception
    }

    ELIGIBILITY_RULES {
        int id PK
        int group_id FK
        string field_name
        string operator
        text expected_value
        bool is_mandatory
        int weight
        bool is_sensitive
    }

    SCHEME_DOCUMENTS {
        int id PK
        int scheme_id FK
        string doc_code
        string name_en
        string name_te
        string name_hi
        bool is_required
    }

    RECOMMENDATIONS {
        int id PK
        int user_id FK
        string session_token
        int scheme_id FK
        string match_status
        float match_score
        text missing_fields_json
        text reasons_json
    }

    SAVED_SCHEMES {
        int id PK
        int user_id FK
        int scheme_id FK
        string notes
    }

    APPLICATIONS {
        int id PK
        int user_id FK
        int scheme_id FK
        string status
        string reference_number
        date submission_date
        text notes
    }

    USER_DOCUMENT_CHECKLISTS {
        int id PK
        int user_id FK
        int scheme_id FK
        int document_id FK
        bool is_prepared
    }

    CONTACT_MESSAGES {
        int id PK
        string name
        string email
        string subject
        text message
        string status
    }
```

## 2. System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client["Frontend Layer (Responsive Browser UI)"]
        UI["HTML5 + CSS3 + JavaScript + Bootstrap 5"]
        I18N_UI["Language Switcher (EN / TE / HI)"]
        DOCS_JS["Interactive Document Checklist & Form Helpers"]
    end

    subgraph FlaskApp["Backend Layer (Python + Flask)"]
        BLUEPRINTS["Route Blueprints: main, auth, profile, schemes, recommendations, admin"]
        AUTH["Flask-Login + Werkzeug Hashing + CSRF Protection"]
        I18N_SVC["services/i18n.py (UI Dictionary)"]
        REC["services/recommendation_engine.py"]
        ELIG["services/eligibility_checker.py (AND / OR / Exception Evaluator)"]
    end

    subgraph DataLayer["Database Layer (MySQL 8.0 / utf8mb4)"]
        ORM["Flask-SQLAlchemy Models"]
        DB[("MySQL Database: schemesathi (14 normalized tables)")]
    end

    UI --> BLUEPRINTS
    I18N_UI --> I18N_SVC
    DOCS_JS --> BLUEPRINTS
    BLUEPRINTS --> AUTH
    BLUEPRINTS --> REC
    REC --> ELIG
    ELIG --> ORM
    BLUEPRINTS --> ORM
    ORM --> DB
```

## 3. Recommendation Engine Workflow Diagram

```mermaid
flowchart TD
    A["User Enters Details (Profile or Guest Form)"] --> B["Normalize Profile Dict (age, income range, optional attributes)"]
    B --> C["Fetch ACTIVE Schemes from MySQL"]
    C --> D["For Each Scheme: Load Rule Groups & Rules"]
    D --> E{"Evaluate AND / OR Groups (3-Valued Logic)"}
    E -->|"Exception Group Triggered"| F["Mark NOT_ELIGIBLE (Exclusion Applies)"]
    E -->|"Mandatory Group Failed"| G["Mark NOT_ELIGIBLE"]
    E -->|"All Mandatory Passed"| H["Mark STRONG_MATCH (80-100 Score)"]
    E -->|"Missing Mandatory Fields"| I{"Known Ratio >= 50%?"}
    I -->|"Yes"| J["Mark PARTIAL_MATCH + List Missing Prompts"]
    I -->|"No"| K["Mark NEEDS_INFO + List Missing Prompts"]
    H --> L["Rank by Status, Score & Featured Flag"]
    J --> L
    K --> L
    F --> M["Persist Snapshot in recommendations Table"]
    G --> M
    L --> M
    M --> N["Display Results with Explanations, Documents & Official Portal URL"]
```
