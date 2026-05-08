from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_caching import Cache
from app.config import Config
from app.celery_init import celery_init_app

db = SQLAlchemy()
jwt = JWTManager()
cache = Cache(config={
    'CACHE_TYPE': 'redis',
    'CACHE_REDIS_URL': 'redis://localhost:6379/0'
})

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions with THIS app
    db.init_app(app)
    jwt.init_app(app)
    cache.init_app(app)
    CORS(app)
    
    celery_init_app(app)

    # Import models so SQLAlchemy knows them
    from app import models

    # Register blueprints
    from app.auth.routes import auth_bp
    from app.admin.routes import admin_bp
    from app.doctor.routes import doctor_bp
    from app.patient.routes import patient_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(doctor_bp, url_prefix='/api/doctor')
    app.register_blueprint(patient_bp, url_prefix='/api/patient')

    # Initialize database (tables, default data)
    with app.app_context():
        from app.database import init_db
        init_db()

    return app



