from datetime import datetime
from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user
from extensions import db
from models import (
    Application,
    Category,
    SavedScheme,
    Scheme,
    SchemeDocument,
    SchemeTranslation,
    UserDocumentChecklist,
)
from models.application import APPLICATION_STATUSES
from routes import get_current_lang, is_citizen_logged_in, user_required
from services.constants import INDIAN_STATES
from services.eligibility_checker import check_scheme_eligibility
from services.i18n import t

schemes_bp = Blueprint("schemes", __name__)


@schemes_bp.route("/schemes")
def explore():
    lang = get_current_lang()
    search_q = (request.args.get("q") or "").strip()
    cat_slug = (request.args.get("category") or "").strip()
    state_filter = (request.args.get("state") or "").strip()
    type_filter = (request.args.get("type") or "").strip().upper()
    status_filter = (request.args.get("status") or "ACTIVE").strip().upper()
    page = max(1, request.args.get("page", 1, type=int))

    query = Scheme.query.filter(Scheme.status != "ARCHIVED")

    if status_filter in ("ACTIVE", "EXPIRED"):
        query = query.filter(Scheme.status == status_filter)
    elif status_filter == "ALL":
        pass
    else:
        status_filter = "ACTIVE"
        query = query.filter(Scheme.status == "ACTIVE")

    if cat_slug:
        cat = Category.query.filter_by(slug=cat_slug).first()
        if cat:
            query = query.filter(Scheme.category_id == cat.id)

    if type_filter in ("CENTRAL", "STATE"):
        query = query.filter(Scheme.scheme_type == type_filter)

    if state_filter:
        if state_filter == "ALL_CENTRAL":
            query = query.filter(Scheme.state == "ALL")
        else:
            query = query.filter(
                db.or_(Scheme.state == state_filter, Scheme.state == "ALL")
            )

    if search_q:
        like_term = f"%{search_q}%"
        matching_ids = (
            db.session.query(SchemeTranslation.scheme_id)
            .filter(
                db.or_(
                    SchemeTranslation.name.ilike(like_term),
                    SchemeTranslation.short_description.ilike(like_term),
                    SchemeTranslation.description.ilike(like_term),
                    SchemeTranslation.benefits.ilike(like_term),
                )
            )
            .distinct()
        )
        query = query.filter(
            db.or_(
                Scheme.id.in_(matching_ids),
                Scheme.code.ilike(like_term),
                Scheme.department.ilike(like_term),
            )
        )

    pagination = query.order_by(
        Scheme.status.asc(), Scheme.is_featured.desc(), Scheme.id.asc()
    ).paginate(page=page, per_page=9, error_out=False)

    saved_ids = set()
    if is_citizen_logged_in():
        saved_ids = {
            s.scheme_id
            for s in SavedScheme.query.filter_by(user_id=current_user.id).all()
        }

    categories = (
        Category.query.filter_by(is_active=True)
        .order_by(Category.display_order.asc())
        .all()
    )

    return render_template(
        "explore_schemes.html",
        schemes=pagination.items,
        pagination=pagination,
        categories=categories,
        states=INDIAN_STATES,
        saved_ids=saved_ids,
        filters={
            "q": search_q,
            "category": cat_slug,
            "state": state_filter,
            "type": type_filter,
            "status": status_filter,
        },
        lang=lang,
    )


@schemes_bp.route("/schemes/<string:code>")
def scheme_details(code):
    lang = get_current_lang()
    scheme = Scheme.query.filter_by(code=code).first_or_404()
    translation = scheme.get_translation(lang)

    is_saved = False
    existing_app = None
    prepared_doc_ids = set()
    eligibility_check = None

    if is_citizen_logged_in():
        uid = current_user.id
        is_saved = (
            SavedScheme.query.filter_by(user_id=uid, scheme_id=scheme.id).first()
            is not None
        )
        existing_app = Application.query.filter_by(
            user_id=uid, scheme_id=scheme.id
        ).first()
        prepared_doc_ids = {
            c.document_id
            for c in UserDocumentChecklist.query.filter_by(
                user_id=uid, scheme_id=scheme.id, is_prepared=True
            ).all()
        }
        if current_user.profile and scheme.status == "ACTIVE":
            eligibility_check = check_scheme_eligibility(
                scheme, current_user.profile.to_matching_dict(), lang=lang
            )

    return render_template(
        "scheme_details.html",
        scheme=scheme,
        translation=translation,
        documents=scheme.documents,
        is_saved=is_saved,
        existing_app=existing_app,
        prepared_doc_ids=prepared_doc_ids,
        eligibility_check=eligibility_check,
        application_statuses=APPLICATION_STATUSES,
        lang=lang,
    )


