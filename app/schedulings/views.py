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

        flash("Serviço cadastrado com sucesso!", "success")

    except Exception:
        db.session.rollback()
        flash("Erro ao cadastrar o serviço.", "error")

    return redirect(url_for("users.admin_services"))

def delete_type(id):
    if session.get("user_type") != "admin":
        abort(403)

    try:
        type_ = Type.query.get_or_404(id)

        db.session.delete(type_)
        db.session.commit()

        flash("Serviço removido com sucesso!", "success")

    except Exception:
        db.session.rollback()
        flash("Erro ao remover o serviço.", "error")

    return redirect(url_for("users.admin_services"))

def edit_type(id):
    if session.get("user_type") != "admin":
        abort(403)

    service_type = Type.query.get_or_404(id)

    try:
        name = request.form.get("name", "").strip()
        value = request.form.get("value", "").strip()
        time_str = request.form.get("time", "").strip()

        if not name or not value or not time_str:
            flash("Preencha todos os campos.", "error")
            return redirect(url_for("users.admin_services"))

        try:
            value = float(value)
        except ValueError:
            flash("Valor inválido.", "error")
            return redirect(url_for("users.admin_services"))

        try:
            time_obj = datetime.strptime(time_str, "%H:%M").time()
        except ValueError:
            flash("Formato de tempo inválido. Use HH:MM.", "error")
            return redirect(url_for("users.admin_services"))

        service_type.name = name
        service_type.value = value
        service_type.time = time_obj

        db.session.commit()
        flash("Serviço atualizado com sucesso!", "success")

    except Exception:
        db.session.rollback()
        flash("Erro ao atualizar o serviço.", "error")

    return redirect(url_for("users.admin_services"))
