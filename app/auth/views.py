from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from app.database import db
from app.users.models import User
import re


auth_bp = Blueprint("auth", __name__)

def login():
    if request.method == "POST":
        login_value = request.form["username"]
        password = request.form["password"]

        user = User.query.filter(
            (User.username == login_value) | (User.email == login_value)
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
            return redirect(url_for("users.barber_dashboard"))

        return redirect(url_for("users.index"))

    return render_template("login.html")

@auth_bp.route("/register", methods=["GET", "POST"])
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

        if cpf:
            cpf_numeros = re.sub(r"\D", "", cpf)
            if len(cpf_numeros) != 11:
                flash("CPF inválido", "error")
                return redirect(url_for("auth.register"))

        if User.query.filter(
            (User.username == username) | (User.email == email)
        ).first():
            flash("Usuário ou email já cadastrados", "warning")
            return redirect(url_for("auth.register"))

        user = User(
            username=username,
            name=name,
            email=email,
            password=generate_password_hash(password),
            phone=phone,
            cpf=cpf,
            type="client"
        )

        db.session.add(user)
        db.session.commit()

        flash("Cadastro realizado com sucesso, realize o login", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")

@auth_bp.route("/register/barber", methods=["GET", "POST"])
def register_barber():
    if request.method == "POST":
        username = request.form["username"]
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        phone = request.form.get("phone")
        cpf = request.form.get("cpf")

        if User.query.filter(
            (User.username == username) | (User.email == email)
        ).first():
            flash("Usuário ou email já cadastrados")
            return redirect(url_for("auth.register_barber"))

        barber = User(
            username=username,
            name=name,
            email=email,
            password=generate_password_hash(password),
            phone=phone,
            cpf=cpf,
            type="barber"
        )

        db.session.add(barber)
        db.session.commit()

        flash("Barbeiro cadastrado com sucesso")
        return redirect(url_for("auth.login"))

    return render_template("auth/register_barber.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
