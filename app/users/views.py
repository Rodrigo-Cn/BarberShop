from flask import request, render_template, redirect, url_for, session, abort, flash, current_app
from app.utils.decorators import login_required, role_required
from werkzeug.utils import secure_filename
from app.users.models import User
from app.schedulings.models import Type
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import IntegrityError
from sqlalchemy import or_
from app import db
import re
import os

@login_required
@role_required('admin')
def admin_dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "admin":
        abort(403)

    barbers = User.query.filter_by(type="barber").all()
    user = User.query.get(session["user_id"])

    return render_template(
        "administrators/barbers.html",
        barbers=barbers,
        user=user
    )

@login_required
@role_required('admin')
def admin_barbers():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "admin":
        abort(403)

    user = User.query.get(session["user_id"])
    barbers = User.query.filter_by(type="barber").all()

    return render_template(
        "administrators/barbers.html",
        barbers=barbers,
        user=user
    )

@login_required
@role_required('admin')
def admin_services():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "admin":
        abort(403)

    user = User.query.get(session["user_id"])
    services = Type.query.all()

    return render_template(
        "administrators/types.html",
        services=services,
        user=user
    )

@login_required
@role_required("admin")
def admin_clients():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    
    user = User.query.get(session["user_id"])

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
        pagination=pagination,
        user=user
    )

@login_required
@role_required("barber")
def barber_clients():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    
    user = User.query.get(session["user_id"])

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
        "prev": url_for("users.barber_clients", page=page - 1, q=search)
        if pagination_obj.has_prev else None,

        "next": url_for("users.barber_clients", page=page + 1, q=search)
        if pagination_obj.has_next else None,

        "pages": []
    }

    for p in pagination_obj.iter_pages(left_edge=1, right_edge=1, left_current=2, right_current=2):
        if p:
            pagination["pages"].append({
                "number": p,
                "url": url_for("users.barber_clients", page=p, q=search),
                "active": p == page
            })

    return render_template(
        "barbers/clients.html",
        clients=clients,
        pagination=pagination,
        user=user
    )

@login_required
@role_required('admin')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)

    if user.type == "admin":
        flash("Não é permitido excluir usuários administradores.", "error")
        return redirect(url_for("users.admin_clients"))

    user_type = user.type

    try:
        db.session.delete(user)
        db.session.commit()
        if user_type == "barber":
            flash("Barbeiro excluído com sucesso!", "success")
        else: 
            flash("Cliente excluído com sucesso!", "success")
    except Exception as e:
        db.session.rollback()
        flash("Erro ao excluir o usuário.", "error")

    if user_type == "barber":
        return redirect(url_for("users.admin_barbers"))
    else: 
        return redirect(url_for("users.admin_clients"))
    
@login_required
@role_required('barber')
def delete_client(user_id):
    user = User.query.get_or_404(user_id)

    if user.type == "admin" or user.type == "barber":
        flash("Não é permitido excluir usuários administradores.", "error")
        return redirect(url_for("users.barber_clients"))

    try:
        db.session.delete(user)
        db.session.commit()
        flash("Cliente excluído com sucesso!", "success")
    except Exception:
        db.session.rollback()
        flash("Erro ao excluir o usuário.", "error")

    return redirect(url_for("users.barber_clients"))

@login_required
@role_required('admin')
def edit_barber(barber_id):
    barber = User.query.get_or_404(barber_id)

    if barber.type != "barber":
        flash("Este usuário não é um barbeiro.", "error")
        return redirect(url_for("users.admin_barbers"))

    if request.method != "POST":
        return redirect(url_for("users.admin_barbers"))

    username = request.form.get("username", "").strip()
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()
    phone = request.form.get("phone", "").strip()
    cpf = request.form.get("cpf", "").strip()

    if not username or not name or not email:
        flash("Preencha todos os campos obrigatórios", "error")
        return redirect(url_for("users.admin_barbers"))

    if len(username) < 4:
        flash("Usuário deve ter no mínimo 4 caracteres", "error")
        return redirect(url_for("users.admin_barbers"))

    if len(name) < 3:
        flash("Nome inválido", "error")
        return redirect(url_for("users.admin_barbers"))

    email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    if not re.match(email_regex, email):
        flash("Email inválido", "error")
        return redirect(url_for("users.admin_barbers"))

    cpf_numeros = None
    if cpf:
        cpf_numeros = re.sub(r"\D", "", cpf)
        if len(cpf_numeros) != 11:
            flash("CPF inválido", "error")
            return redirect(url_for("users.admin_barbers"))

    if User.query.filter(User.username == username, User.id != barber.id).first():
        flash("Usuário já cadastrado", "warning")
        return redirect(url_for("users.admin_barbers"))

    if User.query.filter(User.email == email, User.id != barber.id).first():
        flash("Email já cadastrado", "warning")
        return redirect(url_for("users.admin_barbers"))

    if cpf_numeros and User.query.filter(User.cpf == cpf_numeros, User.id != barber.id).first():
        flash("CPF já cadastrado", "warning")
        return redirect(url_for("users.admin_barbers"))

    barber.username = username
    barber.name = name
    barber.email = email
    barber.phone = phone
    barber.cpf = cpf_numeros

    if password:
        if len(password) < 6:
            flash("Senha deve ter no mínimo 6 caracteres", "error")
            return redirect(url_for("users.admin_barbers"))

        barber.password = generate_password_hash(password)

    try:
        db.session.commit()
        flash("Barbeiro atualizado com sucesso", "success")
    except IntegrityError:
        db.session.rollback()
        flash("Erro ao atualizar barbeiro", "error")

    return redirect(url_for("users.admin_barbers"))

