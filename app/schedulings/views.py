from flask import request, redirect, url_for, abort, session, flash
from app import db
from app.models import Type

from datetime import datetime

def store_type():
    if session.get("user_type") != "admin":
        abort(403)

    try:
        time_str = request.form["time"] 
        time_obj = datetime.strptime(time_str, "%H:%M").time()

        new_type = Type(
            name=request.form["name"],
            value=float(request.form["value"]),
            time=time_obj
        )

        db.session.add(new_type)
        db.session.commit()

        flash("Tipo cadastrado com sucesso!", "success")

    except Exception as e:
        db.session.rollback()
        flash("Erro ao cadastrar o tipo.", "error")

    return redirect(url_for("users.admin_services"))

def delete_type(id):
    if session.get("user_type") != "admin":
        abort(403)

    try:
        type_ = Type.query.get_or_404(id)

        db.session.delete(type_)
        db.session.commit()

        flash("Tipo removido com sucesso!", "success")

    except Exception:
        db.session.rollback()
        flash("Erro ao remover o tipo.", "error")

    return redirect(url_for("users.admin_services"))
