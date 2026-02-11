from flask import request, redirect, url_for, abort, session, flash, render_template
from app.utils.decorators import login_required, role_required
from app.models import Type, Scheduling, User, Status
from datetime import datetime, date, time
from sqlalchemy import func
from app import db

@login_required
@role_required('admin')
def store_type():
    if session.get("user_type") != "admin":
        abort(403)

    try:
        time_str = request.form["time"]
        time_obj = datetime.strptime(time_str, "%H:%M").time()

        if time_obj > time(4, 0):
            flash("O tempo máximo do serviço é 4 horas.", "error")
            return redirect(url_for("users.admin_services"))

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

@login_required
@role_required('admin')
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

@login_required
@role_required('admin')
def edit_type(id):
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

            if time_obj.hour > 4 or (time_obj.hour == 4 and time_obj.minute > 0):
                flash("O tempo máximo permitido é 4 horas.", "error")
                return redirect(url_for("users.admin_services"))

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

@login_required
@role_required('client')
def client_calendar():
    user = User.query.get(session["user_id"])

    selected_barber = request.args.get("barber", type=int)
    selected_date = request.args.get("date")

    if selected_date:
        selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
    else:
        selected_date = date.today()

    barbers = User.query.filter_by(type="barber").all()

    horas = [
        time(8, 0), time(9, 0), time(10, 0), time(11, 0),
        time(13, 0), time(14, 0), time(15, 0),
        time(16, 0), time(17, 0)
    ]

    agenda = {h.strftime("%H:%M"): None for h in horas}

    if selected_barber:
        schedulings = (
            Scheduling.query
            .filter_by(barber_id=selected_barber, date=selected_date)
            .order_by(Scheduling.hour)
            .all()
        )

        for s in schedulings:
            inicio_min = s.hour.hour * 60 + s.hour.minute
            duracao_min = s.type.time.hour * 60 + s.type.time.minute
            fim_min = inicio_min + duracao_min

            fim_hora = fim_min // 60
            fim_minuto = fim_min % 60
            s.end_time_str = f"{fim_hora:02d}:{fim_minuto:02d}"

            for h in horas:
                slot_min = h.hour * 60 + h.minute
                if inicio_min <= slot_min < fim_min:
                    agenda[h.strftime("%H:%M")] = s

    return render_template(
        "clients/schedulings.html",
        barbers=barbers,
        horas=horas,
        agenda=agenda,
        selected_barber=selected_barber,
        selected_date=selected_date,
        user=user,
        types=Type.query.all(),
        today=date.today()
    )

@login_required
@role_required('client')
def create_client_scheduling():
    user = User.query.get_or_404(session["user_id"])

    barber_id = int(request.form["barber_id"])
    type_id = int(request.form["type_id"])

    hour = datetime.strptime(request.form["hour"], "%H:%M").time()
    schedule_date = datetime.strptime(request.form["date"], "%Y-%m-%d").date()

    if not time(8, 0) <= hour <= time(17, 0):
        flash("Horário permitido apenas entre 08:00 e 17:00.", "error")
        return redirect(url_for(
            "schedulings.client_calendar",
            barber=barber_id,
            date=schedule_date
        ))

    already_exists = (
        Scheduling.query
        .join(Status)
        .filter(
            Scheduling.client_id == user.id,
            Scheduling.barber_id == barber_id,
            Scheduling.date == schedule_date,
            Status.name.in_(["Pendente", "Confirmado"])
        )
        .first()
    )

    if already_exists:
        flash("Você já possui um agendamento para este dia.", "error")
        return redirect(url_for(
            "schedulings.client_calendar",
            barber=barber_id,
            date=schedule_date
        ))

    if has_conflict(barber_id, schedule_date, hour):
        flash("Esse horário já está ocupado.", "error")
        return redirect(url_for(
            "schedulings.client_calendar",
            barber=barber_id,
            date=schedule_date
        ))

    scheduling = Scheduling(
        barber_id=barber_id,
        client_id=user.id,
        type_id=type_id,
        date=schedule_date,
        hour=hour,
        status_id=2
    )

    db.session.add(scheduling)
    db.session.commit()

    flash("Horário marcado com sucesso", "success")
    return redirect(url_for(
        "schedulings.client_calendar",
        barber=barber_id,
        date=schedule_date
    ))

