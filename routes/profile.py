from datetime import date, datetime
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user
from extensions import db
from models import UserProfile
from routes import get_current_lang, user_required
from services.constants import (
    EDUCATION_LEVELS,
    GENDERS,
    INCOME_RANGES,
    INCOME_RANGE_MAP,
    INDIAN_STATES,
    OCCUPATIONS,
    RESIDENCE_TYPES,
    SOCIAL_CATEGORIES,
    TELANGANA_DISTRICTS,
)
from services.i18n import t

profile_bp = Blueprint("profile", __name__)


def _parse_tri_bool(value):
    """Parse select values ('yes' / 'no' / '') into True / False / None."""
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


@profile_bp.route("/profile", methods=["GET", "POST"])
@user_required
def edit_profile():
    lang = get_current_lang()
    user = current_user
    profile = user.profile
    if not profile:
        profile = UserProfile(user_id=user.id, full_name=user.full_name, state="Telangana")
        db.session.add(profile)
        db.session.commit()

    if request.method == "POST":
        full_name = (request.form.get("full_name") or user.full_name).strip()
        if full_name:
            profile.full_name = full_name[:120]
            user.full_name = full_name[:120]

        dob_raw = (request.form.get("date_of_birth") or "").strip()
        if dob_raw:
            try:
                dob = datetime.strptime(dob_raw, "%Y-%m-%d").date()
                profile.date_of_birth = dob
                today = date.today()
                profile.age = today.year - dob.year - (
                    (today.month, today.day) < (dob.month, dob.day)
                )
            except ValueError:
                flash("Invalid date of birth format.", "danger")
        else:
            profile.date_of_birth = None
            age_val = _parse_int(request.form.get("age"))
            if age_val is not None and 0 <= age_val <= 120:
                profile.age = age_val
            elif request.form.get("age", "").strip() == "":
                profile.age = None

        profile.gender = (request.form.get("gender") or "").strip() or None
        profile.state = (request.form.get("state") or "").strip() or None
        profile.district = (request.form.get("district") or "").strip() or None
        profile.residence_type = (request.form.get("residence_type") or "").strip() or None
        profile.occupation = (request.form.get("occupation") or "").strip() or None
        profile.education_level = (request.form.get("education_level") or "").strip() or None
        income_range = (request.form.get("income_range") or "").strip() or None
        profile.income_range = income_range

        exact_income = _parse_int(request.form.get("annual_income"))
        if exact_income is not None and exact_income >= 0:
            profile.annual_income = exact_income
        elif income_range in INCOME_RANGE_MAP:
            profile.annual_income = None  # derived dynamically during matching
        else:
            profile.annual_income = None

        # Optional sensitive fields
        profile.social_category = (request.form.get("social_category") or "").strip() or None
        profile.has_disability = _parse_tri_bool(request.form.get("has_disability"))
        dis_pct = _parse_int(request.form.get("disability_percentage"))
        profile.disability_percentage = (
            dis_pct if (dis_pct is not None and 0 <= dis_pct <= 100) else None
        )

        # Optional scheme-specific eligibility attributes
        profile.is_landowner = _parse_tri_bool(request.form.get("is_landowner"))
        profile.is_farmer_laborer = _parse_tri_bool(request.form.get("is_farmer_laborer"))
        profile.has_white_ration_card = _parse_tri_bool(request.form.get("has_white_ration_card"))
        profile.has_pucca_house = _parse_tri_bool(request.form.get("has_pucca_house"))
        profile.has_lpg_connection = _parse_tri_bool(request.form.get("has_lpg_connection"))
        profile.is_street_vendor = _parse_tri_bool(request.form.get("is_street_vendor"))
        profile.is_artisan = _parse_tri_bool(request.form.get("is_artisan"))
        profile.is_income_tax_payer = _parse_tri_bool(request.form.get("is_income_tax_payer"))
        profile.has_girl_child_under_10 = _parse_tri_bool(request.form.get("has_girl_child_under_10"))
        profile.is_unmarried = _parse_tri_bool(request.form.get("is_unmarried"))
        profile.is_widow = _parse_tri_bool(request.form.get("is_widow"))
        profile.is_government_employee = _parse_tri_bool(request.form.get("is_government_employee"))
        profile.has_mgnregs_card = _parse_tri_bool(request.form.get("has_mgnregs_card"))

        pref_lang = request.form.get("preferred_language", lang)
        if pref_lang in ("en", "te", "hi"):
            profile.preferred_language = pref_lang
            session["lang"] = pref_lang

        db.session.commit()
        flash(t("msg_profile_updated", profile.preferred_language), "success")

        if request.form.get("action") == "save_and_match":
            return redirect(url_for("recommendations.find_from_profile"))
        return redirect(url_for("profile.edit_profile"))

    return render_template(
        "profile.html",
        profile=profile,
        states=INDIAN_STATES,
        districts=TELANGANA_DISTRICTS,
        occupations=OCCUPATIONS,
        education_levels=EDUCATION_LEVELS,
        income_ranges=INCOME_RANGES,
        social_categories=SOCIAL_CATEGORIES,
        genders=GENDERS,
        residence_types=RESIDENCE_TYPES,
    )
