import re
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import login_user, logout_user
from extensions import db
from models import User, UserProfile
from routes import get_current_lang, is_citizen_logged_in
from services.i18n import t

auth_bp = Blueprint("auth", __name__)

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if is_citizen_logged_in():
        return redirect(url_for("main.dashboard"))

    lang = get_current_lang()
    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        confirm_password = request.form.get("confirm_password") or ""

        errors = []
        if len(full_name) < 2:
            errors.append("Full name must be at least 2 characters.")
        if not EMAIL_REGEX.match(email):
            errors.append("Please enter a valid email address.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        if password != confirm_password:
            errors.append(t("err_password_mismatch", lang))
        if email and User.query.filter_by(email=email).first():
            errors.append(t("err_email_exists", lang))

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("register.html", form_data={"full_name": full_name, "email": email})

        user = User(full_name=full_name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        profile = UserProfile(
            user_id=user.id,
            full_name=full_name,
            state="Telangana",
            preferred_language=lang,
        )
        db.session.add(profile)
        db.session.commit()

        login_user(user)
        flash("Account created successfully! Complete your profile to get personalized scheme matches.", "success")
        return redirect(url_for("profile.edit_profile"))

    return render_template("register.html", form_data={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if is_citizen_logged_in():
        return redirect(url_for("main.dashboard"))

    lang = get_current_lang()
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        remember = bool(request.form.get("remember"))

        user = User.query.filter_by(email=email).first()
        if not user or not user.is_active or not user.check_password(password):
            flash(t("err_invalid_credentials", lang), "danger")
            return render_template("login.html", email=email)

        login_user(user, remember=remember)
        if user.profile and user.profile.preferred_language in ("en", "te", "hi"):
            session["lang"] = user.profile.preferred_language

        flash(f"Welcome back, {user.full_name}!", "success")
        next_url = request.args.get("next") or request.form.get("next")
        if next_url and next_url.startswith("/") and not next_url.startswith("//"):
            return redirect(next_url)
        return redirect(url_for("main.dashboard"))

    return render_template("login.html", email="")


@auth_bp.route("/logout", methods=["POST", "GET"])
def logout():
    logout_user()
    flash("You have been logged out securely.", "info")
    return redirect(url_for("main.index"))
