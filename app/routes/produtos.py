from flask import Blueprint, render_template, redirect, url_for, session, flash, Response
import csv
import io
import random
import string
from app.models import Produto, Movimentacao
from app.forms import ProdutoForm, MovimentacaoForm
from app import db
from datetime import datetime
from zoneinfo import ZoneInfo

def obter_hora_sp():
    return datetime.now(ZoneInfo("America/Sao_Paulo"))

produtos_bp = Blueprint('produtos', __name__)

@produtos_bp.route("/produtos")
def listar():
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
    produtos = Produto.query.filter_by(empresa_id=session["usuario_empresa_id"]).all()
    form_mov = MovimentacaoForm()
    return render_template("produtos.html", produtos=produtos, form_mov=form_mov)

@produtos_bp.route("/produtos/novo", methods=["GET", "POST"])
def novo():
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
    if session.get("usuario_perfil") != "admin":
        flash("Acesso restrito para administradores.")
        return redirect(url_for("produtos.listar"))
        
    empresa_id = session["usuario_empresa_id"]
    total_produtos = Produto.query.filter_by(empresa_id=empresa_id).count()
    limite_atingido = session["usuario_plano"] == 'gratis' and total_produtos >= 25
    
    form = ProdutoForm()
    if form.validate_on_submit():
        if limite_atingido:
            flash("Limite do Plano Grátis atingido! Máximo de 25 produtos.")
            return redirect(url_for('produtos.listar'))
            
        novo_prod = Produto(
            empresa_id=empresa_id,
            nome=form.nome.data, 
            codigo=form.codigo.data, 
            qtd_atual=form.qtd_atual.data, 
            qtd_minima=form.qtd_minima.data,
            preco=form.preco.data
        )
        db.session.add(novo_prod)
        db.session.commit()
        return redirect(url_for('produtos.listar'))
    return render_template("novo_produto.html", form=form)

