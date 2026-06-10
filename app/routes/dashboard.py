from flask import Blueprint, render_template, redirect, url_for, session, flash, request
from app.models import Produto, Usuario
from app import db

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route("/")
def index():
    if "usuario_empresa_id" not in session:
        session.clear()
        return redirect(url_for("auth.login"))
        
    empresa_id = session["usuario_empresa_id"]
    produtos = Produto.query.filter_by(empresa_id=empresa_id).all()
    total = len(produtos)
    criticos = [p for p in produtos if p.qtd_atual <= p.qtd_minima]
    total_valor_estoque = sum(p.qtd_atual * p.preco for p in produtos)
    return render_template("dashboard.html", total=total, criticos=criticos, total_valor_estoque=total_valor_estoque)

@dashboard_bp.route("/upgrade", methods=["GET", "POST"])
def upgrade():
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
    if session.get("usuario_perfil") != "admin":
        flash("Acesso restrito para administradores.")
        return redirect(url_for("dashboard.index"))
        
    usuario = Usuario.query.get(session["usuario_id"])
    if request.method == "POST":
        usuario.plano = 'pro'
        db.session.commit()
        session["usuario_plano"] = 'pro'
        flash("Pagamento aprovado! Você agora é um usuário PRO.")
        return redirect(url_for("dashboard.index"))
    return render_template("upgrade.html", usuario=usuario)