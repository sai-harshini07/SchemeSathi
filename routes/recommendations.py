from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user
from models import SavedScheme
from routes import get_current_lang, is_citizen_logged_in
from services.constants import (
    EDUCATION_LEVELS,
    GENDERS,
    INCOME_RANGES,
    INDIAN_STATES,
    OCCUPATIONS,
    RESIDENCE_TYPES,
    SOCIAL_CATEGORIES,
    TELANGANA_DISTRICTS,
)
from services.recommendation_engine import (
    generate_recommendations,
    summarize_recommendations,
)

recommendations_bp = Blueprint("recommendations", __name__)


def _parse_tri_bool(value):
    if value is None:
        return None
    v = str(value).strip().lower()
    if v in ("yes", "true", "1", "on"):
        return True
    if v in ("no", "false", "0"):
        return False
    return None


def _parse_int(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        return int(float(str(value).strip()))
    except ValueError:
        return None


@recommendations_bp.route("/find-schemes", methods=["GET", "POST"])
def find_schemes():
    lang = get_current_lang()

    # Pre-fill from logged-in user's profile or previous guest search
    prefill = {}
    if is_citizen_logged_in() and current_user.profile:
        prefill = current_user.profile.to_matching_dict()
    elif session.get("last_match_profile"):
        prefill = session.get("last_match_profile", {})

    if request.method == "POST":
        profile = {
            "state": (request.form.get("state") or "").strip() or None,
            "district": (request.form.get("district") or "").strip() or None,
            "age": _parse_int(request.form.get("age")),
            "gender": (request.form.get("gender") or "").strip() or None,
            "residence_type": (request.form.get("residence_type") or "").strip() or None,
            "occupation": (request.form.get("occupation") or "").strip() or None,
            "education_level": (request.form.get("education_level") or "").strip() or None,
            "income_range": (request.form.get("income_range") or "").strip() or None,
            "annual_income": _parse_int(request.form.get("annual_income")),
            "social_category": (request.form.get("social_category") or "").strip() or None,
            "has_disability": _parse_tri_bool(request.form.get("has_disability")),
            "is_landowner": _parse_tri_bool(request.form.get("is_landowner")),
            "is_farmer_laborer": _parse_tri_bool(request.form.get("is_farmer_laborer")),
            "has_white_ration_card": _parse_tri_bool(request.form.get("has_white_ration_card")),
            "has_pucca_house": _parse_tri_bool(request.form.get("has_pucca_house")),
            "has_lpg_connection": _parse_tri_bool(request.form.get("has_lpg_connection")),
            "is_street_vendor": _parse_tri_bool(request.form.get("is_street_vendor")),
            "is_artisan": _parse_tri_bool(request.form.get("is_artisan")),
            "is_income_tax_payer": _parse_tri_bool(request.form.get("is_income_tax_payer")),
            "has_girl_child_under_10": _parse_tri_bool(request.form.get("has_girl_child_under_10")),
            "is_unmarried": _parse_tri_bool(request.form.get("is_unmarried")),
            "is_widow": _parse_tri_bool(request.form.get("is_widow")),
            "is_government_employee": _parse_tri_bool(request.form.get("is_government_employee")),
            "has_mgnregs_card": _parse_tri_bool(request.form.get("has_mgnregs_card")),
        }

        if not profile["state"] and not profile["age"] and not profile["occupation"]:
            flash("Please provide at least your state, age, or occupation to find schemes.", "warning")
            return render_template(
                "find_schemes.html",
                prefill=profile,
                states=INDIAN_STATES,
                districts=TELANGANA_DISTRICTS,
                occupations=OCCUPATIONS,
                education_levels=EDUCATION_LEVELS,
                income_ranges=INCOME_RANGES,
                social_categories=SOCIAL_CATEGORIES,
                genders=GENDERS,
                residence_types=RESIDENCE_TYPES,
            )

        session["last_match_profile"] = profile
        user_id = current_user.id if is_citizen_logged_in() else None
        show_all = request.form.get("show_not_eligible") == "1"

        results, token = generate_recommendations(
            profile=profile,
            lang=lang,
            user_id=user_id,
            session_token=session.get("rec_token"),
            persist=True,
            include_not_eligible=show_all,
        )
        session["rec_token"] = token

        # Compute summary across ALL evaluated schemes
        full_results, _ = generate_recommendations(
            profile=profile,
            lang=lang,
            user_id=user_id,
            session_token=token,
            persist=False,
            include_not_eligible=True,
        )
        summary = summarize_recommendations(full_results)

        saved_ids = set()
        if is_citizen_logged_in():
            saved_ids = {
                s.scheme_id
                for s in SavedScheme.query.filter_by(user_id=current_user.id).all()
            }

        return render_template(
            "recommendations.html",
            results=results,
            not_eligible_results=[
                r for r in full_results if r["match_status"] == "NOT_ELIGIBLE"
            ],
            summary=summary,
            profile=profile,
            saved_ids=saved_ids,
            lang=lang,
        )

    return render_template(
        "find_schemes.html",
        prefill=prefill,
        states=INDIAN_STATES,
        districts=TELANGANA_DISTRICTS,
        occupations=OCCUPATIONS,
        education_levels=EDUCATION_LEVELS,
        income_ranges=INCOME_RANGES,
        social_categories=SOCIAL_CATEGORIES,
        genders=GENDERS,
        residence_types=RESIDENCE_TYPES,
    )


@recommendations_bp.route("/recommendations")
def find_from_profile():
    """Generate recommendations directly from logged-in profile or last guest input."""
    lang = get_current_lang()
    profile = None
    user_id = None

    if is_citizen_logged_in() and current_user.profile:
        profile = current_user.profile.to_matching_dict()
        user_id = current_user.id
    elif session.get("last_match_profile"):
        profile = session.get("last_match_profile")

    if not profile or not any(v not in (None, "") for v in profile.values()):
        flash("Please enter your basic details to generate personalized recommendations.", "info")
        return redirect(url_for("recommendations.find_schemes"))

    full_results, token = generate_recommendations(
        profile=profile,
        lang=lang,
        user_id=user_id,
        session_token=session.get("rec_token"),
        persist=True,
        include_not_eligible=True,
    )
    session["rec_token"] = token
    summary = summarize_recommendations(full_results)

    saved_ids = set()
    if is_citizen_logged_in():
        saved_ids = {
            s.scheme_id
            for s in SavedScheme.query.filter_by(user_id=current_user.id).all()
        }

    return render_template(
        "recommendations.html",
        results=[r for r in full_results if r["match_status"] != "NOT_ELIGIBLE"],
        not_eligible_results=[r for r in full_results if r["match_status"] == "NOT_ELIGIBLE"],
        summary=summary,
        profile=profile,
        saved_ids=saved_ids,
        lang=lang,
    )