@login_required
@role_required('client')
def edit_scheduling_client(scheduling_id):
    user = User.query.get_or_404(session["user_id"])
    scheduling = Scheduling.query.get_or_404(scheduling_id)

    if scheduling.client_id != user.id:
        abort(403)

    if request.method != "POST":
        abort(405)

    if "status_id" in request.form:
        new_status = int(request.form["status_id"])

        if scheduling.status_id == 1 and new_status == 1:
            abort(400)

        scheduling.status_id = new_status
        db.session.commit()

        if new_status == 1:
            flash("✅ Agendamento confirmado com sucesso!", "success")

        elif new_status == 3:
            flash("❌ Agendamento cancelado.", "warning")

        else:
            flash("Status do agendamento atualizado.", "info")

        return redirect(url_for(
            "schedulings.client_calendar",
            barber=scheduling.barber_id,
            date=scheduling.date
        ))

    if scheduling.status_id == 1:
        abort(403)

    hour_raw = request.form.get("hour")
    type_raw = request.form.get("type_id")

    if not hour_raw or not type_raw:
        abort(400)

    new_hour = datetime.strptime(hour_raw, "%H:%M").time()
    new_type = int(type_raw)

    if not time(8, 0) <= new_hour <= time(17, 0):
        flash("⏰ Horário permitido apenas entre 08:00 e 17:00.", "error")
        return redirect(request.referrer)

    if has_conflict(
        scheduling.barber_id,
        scheduling.date,
        new_hour,
        ignore_id=scheduling.id
    ):
        flash("⚠️ Horário já ocupado.", "error")
        return redirect(request.referrer)

    scheduling.hour = new_hour
    scheduling.type_id = new_type

    db.session.commit()
    flash("✏️ Agendamento atualizado com sucesso.", "success")

    return redirect(url_for(
        "schedulings.client_calendar",
        barber=scheduling.barber_id,
        date=scheduling.date
    ))

def has_conflict(barber_id, date, hour, ignore_id=None):
    query = Scheduling.query.filter(
        Scheduling.barber_id == barber_id,
        Scheduling.date == date,
        Scheduling.hour == hour,
        Scheduling.status_id != 3 
    )

    if ignore_id:
        query = query.filter(Scheduling.id != ignore_id)

    return db.session.query(query.exists()).scalar()

@login_required
@role_required("admin")
def dashboard():
    today = date.today()
    CANCELED_STATUS = 3 

    total_appointments = db.session.query(
        func.count(Scheduling.id)
    )\
    .filter(Scheduling.status_id != CANCELED_STATUS)\
    .scalar() or 0

    total_revenue = db.session.query(
        func.coalesce(func.sum(Type.value), 0)
    )\
    .join(Scheduling, Scheduling.type_id == Type.id)\
    .filter(Scheduling.status_id != CANCELED_STATUS)\
    .scalar() or 0

    average_ticket = (
        total_revenue / total_appointments
        if total_appointments > 0 else 0
    )

    services_count = db.session.query(
        func.count(Type.id)
    ).scalar() or 0

    today_revenue = db.session.query(
        func.coalesce(func.sum(Type.value), 0)
    )\
    .join(Scheduling, Scheduling.type_id == Type.id)\
    .filter(
        Scheduling.status_id != CANCELED_STATUS,
        Scheduling.date == today
    )\
    .scalar() or 0

    last_appointments = db.session.query(
        Scheduling.date,
        Scheduling.hour,
        Type.name.label("service_name"),
        Type.value,
        User.name.label("barber_name")
    )\
    .join(Type, Scheduling.type_id == Type.id)\
    .join(User, User.id == Scheduling.barber_id)\
    .filter(Scheduling.status_id != CANCELED_STATUS)\
    .order_by(Scheduling.date.desc(), Scheduling.hour.desc())\
    .limit(5)\
    .all()

    user = User.query.get(session["user_id"])

    return render_template(
        "administrators/dashboard.html",
        total_revenue=total_revenue,
        total_appointments=total_appointments,
        average_ticket=average_ticket,
        services_count=services_count,
        today_revenue=today_revenue,
        last_appointments=last_appointments,
        user=user,
    )

