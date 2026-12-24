from functools import wraps
from flask import flash, redirect, request, session, url_for
from flask_login import current_user
from models import AdminUser, User
from services.i18n import t


def get_current_lang() -> str:
    lang = session.get("lang", "en")
    return lang if lang in ("en", "te", "hi") else "en"


def is_admin_logged_in() -> bool:
    return current_user.is_authenticated and isinstance(
        current_user._get_current_object(), AdminUser
    )


def is_citizen_logged_in() -> bool:
    return current_user.is_authenticated and isinstance(
        current_user._get_current_object(), User
    )


def user_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_citizen_logged_in():
            flash(t("err_login_required", get_current_lang()), "warning")
            return redirect(url_for("auth.login", next=request.full_path))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_admin_logged_in():
            flash("Please sign in with administrator credentials.", "warning")
            return redirect(url_for("admin.login", next=request.full_path))
        return view(*args, **kwargs)

    return wrapped
