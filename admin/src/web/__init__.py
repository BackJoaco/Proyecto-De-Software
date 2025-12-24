from flask import Flask, session, render_template, request, flash, redirect, url_for
from src.web.handlers.login import handle_login, handle_logout, handle_register, login_required,admin_required, get_current_user, permission_required, maintenance_required
from src.core import database
from src.web import config
from datetime import datetime
from src.web.controllers.tag_controllers import tags_bp
from src.web.controllers.site_controllers import bp as sites_bp
from src.web.controllers.history_controllers import bp as history_bp
from src.web.controllers.user_management_controllers import user_management_controllers_bp
from src.web.controllers.mantenimiento_controllers import mantenimiento_bp
from src.web.controllers.perfil_controller import perfil_bp
from src.web.controllers.login_controller import login_bp
from src.web.api.sites import bp as sites_api_bp
from src.web.api.reviews import bp as reviews_api_bp
from src.web.api.auth import bp as auth_api_bp
from src.web.api.users import bp as users_api_bp
from src.web.api.maintenance import bp as maintenance_api_bp
from src.web.api.tags import bp as tags_api_bp
from src.web.controllers.review_controllers import bp as reviews_bp
from src.web.helpers.maintenance_helper import get_maintenance_status
from src.web.storage import storage
from src.web.oauth import oauth
import os
from flask_jwt_extended import JWTManager
from flask_session import Session
from flask_cors import CORS
from src.core.models.public_user import UsuarioPublico  # Import to register the model

jwt = JWTManager()

def create_app(env= "development", static_folder="../../static"):
    print("=" * 50)
    print("ENVIRONMENT VARIABLES CHECK:")
    print(f"VUE_FRONTEND_URL (env): {os.getenv('VUE_FRONTEND_URL')}")
    print(f"GOOGLE_CLIENT_ID: {os.getenv('GOOGLE_CLIENT_ID')[:20]}..." if os.getenv('GOOGLE_CLIENT_ID') else "None")
    print("=" * 50)
    app = Flask(__name__, static_folder=static_folder)

    # Para usar en templates la fecha actual
    app.jinja_env.globals['now'] = datetime.now

    app.config.from_object(config.config[env])

    # Session configuration for development
    app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'
    app.config['SESSION_TYPE'] = 'filesystem'
    app.config['SESSION_PERMANENT'] = False
    app.config['SESSION_FILE_DIR'] = './flask_session'

    # Inicializar sesiones
    Session(app)

    #Inicializo registro con google
    oauth.init_app(app)
    # Registra el proveedor Google usando las claves de config.py
    oauth.register(
        name='google',
        client_id=app.config.get('GOOGLE_CLIENT_ID'),
        client_secret=app.config.get('GOOGLE_CLIENT_SECRET'),
        access_token_url='https://oauth2.googleapis.com/token',
        authorize_url='https://accounts.google.com/o/oauth2/auth',
        api_base_url='https://www.googleapis.com/oauth2/v1/',
        client_kwargs={'scope': 'openid email profile'}, # Los Scopes que configuraste
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration'
    )
    database.init_app(app)
    jwt.init_app(app)
    # Habilitar CORS para API (desarrollo). Ajustar origen según frontend.
    CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173", "https://grupo17.proyecto2025.linti.unlp.edu.ar"]}})
    
    # Inicializar Storage
    storage.init_app(app)

    @app.context_processor
    def inject_maintenance_status():
        maintenance_status = get_maintenance_status()
        return {
            'maintenance_active': maintenance_status['active'],
            'maintenance_message': maintenance_status['message']
        }

    @app.route('/')
    @login_required
    def home():
        return render_template('home.html')

    #Usuarios
    app.register_blueprint(user_management_controllers_bp, url_prefix='/usuarios')

    #Sitios
    app.register_blueprint(sites_bp)
    app.register_blueprint(history_bp)
    
    #tags
    app.register_blueprint(tags_bp, url_prefix='/tags')
    #mantenimiento-SysAdmin
    app.register_blueprint(mantenimiento_bp, url_prefix='/mantenimiento')
    #Perfil
    app.register_blueprint(perfil_bp)
    #Login-register
    app.register_blueprint(login_bp)
    #API
    app.register_blueprint(sites_api_bp)
    app.register_blueprint(reviews_api_bp)
    app.register_blueprint(auth_api_bp)
    app.register_blueprint(users_api_bp)
    app.register_blueprint(maintenance_api_bp)
    app.register_blueprint(tags_api_bp)
    # Reseñas (moderación)
    app.register_blueprint(reviews_bp)
    #Propuestas
    @app.route("/propuestas")
    @login_required
    @maintenance_required()
    def propuestas():
        maintenance_status = get_maintenance_status()
        return render_template("propuestas/index.html",
                             maintenance_active=maintenance_status['active'],
                             maintenance_message=maintenance_status['message']) 


    @app.route("/unauthorized")
    def unauthorized():
        flash("No tienes permiso para acceder a esta página.", "error")
        return redirect(request.referrer or '/')

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", error_code=404, message="Página no encontrada"), 404

    @app.errorhandler(401)
    def unauthorized(error):
        return render_template("error.html", error_code=401, message="No autorizado"), 401

    @app.errorhandler(500)
    def internal_error(error):
        return render_template("error.html", error_code=500, message="Error interno del servidor"), 500
    
    @app.cli.command("reset_db")
    def reset_db():
        database.reset_db()
        database.seed_db()

    return app