from datetime import datetime, timezone
from extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Scheme(db.Model):
    __tablename__ = "schemes"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(80), unique=True, nullable=False, index=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    scheme_type = db.Column(db.String(20), nullable=False, index=True)  # CENTRAL / STATE
    state = db.Column(db.String(80), default="ALL", nullable=False, index=True)  # Telangana / ALL
    department = db.Column(db.String(220), nullable=False)
    status = db.Column(db.String(20), default="ACTIVE", nullable=False, index=True)  # ACTIVE/EXPIRED/ARCHIVED
    official_url = db.Column(db.String(500), nullable=False)
    source_url = db.Column(db.String(500), nullable=True)
    application_deadline = db.Column(db.Date, nullable=True)
    last_verified_date = db.Column(db.Date, nullable=True)
    is_featured = db.Column(db.Boolean, default=False, nullable=False)
    is_verified = db.Column(db.Boolean, default=True, nullable=False)
    verification_note = db.Column(db.String(300), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    translations = db.relationship(
        "SchemeTranslation",
        backref="scheme",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    rule_groups = db.relationship(
        "EligibilityRuleGroup",
        backref="scheme",
        order_by="EligibilityRuleGroup.display_order",
        cascade="all, delete-orphan",
    )
    documents = db.relationship(
        "SchemeDocument",
        backref="scheme",
        order_by="SchemeDocument.display_order",
        cascade="all, delete-orphan",
    )
    saved_by = db.relationship(
        "SavedScheme", backref="scheme", lazy="dynamic", cascade="all, delete-orphan"
    )
    applications = db.relationship(
        "Application", backref="scheme", lazy="dynamic", cascade="all, delete-orphan"
    )
    recommendations = db.relationship(
        "Recommendation", backref="scheme", lazy="dynamic", cascade="all, delete-orphan"
    )

    def get_translation(self, lang: str = "en"):
        tr = self.translations.filter_by(language_code=lang).first()
        if tr:
            return tr
        return self.translations.filter_by(language_code="en").first()

    def get_name(self, lang: str = "en") -> str:
        tr = self.get_translation(lang)
        return tr.name if tr else self.code

    def __repr__(self) -> str:
        return f"<Scheme {self.code}>"


class SchemeTranslation(db.Model):
    __tablename__ = "scheme_translations"
    __table_args__ = (
        db.UniqueConstraint("scheme_id", "language_code", name="uq_scheme_lang"),
    )

    id = db.Column(db.Integer, primary_key=True)
    scheme_id = db.Column(
        db.Integer, db.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    language_code = db.Column(db.String(5), nullable=False, index=True)  # en / te / hi
    name = db.Column(db.String(220), nullable=False)
    short_description = db.Column(db.String(450), nullable=False)
    description = db.Column(db.Text, nullable=False)
    benefits = db.Column(db.Text, nullable=False)
    eligibility_summary = db.Column(db.Text, nullable=False)
    application_process = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)


class EligibilityRuleGroup(db.Model):
    __tablename__ = "eligibility_rule_groups"

    id = db.Column(db.Integer, primary_key=True)
    scheme_id = db.Column(
        db.Integer, db.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    group_name = db.Column(db.String(140), nullable=False)
    logic_operator = db.Column(db.String(5), default="AND", nullable=False)  # AND / OR
    is_mandatory = db.Column(db.Boolean, default=True, nullable=False)
    is_exception = db.Column(db.Boolean, default=False, nullable=False)
    description_en = db.Column(db.String(350), nullable=True)
    description_te = db.Column(db.String(400), nullable=True)
    description_hi = db.Column(db.String(400), nullable=True)
    display_order = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    rules = db.relationship(
        "EligibilityRule",
        backref="group",
        order_by="EligibilityRule.id",
        cascade="all, delete-orphan",
    )

    def get_description(self, lang: str = "en") -> str:
        if lang == "te" and self.description_te:
            return self.description_te
        if lang == "hi" and self.description_hi:
            return self.description_hi
        return self.description_en or self.group_name


class EligibilityRule(db.Model):
    __tablename__ = "eligibility_rules"

    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(
        db.Integer,
        db.ForeignKey("eligibility_rule_groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    field_name = db.Column(db.String(80), nullable=False, index=True)
    # Operators: EQ, NEQ, GT, GTE, LT, LTE, IN, NOT_IN, BETWEEN, IS_TRUE, IS_FALSE
    operator = db.Column(db.String(20), nullable=False)
    expected_value = db.Column(db.Text, nullable=True)  # JSON or scalar string
    is_mandatory = db.Column(db.Boolean, default=True, nullable=False)
    weight = db.Column(db.Integer, default=10, nullable=False)
    is_sensitive = db.Column(db.Boolean, default=False, nullable=False)
    missing_prompt_en = db.Column(db.String(255), nullable=True)
    missing_prompt_te = db.Column(db.String(300), nullable=True)
    missing_prompt_hi = db.Column(db.String(300), nullable=True)
    explanation_en = db.Column(db.String(300), nullable=True)
    explanation_te = db.Column(db.String(350), nullable=True)
    explanation_hi = db.Column(db.String(350), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    def get_explanation(self, lang: str = "en") -> str:
        if lang == "te" and self.explanation_te:
            return self.explanation_te
        if lang == "hi" and self.explanation_hi:
            return self.explanation_hi
        return self.explanation_en or f"{self.field_name} {self.operator} {self.expected_value}"

    def get_missing_prompt(self, lang: str = "en") -> str:
        if lang == "te" and self.missing_prompt_te:
            return self.missing_prompt_te
        if lang == "hi" and self.missing_prompt_hi:
            return self.missing_prompt_hi
        return self.missing_prompt_en or f"Please provide your {self.field_name.replace('_', ' ')}."


class SchemeDocument(db.Model):
    __tablename__ = "scheme_documents"

    id = db.Column(db.Integer, primary_key=True)
    scheme_id = db.Column(
        db.Integer, db.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    doc_code = db.Column(db.String(60), nullable=False)
    name_en = db.Column(db.String(180), nullable=False)
    name_te = db.Column(db.String(220), nullable=True)
    name_hi = db.Column(db.String(220), nullable=True)
    description_en = db.Column(db.String(350), nullable=True)
    description_te = db.Column(db.String(400), nullable=True)
    description_hi = db.Column(db.String(400), nullable=True)
    is_required = db.Column(db.Boolean, default=True, nullable=False)
    display_order = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    def get_name(self, lang: str = "en") -> str:
        if lang == "te" and self.name_te:
            return self.name_te
        if lang == "hi" and self.name_hi:
            return self.name_hi
        return self.name_en

    def get_description(self, lang: str = "en") -> str:
        if lang == "te" and self.description_te:
            return self.description_te
        if lang == "hi" and self.description_hi:
            return self.description_hi
        return self.description_en or ""