@produtos_bp.route("/produtos/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
    if session.get("usuario_perfil") != "admin":
        flash("Acesso restrito para administradores.")
        return redirect(url_for("produtos.listar"))
        
    produto = Produto.query.filter_by(id=id, empresa_id=session["usuario_empresa_id"]).first()
    if not produto:
        return redirect(url_for("produtos.listar"))
        
    form = ProdutoForm(obj=produto)
    if form.validate_on_submit():
        produto.nome = form.nome.data
        produto.codigo = form.codigo.data
        produto.qtd_atual = form.qtd_atual.data
        produto.qtd_minima = form.qtd_minima.data
        produto.preco = form.preco.data
        db.session.commit()
        return redirect(url_for("produtos.listar"))
    return render_template("editar_produto.html", form=form, produto=produto)

@produtos_bp.route("/produtos/gerar_aleatorio", methods=["POST"])
def gerar_aleatorio():
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
    if session.get("usuario_perfil") != "admin":
        flash("Acesso restrito para administradores.")
        return redirect(url_for("produtos.listar"))
        
    empresa_id = session["usuario_empresa_id"]
    total_produtos = Produto.query.filter_by(empresa_id=empresa_id).count()
    if session["usuario_plano"] == 'gratis' and total_produtos >= 25:
        flash("Limite do Plano Grátis atingido! Máximo de 25 produtos.")
        return redirect(url_for('produtos.listar'))
        
    sufixo = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    nome = f"Produto Aleatório {sufixo}"
    codigo = f"RND-{random.randint(1000, 9999)}"
    qtd_atual = random.randint(10, 100)
    qtd_minima = random.randint(5, 20)
    preco_gerado = round(random.uniform(5.0, 150.0), 2)
    
    novo_prod = Produto(
        empresa_id=empresa_id,
        nome=nome,
        codigo=codigo,
        qtd_atual=qtd_atual,
        qtd_minima=qtd_minima,
        preco=preco_gerado
    )
    db.session.add(novo_prod)
    db.session.commit()
    return redirect(url_for('produtos.listar'))

@produtos_bp.route("/produtos/deletar/<int:id>", methods=["POST"])
def deletar(id):
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
    if session.get("usuario_perfil") != "admin":
        flash("Acesso restrito para administradores.")
        return redirect(url_for("produtos.listar"))
        
    produto = Produto.query.filter_by(id=id, empresa_id=session["usuario_empresa_id"]).first()
    if produto:
        db.session.delete(produto)
        db.session.commit()
    return redirect(url_for("produtos.listar"))

@produtos_bp.route("/produtos/movimentar/<int:id>", methods=["POST"])
def movimentar(id):
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
        
    produto = Produto.query.filter_by(id=id, empresa_id=session["usuario_empresa_id"]).first()
    if produto:
        form = MovimentacaoForm()
        if form.validate_on_submit():
            tipo = form.tipo.data
            quantidade = form.quantidade.data
            if tipo == "entrada":
                produto.qtd_atual += quantidade
            elif tipo == "saida":
                if produto.qtd_atual >= quantidade:
                    produto.qtd_atual -= quantidade
                else:
                    flash("Quantidade de saída maior que o estoque atual!")
                    return redirect(url_for("produtos.listar", _anchor=f"produto-{id}"))
            nova_movimentacao = Movimentacao(produto_id=produto.id, tipo=tipo, quantidade=quantidade)
            db.session.add(nova_movimentacao)
            db.session.commit()
    return redirect(url_for("produtos.listar", _anchor=f"produto-{id}"))

@produtos_bp.route("/historico")
def historico():
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
    empresa_id = session["usuario_empresa_id"]
    produtos_empresa = Produto.query.filter_by(empresa_id=empresa_id).all()
    ids_produtos = [p.id for p in produtos_empresa]
    movimentacoes = Movimentacao.query.filter(Movimentacao.produto_id.in_(ids_produtos)).order_by(Movimentacao.data.desc()).all()
    lista_movs = []
    for m in movimentacoes:
        p = Produto.query.get(m.produto_id)
        if p:
            lista_movs.append({
                'data_formatada': m.data.strftime('%d/%m/%Y %H:%M'),
                'produto_nome': p.nome,
                'tipo': m.tipo,
                'quantidade': m.quantidade
            })
    return render_template("historico.html", movimentacoes=lista_movs)

@produtos_bp.route("/exportar")
def exportar():
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
    if session.get("usuario_perfil") != "admin":
        flash("Acesso restrito para administradores.")
        return redirect(url_for("produtos.historico"))
    if session.get("usuario_plano") != "pro":
        flash("A exportação de relatórios é uma funcionalidade exclusiva do Plano PRO.")
        return redirect(url_for("dashboard.upgrade"))
        
    empresa_id = session["usuario_empresa_id"]
    produtos = Produto.query.filter_by(empresa_id=empresa_id).all()
    movimentacoes = Movimentacao.query.filter(Movimentacao.produto_id.in_([p.id for p in produtos])).order_by(Movimentacao.data.desc()).all()
    
    si = io.StringIO()
    writer = csv.writer(si, delimiter=';')
    writer.writerow(["RESUMO DO ESTOQUE ATUAL"])
    writer.writerow(["Codigo", "Produto", "Qtd Atual", "Qtd Minima", "Preco", "Valor Total", "Status"])
    for p in produtos:
        status = "Critico" if p.qtd_atual <= p.qtd_minima else "Normal"
        valor_total = p.qtd_atual * p.preco
        writer.writerow([p.codigo, p.nome, p.qtd_atual, p.qtd_minima, f"{p.preco:.2f}", f"{valor_total:.2f}", status])
    writer.writerow([])
    writer.writerow(["HISTORICO DE MOVIMENTACOES"])
    writer.writerow(["Data", "Hora", "Produto", "Codigo", "Tipo", "Quantidade"])
    for m in movimentacoes:
        p = Produto.query.get(m.produto_id)
        if p:
            data_formatada = m.data.strftime('%d/%m/%Y')
            hora_formatada = m.data.strftime('%H:%M')
            writer.writerow([data_formatada, hora_formatada, p.nome, p.codigo, m.tipo, m.quantidade])
    output = '\ufeff' + si.getvalue()
    agora = obter_hora_sp().strftime('%d-%m-%Y_%H-%M')
    nome_arquivo = f"relatorio_estoque_{agora}.csv"
    return Response(
        output,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment;filename={nome_arquivo}"}
    )