from datetime import date, datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    profile = db.relationship(
        "UserProfile", backref="user", uselist=False, cascade="all, delete-orphan"
    )
    saved_schemes = db.relationship(
        "SavedScheme", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    applications = db.relationship(
        "Application", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    recommendations = db.relationship(
        "Recommendation", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    document_checklists = db.relationship(
        "UserDocumentChecklist",
        backref="user",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def get_id(self):
        return f"user:{self.id}"

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f"<User {self.email}>"


class UserProfile(db.Model):
    __tablename__ = "user_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    full_name = db.Column(db.String(120), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=True)
    age = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(30), nullable=True)
    state = db.Column(db.String(80), nullable=True, index=True)
    district = db.Column(db.String(100), nullable=True)
    residence_type = db.Column(db.String(20), nullable=True)  # Rural / Urban
    occupation = db.Column(db.String(80), nullable=True, index=True)
    education_level = db.Column(db.String(80), nullable=True)
    income_range = db.Column(db.String(50), nullable=True)
    annual_income = db.Column(db.Integer, nullable=True)
    social_category = db.Column(db.String(40), nullable=True)  # Optional sensitive
    has_disability = db.Column(db.Boolean, nullable=True)  # Optional sensitive
    disability_percentage = db.Column(db.Integer, nullable=True)

    # Optional scheme-specific eligibility attributes (nullable = not provided)
    is_landowner = db.Column(db.Boolean, nullable=True)
    is_farmer_laborer = db.Column(db.Boolean, nullable=True)
    has_white_ration_card = db.Column(db.Boolean, nullable=True)
    has_pucca_house = db.Column(db.Boolean, nullable=True)
    has_lpg_connection = db.Column(db.Boolean, nullable=True)
    is_street_vendor = db.Column(db.Boolean, nullable=True)
    is_artisan = db.Column(db.Boolean, nullable=True)
    is_income_tax_payer = db.Column(db.Boolean, nullable=True)
    has_girl_child_under_10 = db.Column(db.Boolean, nullable=True)
    is_unmarried = db.Column(db.Boolean, nullable=True)
    is_widow = db.Column(db.Boolean, nullable=True)
    is_government_employee = db.Column(db.Boolean, nullable=True)
    has_mgnregs_card = db.Column(db.Boolean, nullable=True)

    preferred_language = db.Column(db.String(5), default="en", nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    def computed_age(self):
        if self.age is not None:
            return self.age
        if self.date_of_birth:
            today = date.today()
            return (
                today.year
                - self.date_of_birth.year
                - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
            )
        return None

    def to_matching_dict(self) -> dict:
        """Return normalized dictionary consumed by the rule-based recommendation engine."""
        return {
            "full_name": self.full_name,
            "age": self.computed_age(),
            "gender": self.gender or None,
            "state": self.state or None,
            "district": self.district or None,
            "residence_type": self.residence_type or None,
            "occupation": self.occupation or None,
            "education_level": self.education_level or None,
            "annual_income": self.annual_income,
            "income_range": self.income_range or None,
            "social_category": self.social_category or None,
            "has_disability": self.has_disability,
            "disability_percentage": self.disability_percentage,
            "is_landowner": self.is_landowner,
            "is_farmer_laborer": self.is_farmer_laborer,
            "has_white_ration_card": self.has_white_ration_card,
            "has_pucca_house": self.has_pucca_house,
            "has_lpg_connection": self.has_lpg_connection,
            "is_street_vendor": self.is_street_vendor,
            "is_artisan": self.is_artisan,
            "is_income_tax_payer": self.is_income_tax_payer,
            "has_girl_child_under_10": self.has_girl_child_under_10,
            "is_unmarried": self.is_unmarried,
            "is_widow": self.is_widow,
            "is_government_employee": self.is_government_employee,
            "has_mgnregs_card": self.has_mgnregs_card,
        }


class AdminUser(UserMixin, db.Model):
    __tablename__ = "admin_users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(40), default="ADMIN", nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    last_login_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    def get_id(self):
        return f"admin:{self.id}"

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f"<AdminUser {self.username}>"


class ContactMessage(db.Model):
    __tablename__ = "contact_messages"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), nullable=False)
    subject = db.Column(db.String(180), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default="NEW", nullable=False)  # NEW / READ / RESOLVED
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