@login_required
def edit_profile():
    user = User.query.get_or_404(session["user_id"])

    redirect_back = request.referrer or url_for("users.admin_barbers")

    if request.method != "POST":
        return redirect(redirect_back)

    username = request.form.get("username", "").strip()
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()
    phone = request.form.get("phone", "").strip()
    cpf = request.form.get("cpf", "").strip()

    if not username or not name or not email:
        flash("Preencha todos os campos obrigatórios", "error")
        return redirect(redirect_back)

    if len(username) < 4:
        flash("Usuário deve ter no mínimo 4 caracteres", "error")
        return redirect(redirect_back)

    if len(name) < 3:
        flash("Nome inválido", "error")
        return redirect(redirect_back)

    email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    if not re.match(email_regex, email):
        flash("Email inválido", "error")
        return redirect(redirect_back)

    cpf_numeros = None
    if cpf:
        cpf_numeros = re.sub(r"\D", "", cpf)
        if len(cpf_numeros) != 11:
            flash("CPF inválido", "error")
            return redirect(redirect_back)

    if User.query.filter(User.username == username, User.id != user.id).first():
        flash("Usuário já cadastrado", "warning")
        return redirect(redirect_back)

    if User.query.filter(User.email == email, User.id != user.id).first():
        flash("Email já cadastrado", "warning")
        return redirect(redirect_back)

    if cpf_numeros and User.query.filter(User.cpf == cpf_numeros, User.id != user.id).first():
        flash("CPF já cadastrado", "warning")
        return redirect(redirect_back)

    user.username = username
    user.name = name
    user.email = email
    user.phone = phone
    user.cpf = cpf_numeros

    if password:
        if len(password) < 6:
            flash("Senha deve ter no mínimo 6 caracteres", "error")
            return redirect(redirect_back)

        user.password = generate_password_hash(password)

    try:
        db.session.commit()
        flash("Perfil atualizado com sucesso!", "success")
    except IntegrityError:
        db.session.rollback()
        flash("Erro ao atualizar perfil", "error")

    return redirect(redirect_back)

@login_required
@role_required('client')
def client_barbers():
    user = User.query.get(session["user_id"])
    barbers = User.query.filter_by(type="barber").all()

    return render_template(
        "clients/barbers.html",
        barbers=barbers,
        user=user
    )

@login_required
def upload_profile_photo():
    user = User.query.get_or_404(session["user_id"])

    if "photo" not in request.files:
        flash("Nenhuma imagem enviada.", "error")
        return redirect(request.referrer)

    file = request.files["photo"]

    if file.filename == "":
        flash("Selecione uma imagem.", "error")
        return redirect(request.referrer)

    allowed = {"png", "jpg", "jpeg", "webp"}
    ext = file.filename.rsplit(".", 1)[-1].lower()

    if ext not in allowed:
        flash("Formato inválido.", "error")
        return redirect(request.referrer)

    try:
        filename = secure_filename(f"user_{user.id}.{ext}")
        upload_folder = current_app.config["UPLOAD_FOLDER"]

        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)

        user.photo = f"profiles/{filename}"
        db.session.commit()

        flash("Foto atualizada com sucesso!", "success")

    except Exception:
        db.session.rollback()
        flash("Erro ao enviar foto.", "error")

    return redirect(request.referrer)