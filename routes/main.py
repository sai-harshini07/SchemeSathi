from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import current_user
from extensions import db
from models import (
    Application,
    Category,
    ContactMessage,
    Recommendation,
    SavedScheme,
    Scheme,
    User,
)
from routes import get_current_lang, is_citizen_logged_in, user_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    lang = get_current_lang()
    categories = (
        Category.query.filter_by(is_active=True)
        .order_by(Category.display_order.asc())
        .all()
    )
    featured_schemes = (
        Scheme.query.filter_by(status="ACTIVE", is_featured=True)
        .order_by(Scheme.id.asc())
        .limit(6)
        .all()
    )
    stats = {
        "total_schemes": Scheme.query.filter(Scheme.status != "ARCHIVED").count(),
        "active_schemes": Scheme.query.filter_by(status="ACTIVE").count(),
        "total_categories": Category.query.filter_by(is_active=True).count(),
        "total_users": User.query.count(),
    }
    return render_template(
        "index.html",
        categories=categories,
        featured_schemes=featured_schemes,
        stats=stats,
        lang=lang,
    )


@main_bp.route("/set-language/<lang_code>")
def set_language(lang_code):
    if lang_code in ("en", "te", "hi"):
        session["lang"] = lang_code
        if is_citizen_logged_in() and current_user.profile:
            current_user.profile.preferred_language = lang_code
            db.session.commit()
    next_url = request.referrer or url_for("main.index")
    # Basic open-redirect guard
    if not next_url.startswith("/") and not next_url.startswith(request.host_url):
        next_url = url_for("main.index")
    return redirect(next_url)


@main_bp.route("/about")
def about():
    stats = {
        "total_schemes": Scheme.query.filter_by(status="ACTIVE").count(),
        "telangana_schemes": Scheme.query.filter_by(
            status="ACTIVE", scheme_type="STATE", state="Telangana"
        ).count(),
        "central_schemes": Scheme.query.filter_by(
            status="ACTIVE", scheme_type="CENTRAL"
        ).count(),
        "categories": Category.query.filter_by(is_active=True).count(),
    }
    return render_template("about.html", stats=stats)


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        subject = (request.form.get("subject") or "").strip()
        message = (request.form.get("message") or "").strip()

        if not all([name, email, subject, message]):
            flash("Please fill in all fields before submitting.", "danger")
            return render_template("contact.html", form_data=request.form)
        if "@" not in email or "." not in email:
            flash("Please enter a valid email address.", "danger")
            return render_template("contact.html", form_data=request.form)

        msg = ContactMessage(
            name=name[:120],
            email=email[:180],
            subject=subject[:180],
            message=message[:3000],
        )
        db.session.add(msg)
        db.session.commit()
        flash("Thank you! Your message has been recorded for our team.", "success")
        return redirect(url_for("main.contact"))

    return render_template("contact.html", form_data={})


@main_bp.route("/dashboard")
@user_required
def dashboard():
    lang = get_current_lang()
    user = current_user
    profile = user.profile

    saved_count = SavedScheme.query.filter_by(user_id=user.id).count()
    app_count = Application.query.filter_by(user_id=user.id).count()
    strong_matches = Recommendation.query.filter_by(
        user_id=user.id, match_status="STRONG_MATCH"
    ).count()
    recent_recs = (
        Recommendation.query.filter_by(user_id=user.id)
        .filter(Recommendation.match_status.in_(["STRONG_MATCH", "PARTIAL_MATCH"]))
        .order_by(Recommendation.match_score.desc())
        .limit(4)
        .all()
    )
    recent_apps = (
        Application.query.filter_by(user_id=user.id)
        .order_by(Application.updated_at.desc())
        .limit(5)
        .all()
    )

    # Calculate simple profile completeness percentage
    fields = [
        profile.state if profile else None,
        profile.district if profile else None,
        profile.computed_age() if profile else None,
        profile.occupation if profile else None,
        profile.education_level if profile else None,
        profile.income_range if profile else None,
        profile.residence_type if profile else None,
        profile.gender if profile else None,
    ]
    completeness = int((sum(1 for f in fields if f not in (None, "")) / len(fields)) * 100)

    return render_template(
        "dashboard.html",
        profile=profile,
        saved_count=saved_count,
        app_count=app_count,
        strong_matches=strong_matches,
        recent_recs=recent_recs,
        recent_apps=recent_apps,
        completeness=completeness,
        lang=lang,
    )