@schemes_bp.route("/schemes/<int:scheme_id>/save", methods=["POST"])
@user_required
def toggle_save(scheme_id):
    lang = get_current_lang()
    scheme = Scheme.query.get_or_404(scheme_id)
    existing = SavedScheme.query.filter_by(
        user_id=current_user.id, scheme_id=scheme.id
    ).first()

    if existing:
        db.session.delete(existing)
        db.session.commit()
        flash(t("msg_removed", lang), "info")
    else:
        db.session.add(SavedScheme(user_id=current_user.id, scheme_id=scheme.id))
        db.session.commit()
        flash(t("msg_saved", lang), "success")

    next_url = request.referrer or url_for("schemes.scheme_details", code=scheme.code)
    if not next_url.startswith("/") and not next_url.startswith(request.host_url):
        next_url = url_for("schemes.scheme_details", code=scheme.code)
    return redirect(next_url)


@schemes_bp.route("/schemes/<int:scheme_id>/documents/<int:doc_id>/toggle", methods=["POST"])
@user_required
def toggle_document(scheme_id, doc_id):
    Scheme.query.get_or_404(scheme_id)
    doc = SchemeDocument.query.filter_by(id=doc_id, scheme_id=scheme_id).first_or_404()

    entry = UserDocumentChecklist.query.filter_by(
        user_id=current_user.id, document_id=doc.id
    ).first()
    if entry:
        entry.is_prepared = not entry.is_prepared
    else:
        entry = UserDocumentChecklist(
            user_id=current_user.id,
            scheme_id=scheme_id,
            document_id=doc.id,
            is_prepared=True,
        )
        db.session.add(entry)
    db.session.commit()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:
        return jsonify({"ok": True, "document_id": doc.id, "is_prepared": entry.is_prepared})
    return redirect(request.referrer or url_for("schemes.explore"))


@schemes_bp.route("/saved-schemes")
@user_required
def saved_schemes():
    lang = get_current_lang()
    items = (
        SavedScheme.query.filter_by(user_id=current_user.id)
        .order_by(SavedScheme.created_at.desc())
        .all()
    )
    return render_template("saved_schemes.html", items=items, lang=lang)


@schemes_bp.route("/applications", methods=["GET"])
@user_required
def applications():
    lang = get_current_lang()
    apps = (
        Application.query.filter_by(user_id=current_user.id)
        .order_by(Application.updated_at.desc())
        .all()
    )
    return render_template(
        "applications.html",
        applications=apps,
        statuses=APPLICATION_STATUSES,
        lang=lang,
    )


@schemes_bp.route("/applications/add/<int:scheme_id>", methods=["POST"])
@user_required
def add_application(scheme_id):
    lang = get_current_lang()
    scheme = Scheme.query.get_or_404(scheme_id)
    app_rec = Application.query.filter_by(
        user_id=current_user.id, scheme_id=scheme.id
    ).first()

    if not app_rec:
        app_rec = Application(
            user_id=current_user.id,
            scheme_id=scheme.id,
            status="Planning to Apply",
        )
        db.session.add(app_rec)
        db.session.commit()
        flash("Scheme added to your application tracker.", "success")
    else:
        flash("This scheme is already in your application tracker.", "info")

    return redirect(url_for("schemes.applications"))


@schemes_bp.route("/applications/<int:app_id>/update", methods=["POST"])
@user_required
def update_application(app_id):
    lang = get_current_lang()
    app_rec = Application.query.filter_by(
        id=app_id, user_id=current_user.id
    ).first_or_404()

    status = request.form.get("status", app_rec.status)
    if status in APPLICATION_STATUSES:
        app_rec.status = status

    app_rec.reference_number = (request.form.get("reference_number") or "").strip() or None
    app_rec.notes = (request.form.get("notes") or "").strip() or None

    sub_date_raw = (request.form.get("submission_date") or "").strip()
    if sub_date_raw:
        try:
            app_rec.submission_date = datetime.strptime(sub_date_raw, "%Y-%m-%d").date()
        except ValueError:
            flash("Invalid submission date format.", "warning")
    else:
        app_rec.submission_date = None

    db.session.commit()
    flash(t("msg_app_updated", lang), "success")
    return redirect(url_for("schemes.applications"))


@schemes_bp.route("/applications/<int:app_id>/delete", methods=["POST"])
@user_required
def delete_application(app_id):
    app_rec = Application.query.filter_by(
        id=app_id, user_id=current_user.id
    ).first_or_404()
    db.session.delete(app_rec)
    db.session.commit()
    flash("Application tracking entry removed.", "info")
    return redirect(url_for("schemes.applications"))
