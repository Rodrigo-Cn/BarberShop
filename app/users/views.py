from flask import render_template, session, redirect, url_for, abort
from app.users.models import User
from app.schedulings.models import Type

def admin_dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "admin":
        abort(403)

    barbers = User.query.filter_by(type="barber").all()
    return render_template("administrators/barbers.html", barbers=barbers)


def admin_barbers():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "admin":
        abort(403)

    barbers = User.query.filter_by(type="barber").all()
    return render_template("administrators/barbers.html", barbers=barbers)


def admin_services():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "admin":
        abort(403)

    services = Type.query.all()
    return render_template("administrators/types.html", services=services)
