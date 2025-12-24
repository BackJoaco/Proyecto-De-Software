import os
from os import environ
from datetime import timedelta
from flask_jwt_extended import JWTManager


class Config: 
    TESTING = False
    SECRET_KEY = "yOei2gzbmCNg6bRm5C2X"
    VITE_API_BASE_URL =environ.get("GRUPO17_VITE_API_BASE_URL")
    SESSION_TYPE = "filesystem"
    SESSION_PERMANENT = True                 # activa sesiones con expiración
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)  # duración de la sesión
    SESSION_USE_SIGNER = True                # firma la cookie de sesión
    SESSION_COOKIE_HTTPONLY = True           # más seguridad
    SESSION_REFRESH_EACH_REQUEST = True    
    GOOGLE_CLIENT_ID = environ.get("GRUPO17_GOOGLE_CLIENT_ID", "737461561751-peehe0q1vuj07lgpf32d48j2rekhadt6.apps.googleusercontent.com")
    GOOGLE_CLIENT_SECRET = environ.get("GRUPO17_GOOGLE_CLIENT_SECRET", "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")
    JWT_SECRET = environ.get("JWT_SECRET", "your_jwt_secret_here")
    VUE_FRONTEND_URL = environ.get("GRUPO17_VUE_FRONTEND_URL", "http://localhost:5173")
    SQLALCHEMY_ENGINES_OPTIONS ={
        "pool_size":10,
        "pool_recycle":60,
        "pool_pre_ping":True,
    }
    JWT_SECRET_KEY = SECRET_KEY
    JWT_TOKEN_LOCATION = ["cookies", "headers"]
    JWT_HEADER_TYPE = "Bearer"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=30)
    JWT_ACCESS_COOKIE_NAME = "access_token_cookie"
class ProductionConfig(Config):
    SERVER_NAME = 'admin-grupo17.proyecto2025.linti.unlp.edu.ar'
    PREFERRED_URL_SCHEME = 'https'
    VUE_FRONTEND_URL = "https://grupo17.proyecto2025.linti.unlp.edu.ar"
    MINIO_SERVER = environ.get("MINIO_SERVER")
    VUE_FRONTEND_URL=environ.get("GRUPO17_GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_ID=environ.get("GRUPO17_GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET=environ.get("GRUPO17_GOOGLE_CLIENT_SECRET")
    VITE_API_BASE_URL =environ.get("GRUPO17_VITE_API_BASE_URL")
    MINIO_ACCESS_KEY = environ.get("MINIO_ACCESS_KEY")
    MINIO_SECRET_KEY = environ.get("MINIO_SECRET_KEY")
    MINIO_SECURE = environ.get("MINIO_SECURE", "true").lower() == "true"
    MINIO_BUCKET = environ.get("MINIO_BUCKET", "grupo17")
    SQLALCHEMY_ENGINES = {'default': environ.get("DATABASE_URL")}

class DevelopmentConfig(Config):
    SECRET_KEY = "your_dev_secret_key"
    SERVER_NAME = 'localhost:5000'
    PREFERRED_URL_SCHEME = 'http'
    VUE_FRONTEND_URL = "http://localhost:5173"

    # MINIO
    MINIO_SERVER = "127.0.0.1:9000"
    MINIO_ACCESS_KEY = "minioadmin"
    MINIO_SECRET_KEY = "minioadmin"
    MINIO_SECURE = False
    MINIO_BUCKET = "grupo17"
    # MINIO

    DB_USER= environ.get("DB_USER") or "postgres"
    DB_PASSWORD= environ.get("DB_PASSWORD") or "admin"
    DB_HOST= environ.get("DB_HOST") or "localhost"
    DB_PORT= environ.get("DB_PORT") or "5432"
    DB_NAME= environ.get("DB_NAME") or "grupo17"
    DB_SCHEME= "postgresql+psycopg2"
    SQLALCHEMY_ENGINES = {'default': f"{DB_SCHEME}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"}

class TestingConfig(Config):
    TESTING = True

config = {
    'production': ProductionConfig,
    'development': DevelopmentConfig,
    'testing': TestingConfig
}
