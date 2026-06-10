from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os
import logging
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()

def create_app(test_config=None):
    app = Flask(__name__)
    
    if test_config is None:
        app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///../estoque.db')
    else:
        app.config.update(test_config)
        
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'chave_padrao_insegura')
    
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    db.init_app(app)
    
    with app.app_context():
        from app.routes.auth import auth_bp
        from app.routes.produtos import produtos_bp
        from app.routes.dashboard import dashboard_bp
        
        app.register_blueprint(auth_bp)
        app.register_blueprint(produtos_bp)
        app.register_blueprint(dashboard_bp)
        
        db.create_all()
        
    return app