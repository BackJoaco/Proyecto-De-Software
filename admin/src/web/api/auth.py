from flask import Blueprint, jsonify, redirect, request, url_for
from src.web.config import Config
from flask_jwt_extended import create_access_token, unset_jwt_cookies, jwt_required # type: ignore

from src.core.repositories import user_repository

from src.web.handlers.response_handlers import handle_server_error, handle_validation_error, safe_handler
from src.web.oauth import oauth

import requests, logging

bp = Blueprint("auth_api", __name__, url_prefix="/api")

@bp.get("/auth/logout")
@safe_handler
@jwt_required()
def logout():
    response = jsonify()
    unset_jwt_cookies(response)
    return response, 200

@bp.get("/auth/google")
@safe_handler
def google_login():
    redirect_uri = url_for('auth_api.google_callback', _external=True)
    logging.info(f"Redirect URI: {redirect_uri}")
    return oauth.google.authorize_redirect(redirect_uri)

@bp.get("/auth/google/callback")
@safe_handler
def google_callback():
    logging.info(f"DEBUG: Iniciando google_callback")
    code = request.args.get('code')
    if not code:
        return handle_validation_error({"code": ["No authorization code provided"]})

    # Exchange code for access token manually
    token_url = "https://oauth2.googleapis.com/token"
    redirect_uri = url_for('auth_api.google_callback', _external=True)
    token_data = {
        "client_id": Config.GOOGLE_CLIENT_ID,
        "client_secret": Config.GOOGLE_CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri
    }
    token_response = requests.post(token_url, data=token_data)
    token_response.raise_for_status()
    token_info = token_response.json()
    access_token = token_info.get("access_token")

    if not access_token:
        return handle_validation_error({"access_token": ["Failed to obtain access token"]})

    # Get user info
    user_info_url = "https://www.googleapis.com/oauth2/v1/userinfo"
    headers = {"Authorization": f"Bearer {access_token}"}
    user_response = requests.get(user_info_url, headers=headers)
    user_response.raise_for_status()
    user_info = user_response.json()
    logging.info(f"DEBUG: User info: {user_info}")

    email = user_info.get('email')
    name = user_info.get('name')
    picture = user_info.get('picture')

    if not email or not name:
        return handle_validation_error({"email": ["Missing email or name from OAuth provider"]})

    # Register or update user
    user = user_repository.get_or_create_social_user(email, name, picture)
    if not user:
        logging.error(f"ERROR: get_or_create_social_user returned None for email={email}")
        return handle_server_error(message="Failed to register user")

    claims = {
        "user_id": user.id,
        "email": user.email,
        "name": user.name,
        "picture": user.picture,
    }
    acces_token = create_access_token(identity=str(user.id), additional_claims=claims)

    # Redirect to frontend with token
    frontend_url = "https://grupo17.proyecto2025.linti.unlp.edu.ar"
    return redirect(f"{frontend_url}/login?token={acces_token}")