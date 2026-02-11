from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.utils.decorators import login_required, role_required
from werkzeug.security import generate_password_hash, check_password_hash
from app.database import db
from app.users.models import User
from sqlalchemy.exc import IntegrityError
import re

auth_bp = Blueprint("auth", __name__)

def login():
    if "user_id" in session:
        user_type = session.get("user_type")

        if user_type == "admin":
            return redirect(url_for("users.admin_dashboard"))

        if user_type == "barber":
            return redirect(url_for("schedulings.barber_calendar"))

        return redirect(url_for("schedulings.client_calendar"))

    if request.method == "POST":
        login_value = request.form["username"]
        password = request.form["password"]

        user = User.query.filter(
            (User.username == login_value) |
            (User.email == login_value)
        ).first()

        if not user or not check_password_hash(user.password, password):
            flash("Usuário ou senha inválidos", "error")
            return redirect(url_for("auth.login"))

        session["user_id"] = user.id
        session["user_type"] = user.type
        session["username"] = user.username

        if user.type == "admin":
            return redirect(url_for("users.admin_dashboard"))

        if user.type == "barber":
            return redirect(url_for("schedulings.barber_calendar"))

        return redirect(url_for("schedulings.client_calendar"))

    return render_template("login.html")

def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        phone = request.form.get("phone", "").strip()
        cpf = request.form.get("cpf", "").strip()

        if not username or not name or not email or not password:
            flash("Preencha todos os campos obrigatórios", "error")
            return redirect(url_for("auth.register"))

        if len(username) < 4:
            flash("Usuário deve ter no mínimo 4 caracteres", "error")
            return redirect(url_for("auth.register"))

        if len(name) < 3:
            flash("Nome inválido", "error")
            return redirect(url_for("auth.register"))

        email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_regex, email):
            flash("Email inválido", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 6:
            flash("Senha deve ter no mínimo 6 caracteres", "error")
            return redirect(url_for("auth.register"))

        cpf_numeros = None
        if cpf:
            cpf_numeros = re.sub(r"\D", "", cpf)
            if len(cpf_numeros) != 11:
                flash("CPF inválido", "error")
                return redirect(url_for("auth.register"))

        if User.query.filter_by(username=username).first():
            flash("Usuário já cadastrado", "warning")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("Email já cadastrado", "warning")
            return redirect(url_for("auth.register"))

        if cpf_numeros and User.query.filter_by(cpf=cpf_numeros).first():
            flash("CPF já cadastrado", "warning")
            return redirect(url_for("auth.register"))

        user = User(
            username=username,
            name=name,
            email=email,
            password=generate_password_hash(password),
            phone=phone,
            cpf=cpf_numeros,
            type="client"
        )

        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Erro ao cadastrar usuário (dados duplicados)", "error")
            return redirect(url_for("auth.register"))

        flash("Cadastro realizado com sucesso, realize o login", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")

@login_required
@role_required('admin')
def register_barber():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        phone = request.form.get("phone", "").strip()
        cpf = request.form.get("cpf", "").strip()

        if not username or not name or not email or not password:
            flash("Preencha todos os campos obrigatórios", "error")
            return redirect(url_for("users.admin_dashboard"))

        if len(username) < 4:
            flash("Usuário deve ter no mínimo 4 caracteres", "error")
            return redirect(url_for("users.admin_dashboard"))

        if len(name) < 3:
            flash("Nome inválido", "error")
            return redirect(url_for("users.admin_dashboard"))

        email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_regex, email):
            flash("Email inválido", "error")
            return redirect(url_for("users.admin_dashboard"))

        if len(password) < 6:
            flash("Senha deve ter no mínimo 6 caracteres", "error")
            return redirect(url_for("users.admin_dashboard"))

        cpf_numeros = None
        if cpf:
            cpf_numeros = re.sub(r"\D", "", cpf)
            if len(cpf_numeros) != 11:
                flash("CPF inválido", "error")
                return redirect(url_for("users.admin_dashboard"))

        if User.query.filter_by(username=username).first():
            flash("Usuário já cadastrado", "warning")
            return redirect(url_for("users.admin_dashboard"))

        if User.query.filter_by(email=email).first():
            flash("Email já cadastrado", "warning")
            return redirect(url_for("users.admin_dashboard"))

        if cpf_numeros and User.query.filter_by(cpf=cpf_numeros).first():
            flash("CPF já cadastrado", "warning")
            return redirect(url_for("users.admin_dashboard"))

        barber = User(
            username=username,
            name=name,
            email=email,
            password=generate_password_hash(password),
            phone=phone,
            cpf=cpf_numeros,
            type="barber"
        )

        try:
            db.session.add(barber)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Erro ao cadastrar barbeiro (dados duplicados)", "error")
            return redirect(url_for("users.admin_dashboard"))

        flash("Barbeiro cadastrado com sucesso", "success")
        return redirect(url_for("users.admin_dashboard"))

    return redirect(url_for("users.admin_dashboard"))

@login_required
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