@login_required
@role_required("barber")
def dashboard_barber():
    today = date.today()
    CANCELED_STATUS = 3 
    barber_id = session["user_id"]

    total_appointments = db.session.query(
        func.count(Scheduling.id)
    )\
    .filter(
        Scheduling.status_id != CANCELED_STATUS,
        Scheduling.barber_id == barber_id
    )\
    .scalar() or 0

    total_revenue = db.session.query(
        func.coalesce(func.sum(Type.value), 0)
    )\
    .join(Scheduling, Scheduling.type_id == Type.id)\
    .filter(
        Scheduling.status_id != CANCELED_STATUS,
        Scheduling.barber_id == barber_id
    )\
    .scalar() or 0

    average_ticket = (
        total_revenue / total_appointments
        if total_appointments > 0 else 0
    )

    services_count = db.session.query(
        func.count(Type.id)
    ).scalar() or 0

    today_revenue = db.session.query(
        func.coalesce(func.sum(Type.value), 0)
    )\
    .join(Scheduling, Scheduling.type_id == Type.id)\
    .filter(
        Scheduling.status_id != CANCELED_STATUS,
        Scheduling.date == today,
        Scheduling.barber_id == barber_id
    )\
    .scalar() or 0

    last_appointments = db.session.query(
        Scheduling.date,
        Scheduling.hour,
        Type.name.label("service_name"),
        Type.value,
        User.name.label("barber_name")
    )\
    .join(Type, Scheduling.type_id == Type.id)\
    .join(User, User.id == Scheduling.barber_id)\
    .filter(
        Scheduling.status_id != CANCELED_STATUS,
        Scheduling.barber_id == barber_id
    )\
    .order_by(Scheduling.date.desc(), Scheduling.hour.desc())\
    .limit(5)\
    .all()

    user = User.query.get(barber_id)

    return render_template(
        "barbers/dashboard.html",
        total_revenue=total_revenue,
        total_appointments=total_appointments,
        average_ticket=average_ticket,
        services_count=services_count,
        today_revenue=today_revenue,
        last_appointments=last_appointments,
        user=user,
    )

@login_required
@role_required('barber')
def barber_calendar():
    user = User.query.get(session["user_id"])

    selected_barber = user.id
    selected_date = request.args.get("date")

    if selected_date:
        selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
    else:
        selected_date = date.today()

    clients = User.query.filter_by(type="client").all()

    horas = [
        time(8, 0), time(9, 0), time(10, 0), time(11, 0),
        time(13, 0), time(14, 0), time(15, 0),
        time(16, 0), time(17, 0)
    ]

    agenda = {h.strftime("%H:%M"): None for h in horas}

    if selected_barber:
        schedulings = (
            Scheduling.query
            .filter_by(barber_id=selected_barber, date=selected_date)
            .order_by(Scheduling.hour)
            .all()
        )

        for s in schedulings:
            inicio_min = s.hour.hour * 60 + s.hour.minute
            duracao_min = s.type.time.hour * 60 + s.type.time.minute
            fim_min = inicio_min + duracao_min

            fim_hora = fim_min // 60
            fim_minuto = fim_min % 60
            s.end_time_str = f"{fim_hora:02d}:{fim_minuto:02d}"

            for h in horas:
                slot_min = h.hour * 60 + h.minute
                if inicio_min <= slot_min < fim_min:
                    agenda[h.strftime("%H:%M")] = s

    return render_template(
        "barbers/schedulings.html",
        clients=clients,
        horas=horas,
        agenda=agenda,
        selected_barber=selected_barber,
        selected_date=selected_date,
        user=user,
        types=Type.query.all(),
        today=date.today()
    )

