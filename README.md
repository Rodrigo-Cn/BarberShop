# 💈 Sistema BarberShop

Sistema de gerenciamento para barbearias desenvolvido com **Flask**, permitindo o controle de usuários, serviços e agendamentos, com diferentes perfis de acesso.

---

## 📌 Descrição do Sistema

O **Sistema BarberShop** tem como objetivo facilitar a administração de uma barbearia, oferecendo funcionalidades como:

- Cadastro e autenticação de usuários
- Controle de perfis (Administrador, Barbeiro e Cliente)
- Gerenciamento de serviços
- Agendamento de horários
- Controle de barbeiros
- Persistência de dados com ORM

Cada perfil possui permissões específicas, garantindo segurança e organização.

---

## 👤 Perfis de Usuário

### 🔑 Administrador
Responsável pela gestão geral do sistema.

Credenciais:
```
Usuário: admin
Senha: admin123
```

---

### ✂️ Barbeiro
Visualiza seus próprios agendamentos e disponibilidade.

Credenciais:
```
Usuário: henriquebarber
Senha: henriquebarber
```

---

### 🙋 Cliente
Pode realizar e visualizar seus agendamentos.

Credenciais:
```
Usuário: rodrigo
Senha: rodrigo123
```

---

## 🛠️ Ferramentas e Tecnologias Utilizadas

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Alembic
- Jinja2
- SQLite / PostgreSQL (dependendo da configuração)

---

## 📦 Dependências do Projeto

```
alembic==1.18.4
blinker==1.9.0
click==8.3.1
colorama==0.4.6
Flask==3.1.2
Flask-Migrate==4.1.0
Flask-SQLAlchemy==3.1.1
greenlet==3.3.1
itsdangerous==2.2.0
Jinja2==3.1.6
Mako==1.3.10
MarkupSafe==3.0.3
SQLAlchemy==2.0.46
typing_extensions==4.15.0
Werkzeug==3.1.5
```

---

## ▶️ Como Executar o Projeto

### 1️⃣ Criar o ambiente virtual
```
python -m venv venv
```

### 1️⃣ Ativar o ambiente virtual
```
venv/Scripts/activate
```

### 2️⃣ Instalar as dependências
```
pip install -r requirements.txt
```

### 3️⃣ Executar o sistema
```
flask run
```

A aplicação estará disponível em:
```
http://127.0.0.1:5000/
```

---

## 🧱 Diagrama de Classes

![Diagrama de Classes](app/static/images/diagram_class.png)