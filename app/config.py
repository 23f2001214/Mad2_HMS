import os
from datetime import timedelta

class Config:
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Database
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, '../instance/hospital.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Secret key for sessions
    SECRET_KEY = 'abcdefghijklmnopqrstuvwxyz12334567890!@##$%^^&**((){ ]{}??/|\ SECRET_KEY)'
    
    # JWT Configuration
    JWT_SECRET_KEY = 'jwt-secret-key-abcdefghijklmnopqrstuvwxyz12334567890!@##$%^^&**((){ ]{}??/|\ SECRET_KEY'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    
    # Redis Configuration
    REDIS_URL = 'redis://localhost:6379/0'
    CACHE_TYPE = 'redis'
    CACHE_REDIS_URL = 'redis://localhost:6379/0'
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Celery Configuration
    CELERY_BROKER_URL = 'redis://localhost:6379/0'
    CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
    CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
    
    # Export folder
    EXPORT_FOLDER = os.path.join(BASE_DIR, '../exports')