@login_required
@role_required('barber')
def edit_scheduling_barber(scheduling_id):
    user = User.query.get_or_404(session["user_id"])
    scheduling = Scheduling.query.get_or_404(scheduling_id)

    if user.type != "barber" or scheduling.barber_id != user.id:
        abort(403)

    if request.method != "POST":
        abort(405)

    client_id = request.form.get("client_id", type=int)
    if not client_id:
        abort(400)

    if client_id != scheduling.client_id:
        abort(403)

    if "status_id" in request.form:
        new_status = int(request.form["status_id"])

        if new_status not in (1, 3):
            abort(400)

        scheduling.status_id = new_status
        db.session.commit()

        if new_status == 1:
            flash("✅ Agendamento confirmado!", "success")
        elif new_status == 3:
            flash("❌ Agendamento cancelado.", "warning")

        return redirect(url_for(
            "schedulings.barber_calendar",
            date=scheduling.date
        ))

    if scheduling.status_id == 1:
        abort(403)

    hour_raw = request.form.get("hour")
    type_raw = request.form.get("type_id")

    if not hour_raw or not type_raw:
        abort(400)

    new_hour = datetime.strptime(hour_raw, "%H:%M").time()
    new_type = int(type_raw)

    if not time(8, 0) <= new_hour <= time(17, 0):
        flash("⏰ Horário permitido apenas entre 08:00 e 17:00.", "error")
        return redirect(request.referrer)

    if has_conflict(
        scheduling.barber_id,
        scheduling.date,
        new_hour,
        ignore_id=scheduling.id
    ):
        flash("⚠️ Horário já ocupado.", "error")
        return redirect(request.referrer)

    scheduling.hour = new_hour
    scheduling.type_id = new_type
    scheduling.client_id = client_id

    db.session.commit()
    flash("✏️ Agendamento atualizado com sucesso.", "success")

    return redirect(url_for(
        "schedulings.barber_calendar",
        date=scheduling.date
    ))

@login_required
@role_required("barber")
def create_barber_scheduling():
    user = User.query.get_or_404(session["user_id"])

    barber_id = int(user.id)
    client_id = int(request.form["client_id"])
    type_id = int(request.form["type_id"])

    hour = datetime.strptime(request.form["hour"], "%H:%M").time()
    schedule_date = datetime.strptime(request.form["date"], "%Y-%m-%d").date()

    if not time(8, 0) <= hour <= time(17, 0):
        flash("Horário permitido apenas entre 08:00 e 17:00.", "error")
        return redirect(url_for(
            "schedulings.client_calendar",
            barber=barber_id,
            date=schedule_date
        ))

    already_exists = (
        Scheduling.query
        .join(Status)
        .filter(
            Scheduling.client_id == client_id,
            Scheduling.barber_id == barber_id,
            Scheduling.date == schedule_date,
            Status.name.in_(["Pendente", "Confirmado"])
        )
        .first()
    )

    if already_exists:
        flash("Cliente já possui um agendamento para este dia.", "error")
        return redirect(url_for(
            "schedulings.barber_calendar",
            barber=barber_id,
            date=schedule_date
        ))

    if has_conflict(barber_id, schedule_date, hour):
        flash("Esse horário já está ocupado.", "error")
        return redirect(url_for(
            "schedulings.barber_calendar",
            barber=barber_id,
            date=schedule_date
        ))

    scheduling = Scheduling(
        barber_id=barber_id,
        client_id=client_id,
        type_id=type_id,
        date=schedule_date,
        hour=hour,
        status_id=2
    )

    db.session.add(scheduling)
    db.session.commit()

    flash("Horário marcado com sucesso", "success")
    return redirect(url_for(
        "schedulings.barber_calendar",
        date=schedule_date
    ))
