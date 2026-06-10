import pytest
from app import create_app, db
from app.models import Usuario
from werkzeug.security import generate_password_hash

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False
    })

    with app.app_context():
        db.create_all()
        senha_hash = generate_password_hash("123456")
        usuario = Usuario(
            nome="Usuario Teste", 
            email="teste@teste.com", 
            senha=senha_hash, 
            perfil="admin", 
            empresa_id=99999
        )
        db.session.add(usuario)
        db.session.commit()
        
        yield app
        
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()