from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, IntegerField, FloatField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Optional, NumberRange

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Entrar')

class CadastroForm(FlaskForm):
    nome = StringField('Nome', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired(), Length(min=4)])
    perfil = SelectField('Perfil de Acesso', choices=[('admin', 'Administrador'), ('operador', 'Operador')], validators=[DataRequired()])
    empresa_id = IntegerField('Código da Empresa', validators=[Optional()])
    submit = SubmitField('Cadastrar')

class ProdutoForm(FlaskForm):
    nome = StringField('Nome do Produto', validators=[DataRequired(), Length(max=100)])
    codigo = StringField('Código', validators=[DataRequired(), Length(max=50)])
    preco = FloatField('Preço Unitário (R$)', validators=[DataRequired(), NumberRange(min=0)])
    qtd_atual = IntegerField('Quantidade Atual', validators=[DataRequired(), NumberRange(min=0)])
    qtd_minima = IntegerField('Qtd Mínima (Alerta)', validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField('Salvar Produto')

class MovimentacaoForm(FlaskForm):
    tipo = SelectField('Tipo', choices=[('entrada', 'Entrada'), ('saida', 'Saída')], validators=[DataRequired()])
    quantidade = IntegerField('Quantidade', validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField('Registrar')