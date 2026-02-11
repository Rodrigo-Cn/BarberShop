from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Faça login para acessar essa página", "warning")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)

    return wrapper

def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                flash("Faça login primeiro", "warning")
                return redirect(url_for("auth.login"))

            if session.get("user_type") not in roles:
                flash("Você não tem permissão", "error")
                return redirect(url_for("auth.login"))

            return view_func(*args, **kwargs)

        return wrapper
    return decorator
