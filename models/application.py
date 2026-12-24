import json
from datetime import datetime, timezone
from extensions import db


def utcnow():
    return datetime.now(timezone.utc)


APPLICATION_STATUSES = [
    "Planning to Apply",
    "Documents Prepared",
    "Submitted",
    "Under Review",
    "Approved",
    "Rejected",
]


class Recommendation(db.Model):
    __tablename__ = "recommendations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    session_token = db.Column(db.String(64), nullable=True, index=True)
    scheme_id = db.Column(
        db.Integer, db.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # STRONG_MATCH / PARTIAL_MATCH / NEEDS_INFO / NOT_ELIGIBLE
    match_status = db.Column(db.String(25), nullable=False, index=True)
    match_score = db.Column(db.Float, default=0.0, nullable=False)
    mandatory_passed = db.Column(db.Integer, default=0, nullable=False)
    mandatory_total = db.Column(db.Integer, default=0, nullable=False)
    optional_passed = db.Column(db.Integer, default=0, nullable=False)
    optional_total = db.Column(db.Integer, default=0, nullable=False)
    missing_fields_json = db.Column(db.Text, nullable=True)
    reasons_json = db.Column(db.Text, nullable=True)
    generated_at = db.Column(db.DateTime, default=utcnow, nullable=False, index=True)

    @property
    def missing_fields(self) -> list:
        try:
            return json.loads(self.missing_fields_json) if self.missing_fields_json else []
        except ValueError:
            return []

    @property
    def reasons(self) -> list:
        try:
            return json.loads(self.reasons_json) if self.reasons_json else []
        except ValueError:
            return []


class SavedScheme(db.Model):
    __tablename__ = "saved_schemes"
    __table_args__ = (
        db.UniqueConstraint("user_id", "scheme_id", name="uq_user_saved_scheme"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scheme_id = db.Column(
        db.Integer, db.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    notes = db.Column(db.String(400), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)


class Application(db.Model):
    __tablename__ = "applications"
    __table_args__ = (
        db.UniqueConstraint("user_id", "scheme_id", name="uq_user_application_scheme"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scheme_id = db.Column(
        db.Integer, db.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status = db.Column(db.String(40), default="Planning to Apply", nullable=False, index=True)
    reference_number = db.Column(db.String(120), nullable=True)
    submission_date = db.Column(db.Date, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)


class UserDocumentChecklist(db.Model):
    __tablename__ = "user_document_checklists"
    __table_args__ = (
        db.UniqueConstraint("user_id", "document_id", name="uq_user_document_checklist"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scheme_id = db.Column(
        db.Integer, db.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    document_id = db.Column(
        db.Integer,
        db.ForeignKey("scheme_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    is_prepared = db.Column(db.Boolean, default=False, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)
