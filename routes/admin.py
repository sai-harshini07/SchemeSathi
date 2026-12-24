from datetime import datetime, timezone
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from extensions import db
from models import (
    AdminUser,
    Application,
    Category,
    ContactMessage,
    EligibilityRule,
    EligibilityRuleGroup,
    Scheme,
    SchemeDocument,
    SchemeTranslation,
    User,
)
from routes import admin_required, is_admin_logged_in
from services.constants import INDIAN_STATES, RULE_FIELDS, RULE_OPERATORS

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if is_admin_logged_in():
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        identifier = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        admin = AdminUser.query.filter(
            db.or_(
                AdminUser.username == identifier,
                AdminUser.email == identifier.lower(),
            )
        ).first()

        if not admin or not admin.is_active or not admin.check_password(password):
            flash("Invalid administrator credentials.", "danger")
            return render_template("admin/login.html", username=identifier)

        admin.last_login_at = datetime.now(timezone.utc)
        db.session.commit()
        login_user(admin)
        flash(f"Signed in to Admin Portal as {admin.full_name}.", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/login.html", username="")


@admin_bp.route("/logout", methods=["POST", "GET"])
@admin_required
def logout():
    logout_user()
    flash("Signed out of Admin Portal.", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    stats = {
        "total_schemes": Scheme.query.count(),
        "active_schemes": Scheme.query.filter_by(status="ACTIVE").count(),
        "expired_schemes": Scheme.query.filter_by(status="EXPIRED").count(),
        "archived_schemes": Scheme.query.filter_by(status="ARCHIVED").count(),
        "total_users": User.query.count(),
        "total_categories": Category.query.count(),
        "total_applications": Application.query.count(),
        "unread_messages": ContactMessage.query.filter_by(status="NEW").count(),
    }
    recent_schemes = Scheme.query.order_by(Scheme.updated_at.desc()).limit(6).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_schemes=recent_schemes,
        recent_users=recent_users,
    )


# ------------------------------------------------------------------
# Scheme CRUD
# ------------------------------------------------------------------
@admin_bp.route("/schemes")
@admin_required
def schemes_list():
    status_filter = (request.args.get("status") or "").strip().upper()
    query = Scheme.query
    if status_filter in ("ACTIVE", "EXPIRED", "ARCHIVED"):
        query = query.filter_by(status=status_filter)
    schemes = query.order_by(Scheme.updated_at.desc()).all()
    return render_template(
        "admin/schemes_list.html", schemes=schemes, status_filter=status_filter
    )


def _parse_date(raw):
    text = (raw or "").strip()
    if not text:
        return None
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None


@admin_bp.route("/schemes/new", methods=["GET", "POST"])
@admin_required
def scheme_new():
    categories = Category.query.order_by(Category.display_order.asc()).all()
    if request.method == "POST":
        code = (request.form.get("code") or "").strip().upper()
        name_en = (request.form.get("name_en") or "").strip()
        official_url = (request.form.get("official_url") or "").strip()
        if not code or not name_en or not official_url:
            flash("Scheme code, English name, and official URL are required.", "danger")
            return render_template(
                "admin/scheme_form.html",
                scheme=None,
                en_tr=None,
                categories=categories,
                states=INDIAN_STATES,
            )
        if Scheme.query.filter_by(code=code).first():
            flash(f"A scheme with code '{code}' already exists.", "danger")
            return render_template(
                "admin/scheme_form.html",
                scheme=None,
                en_tr=None,
                categories=categories,
                states=INDIAN_STATES,
            )

        scheme = Scheme(
            code=code,
            category_id=int(request.form.get("category_id")),
            scheme_type=request.form.get("scheme_type", "STATE"),
            state=request.form.get("state", "Telangana"),
            department=(request.form.get("department") or "").strip(),
            status=request.form.get("status", "ACTIVE"),
            official_url=official_url,
            source_url=(request.form.get("source_url") or "").strip() or None,
            application_deadline=_parse_date(request.form.get("application_deadline")),
            last_verified_date=_parse_date(request.form.get("last_verified_date")),
            is_featured=bool(request.form.get("is_featured")),
            is_verified=bool(request.form.get("is_verified")),
            verification_note=(request.form.get("verification_note") or "").strip() or None,
        )
        db.session.add(scheme)
        db.session.flush()

        tr = SchemeTranslation(
            scheme_id=scheme.id,
            language_code="en",
            name=name_en,
            short_description=(request.form.get("short_description_en") or name_en).strip(),
            description=(request.form.get("description_en") or name_en).strip(),
            benefits=(request.form.get("benefits_en") or "See official portal.").strip(),
            eligibility_summary=(request.form.get("eligibility_summary_en") or "See official portal.").strip(),
            application_process=(request.form.get("application_process_en") or "Apply on official portal.").strip(),
        )
        db.session.add(tr)
        db.session.commit()
        flash("New scheme created. Now add eligibility rules, documents, and Telugu/Hindi translations.", "success")
        return redirect(url_for("admin.scheme_edit", scheme_id=scheme.id))

    return render_template(
        "admin/scheme_form.html",
        scheme=None,
        en_tr=None,
        categories=categories,
        states=INDIAN_STATES,
    )


@admin_bp.route("/schemes/<int:scheme_id>/edit", methods=["GET", "POST"])
@admin_required
def scheme_edit(scheme_id):
    scheme = Scheme.query.get_or_404(scheme_id)
    en_tr = scheme.translations.filter_by(language_code="en").first()
    categories = Category.query.order_by(Category.display_order.asc()).all()

    if request.method == "POST":
        scheme.category_id = int(request.form.get("category_id", scheme.category_id))
        scheme.scheme_type = request.form.get("scheme_type", scheme.scheme_type)
        scheme.state = request.form.get("state", scheme.state)
        scheme.department = (request.form.get("department") or "").strip()
        scheme.status = request.form.get("status", scheme.status)
        scheme.official_url = (request.form.get("official_url") or scheme.official_url).strip()
        scheme.source_url = (request.form.get("source_url") or "").strip() or None
        scheme.application_deadline = _parse_date(request.form.get("application_deadline"))
        scheme.last_verified_date = _parse_date(request.form.get("last_verified_date"))
        scheme.is_featured = bool(request.form.get("is_featured"))
        scheme.is_verified = bool(request.form.get("is_verified"))
        scheme.verification_note = (request.form.get("verification_note") or "").strip() or None

        if not en_tr:
            en_tr = SchemeTranslation(scheme_id=scheme.id, language_code="en")
            db.session.add(en_tr)
        en_tr.name = (request.form.get("name_en") or en_tr.name or scheme.code).strip()
        en_tr.short_description = (request.form.get("short_description_en") or "").strip()
        en_tr.description = (request.form.get("description_en") or "").strip()
        en_tr.benefits = (request.form.get("benefits_en") or "").strip()
        en_tr.eligibility_summary = (request.form.get("eligibility_summary_en") or "").strip()
        en_tr.application_process = (request.form.get("application_process_en") or "").strip()

        db.session.commit()
        flash("Scheme details updated successfully.", "success")
        return redirect(url_for("admin.scheme_edit", scheme_id=scheme.id))

    return render_template(
        "admin/scheme_form.html",
        scheme=scheme,
        en_tr=en_tr,
        categories=categories,
        states=INDIAN_STATES,
    )


@admin_bp.route("/schemes/<int:scheme_id>/archive", methods=["POST"])
@admin_required
def scheme_archive(scheme_id):
    scheme = Scheme.query.get_or_404(scheme_id)
    scheme.status = "ARCHIVED"
    db.session.commit()
    flash(f"Scheme '{scheme.code}' archived.", "info")
    return redirect(url_for("admin.schemes_list"))


@admin_bp.route("/schemes/<int:scheme_id>/delete", methods=["POST"])
@admin_required
def scheme_delete(scheme_id):
    scheme = Scheme.query.get_or_404(scheme_id)
    code = scheme.code
    db.session.delete(scheme)
    db.session.commit()
    flash(f"Scheme '{code}' permanently deleted.", "success")
    return redirect(url_for("admin.schemes_list"))


# ------------------------------------------------------------------
# Translations Management (EN / TE / HI)
# ------------------------------------------------------------------
@admin_bp.route("/schemes/<int:scheme_id>/translations", methods=["GET", "POST"])
@admin_required
def scheme_translations(scheme_id):
    scheme = Scheme.query.get_or_404(scheme_id)
    if request.method == "POST":
        lang_code = request.form.get("language_code")
        if lang_code in ("en", "te", "hi"):
            tr = scheme.translations.filter_by(language_code=lang_code).first()
            if not tr:
                tr = SchemeTranslation(scheme_id=scheme.id, language_code=lang_code)
                db.session.add(tr)
            tr.name = (request.form.get("name") or "").strip()
            tr.short_description = (request.form.get("short_description") or "").strip()
            tr.description = (request.form.get("description") or "").strip()
            tr.benefits = (request.form.get("benefits") or "").strip()
            tr.eligibility_summary = (request.form.get("eligibility_summary") or "").strip()
            tr.application_process = (request.form.get("application_process") or "").strip()
            db.session.commit()
            flash(f"Saved '{lang_code.upper()}' translation for {scheme.code}.", "success")
        return redirect(url_for("admin.scheme_translations", scheme_id=scheme.id))

    translations = {t.language_code: t for t in scheme.translations.all()}
    return render_template(
        "admin/scheme_translations.html",
        scheme=scheme,
        translations=translations,
    )


# ------------------------------------------------------------------
# Eligibility Rule Groups & Rules Management
# ------------------------------------------------------------------
@admin_bp.route("/schemes/<int:scheme_id>/rules", methods=["GET"])
@admin_required
def scheme_rules(scheme_id):
    scheme = Scheme.query.get_or_404(scheme_id)
    return render_template(
        "admin/scheme_rules.html",
        scheme=scheme,
        rule_fields=RULE_FIELDS,
        rule_operators=RULE_OPERATORS,
    )


@admin_bp.route("/schemes/<int:scheme_id>/rules/groups/add", methods=["POST"])
@admin_required
def rule_group_add(scheme_id):
    scheme = Scheme.query.get_or_404(scheme_id)
    group = EligibilityRuleGroup(
        scheme_id=scheme.id,
        group_name=(request.form.get("group_name") or "New Rule Group").strip(),
        logic_operator=request.form.get("logic_operator", "AND"),
        is_mandatory=bool(request.form.get("is_mandatory")),
        is_exception=bool(request.form.get("is_exception")),
        description_en=(request.form.get("description_en") or "").strip() or None,
        description_te=(request.form.get("description_te") or "").strip() or None,
        description_hi=(request.form.get("description_hi") or "").strip() or None,
        display_order=len(scheme.rule_groups),
    )
    db.session.add(group)
    db.session.commit()
    flash("Rule group added.", "success")
    return redirect(url_for("admin.scheme_rules", scheme_id=scheme.id))


@admin_bp.route("/rules/groups/<int:group_id>/delete", methods=["POST"])
@admin_required
def rule_group_delete(group_id):
    group = EligibilityRuleGroup.query.get_or_404(group_id)
    scheme_id = group.scheme_id
    db.session.delete(group)
    db.session.commit()
    flash("Rule group deleted.", "info")
    return redirect(url_for("admin.scheme_rules", scheme_id=scheme_id))


@admin_bp.route("/rules/groups/<int:group_id>/rules/add", methods=["POST"])
@admin_required
def rule_add(group_id):
    group = EligibilityRuleGroup.query.get_or_404(group_id)
    rule = EligibilityRule(
        group_id=group.id,
        field_name=request.form.get("field_name", "age"),
        operator=request.form.get("operator", "EQ"),
        expected_value=(request.form.get("expected_value") or "").strip(),
        is_mandatory=bool(request.form.get("is_mandatory")),
        weight=int(request.form.get("weight") or 10),
        is_sensitive=bool(request.form.get("is_sensitive")),
        explanation_en=(request.form.get("explanation_en") or "").strip() or None,
        explanation_te=(request.form.get("explanation_te") or "").strip() or None,
        explanation_hi=(request.form.get("explanation_hi") or "").strip() or None,
        missing_prompt_en=(request.form.get("missing_prompt_en") or "").strip() or None,
    )
    db.session.add(rule)
    db.session.commit()
    flash("Eligibility rule added.", "success")
    return redirect(url_for("admin.scheme_rules", scheme_id=group.scheme_id))


@admin_bp.route("/rules/<int:rule_id>/delete", methods=["POST"])
@admin_required
def rule_delete(rule_id):
    rule = EligibilityRule.query.get_or_404(rule_id)
    scheme_id = rule.group.scheme_id
    db.session.delete(rule)
    db.session.commit()
    flash("Rule deleted.", "info")
    return redirect(url_for("admin.scheme_rules", scheme_id=scheme_id))


# ------------------------------------------------------------------
# Required Documents Management
# ------------------------------------------------------------------
@admin_bp.route("/schemes/<int:scheme_id>/documents", methods=["GET", "POST"])
@admin_required
def scheme_documents(scheme_id):
    scheme = Scheme.query.get_or_404(scheme_id)
    if request.method == "POST":
        doc = SchemeDocument(
            scheme_id=scheme.id,
            doc_code=(request.form.get("doc_code") or "DOC").strip().upper(),
            name_en=(request.form.get("name_en") or "").strip(),
            name_te=(request.form.get("name_te") or "").strip() or None,
            name_hi=(request.form.get("name_hi") or "").strip() or None,
            description_en=(request.form.get("description_en") or "").strip() or None,
            is_required=bool(request.form.get("is_required")),
            display_order=len(scheme.documents),
        )
        db.session.add(doc)
        db.session.commit()
        flash("Document requirement added.", "success")
        return redirect(url_for("admin.scheme_documents", scheme_id=scheme.id))

    return render_template("admin/scheme_documents.html", scheme=scheme)


@admin_bp.route("/documents/<int:doc_id>/delete", methods=["POST"])
@admin_required
def document_delete(doc_id):
    doc = SchemeDocument.query.get_or_404(doc_id)
    scheme_id = doc.scheme_id
    db.session.delete(doc)
    db.session.commit()
    flash("Document requirement removed.", "info")
    return redirect(url_for("admin.scheme_documents", scheme_id=scheme_id))


# ------------------------------------------------------------------
# Categories, Users & Contact Messages
# ------------------------------------------------------------------
@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():
    if request.method == "POST":
        slug = (request.form.get("slug") or "").strip().lower().replace(" ", "-")
        name_en = (request.form.get("name_en") or "").strip()
        if not slug or not name_en:
            flash("Slug and English name are required.", "danger")
        elif Category.query.filter_by(slug=slug).first():
            flash("Category slug already exists.", "danger")
        else:
            cat = Category(
                slug=slug,
                name_en=name_en,
                name_te=(request.form.get("name_te") or name_en).strip(),
                name_hi=(request.form.get("name_hi") or name_en).strip(),
                description_en=(request.form.get("description_en") or "").strip() or None,
                icon=(request.form.get("icon") or "bi-grid").strip(),
                color_hex=(request.form.get("color_hex") or "#1d4ed8").strip(),
                display_order=Category.query.count() + 1,
            )
            db.session.add(cat)
            db.session.commit()
            flash("Category created.", "success")
        return redirect(url_for("admin.categories"))

    all_cats = Category.query.order_by(Category.display_order.asc()).all()
    return render_template("admin/categories.html", categories=all_cats)


@admin_bp.route("/categories/<int:cat_id>/delete", methods=["POST"])
@admin_required
def category_delete(cat_id):
    cat = Category.query.get_or_404(cat_id)
    if cat.schemes.count() > 0:
        flash("Cannot delete a category that has schemes assigned.", "danger")
    else:
        db.session.delete(cat)
        db.session.commit()
        flash("Category deleted.", "info")
    return redirect(url_for("admin.categories"))


@admin_bp.route("/users")
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users)


@admin_bp.route("/messages")
@admin_required
def messages():
    all_msgs = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template("admin/messages.html", messages=all_msgs)


@admin_bp.route("/messages/<int:msg_id>/resolve", methods=["POST"])
@admin_required
def message_resolve(msg_id):
    msg = ContactMessage.query.get_or_404(msg_id)
    msg.status = "RESOLVED"
    db.session.commit()
    flash("Message marked as resolved.", "success")
    return redirect(url_for("admin.messages"))
