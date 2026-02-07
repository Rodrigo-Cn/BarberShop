from flask import request, render_template, redirect, url_for, session, abort
from app.users.models import User
from app.schedulings.models import Type
from sqlalchemy import or_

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

def admin_clients():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "admin":
        abort(403)

    page = request.args.get("page", 1, type=int)
    per_page = 10
    search = request.args.get("q", "", type=str)

    query = User.query.filter_by(type="client")

    if search:
        query = query.filter(
            or_(
                User.name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%"),
                User.phone.ilike(f"%{search}%")
            )
        )

    pagination_obj = query.order_by(User.name.asc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    clients = pagination_obj.items

    pagination = {
        "prev": url_for("users.admin_clients", page=page - 1, q=search)
        if pagination_obj.has_prev else None,

        "next": url_for("users.admin_clients", page=page + 1, q=search)
        if pagination_obj.has_next else None,

        "pages": []
    }

    for p in pagination_obj.iter_pages(left_edge=1, right_edge=1, left_current=2, right_current=2):
        if p:
            pagination["pages"].append({
                "number": p,
                "url": url_for("users.admin_clients", page=p, q=search),
                "active": p == page
            })

    return render_template(
        "administrators/clients.html",
        clients=clients,
        pagination=pagination
    )