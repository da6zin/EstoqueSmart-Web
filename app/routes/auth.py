from flask import Blueprint, render_template, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
import random
from app.models import Usuario
from app.forms import LoginForm, CadastroForm
from app import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(email=form.email.data).first()
        if usuario and check_password_hash(usuario.senha, form.senha.data):
            session["usuario_id"] = usuario.id
            session["usuario_nome"] = usuario.nome
            session["usuario_plano"] = usuario.plano
            session["usuario_perfil"] = usuario.perfil
            session["usuario_empresa_id"] = usuario.empresa_id
            return redirect(url_for("dashboard.index"))
        flash("Credenciais inválidas")
    return render_template("login.html", form=form)

@auth_bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    form = CadastroForm()
    if form.validate_on_submit():
        senha_hash = generate_password_hash(form.senha.data)
        
        if form.perfil.data == 'admin':
            empresa_id = random.randint(10000, 99999)
        else:
            if not form.empresa_id.data:
                flash("Operadores precisam fornecer o código da empresa.")
                return redirect(url_for("auth.cadastro"))
            empresa_id = form.empresa_id.data
            
        try:
            novo_usuario = Usuario(
                nome=form.nome.data, 
                email=form.email.data, 
                senha=senha_hash, 
                plano='gratis', 
                perfil=form.perfil.data, 
                empresa_id=empresa_id
            )
            db.session.add(novo_usuario)
            db.session.commit()
            flash("Conta criada com sucesso! Faça login.")
            return redirect(url_for("auth.login"))
        except IntegrityError:
            db.session.rollback()
            flash("Erro: Este email já está cadastrado em nossa base.")
            return redirect(url_for("auth.cadastro"))
    return render_template("cadastro.html", form=form)

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))