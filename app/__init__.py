import os
import secrets
import sqlite3
from pathlib import Path
from flask import Flask, jsonify, request
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFProtect, CSRFError
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from sqlalchemy import event
from sqlalchemy.engine import Engine
from dotenv import load_dotenv
from .models import db, User

csrf = CSRFProtect()
login = LoginManager()
limiter = Limiter(key_func=get_remote_address, default_limits=['300 per minute'], storage_uri='memory://')

@event.listens_for(Engine, 'connect')
def foreign_keys(connection, _):
    if isinstance(connection, sqlite3.Connection): connection.execute('PRAGMA foreign_keys=ON')

def create_app(config=None):
    load_dotenv()
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(exist_ok=True)
    production = os.getenv('APP_ENV') == 'production'
    secret = os.getenv('SECRET_KEY')
    if production and (not secret or len(secret) < 32 or secret == 'replace-with-a-random-secret'):
        raise RuntimeError('Production requires a random SECRET_KEY of at least 32 characters.')
    if not secret:
        secret_path = Path(app.instance_path) / 'development-secret'
        if not secret_path.exists(): secret_path.write_text(secrets.token_hex(32))
        secret = secret_path.read_text()
    app.config.update(SECRET_KEY=secret, SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL', 'sqlite:///edunexus.db'),
                      MAX_CONTENT_LENGTH=5 * 1024 * 1024, SESSION_COOKIE_HTTPONLY=True,
                      SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=production or os.getenv('COOKIE_SECURE') == 'true',
                      SQLALCHEMY_TRACK_MODIFICATIONS=False, WTF_CSRF_TIME_LIMIT=3600)
    if config: app.config.update(config)
    app.config['DEMO_EPHEMERAL'] = os.getenv('DEMO_EPHEMERAL') == 'true'
    db.init_app(app); login.init_app(app); csrf.init_app(app); limiter.init_app(app)
    login.login_view = 'auth.login_page'
    from .routes.auth import auth
    from .routes.pages import pages
    from .routes.students import students
    from .routes.intelligence import intelligence
    from .routes.admin import admin
    for blueprint in (auth, pages, students, intelligence, admin): app.register_blueprint(blueprint)
    @login.user_loader
    def load_user(uid):
        user = db.session.get(User, int(uid))
        return user if user and user.active else None
    @login.unauthorized_handler
    def unauthorized():
        if request.path.startswith('/api/'): return jsonify(error='Please sign in.'), 401
        from flask import redirect, url_for
        return redirect(url_for('auth.login_page'))
    @app.errorhandler(CSRFError)
    def csrf_error(error): return jsonify(error='Your session expired. Refresh the page and try again.'), 400
    @app.errorhandler(413)
    def too_large(error): return jsonify(error='Upload must be smaller than 5 MB.'), 413
    @app.errorhandler(429)
    def rate_limit(error): return jsonify(error='Too many requests. Please wait a minute.'), 429
    @app.after_request
    def headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Referrer-Policy'] = 'same-origin'
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        if current_user.is_authenticated: response.headers['Cache-Control'] = 'no-store'
        return response
    @app.get('/health')
    def health(): return {'status': 'ok'}
    return app
