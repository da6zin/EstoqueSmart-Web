from . import db
from datetime import datetime
from zoneinfo import ZoneInfo

def obter_hora_sp():
    return datetime.now(ZoneInfo("America/Sao_Paulo"))

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    senha = db.Column(db.String(200), nullable=False)
    plano = db.Column(db.String(20), default='gratis')
    perfil = db.Column(db.String(20), default='operador')
    empresa_id = db.Column(db.Integer, nullable=False)

class Produto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    empresa_id = db.Column(db.Integer, nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    codigo = db.Column(db.String(50), nullable=False)
    qtd_atual = db.Column(db.Integer, default=0)
    qtd_minima = db.Column(db.Integer, default=0)
    preco = db.Column(db.Float, default=0.0)

class Movimentacao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    produto_id = db.Column(db.Integer, nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False)
    data = db.Column(db.DateTime, default=obter_hora_sp)