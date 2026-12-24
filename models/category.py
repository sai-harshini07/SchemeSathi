from datetime import datetime, timezone
from extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    name_en = db.Column(db.String(120), nullable=False)
    name_te = db.Column(db.String(160), nullable=False)
    name_hi = db.Column(db.String(160), nullable=False)
    description_en = db.Column(db.String(300), nullable=True)
    description_te = db.Column(db.String(350), nullable=True)
    description_hi = db.Column(db.String(350), nullable=True)
    icon = db.Column(db.String(60), default="bi-grid", nullable=False)
    color_hex = db.Column(db.String(16), default="#0d6efd", nullable=False)
    display_order = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    schemes = db.relationship("Scheme", backref="category", lazy="dynamic")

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

    def __repr__(self) -> str:
        return f"<Category {self.slug}>"
