import re
import uuid
from flask import Blueprint, render_template, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from ..models import db, User, StudentProfile
from ..utils import payload, text, errors
from .. import limiter

auth = Blueprint('auth', __name__)
errors(auth)

@auth.get('/login')
def login_page(): return render_template('auth.html', register=False)

@auth.get('/register')
def register_page(): return render_template('auth.html', register=True)

@auth.post('/api/auth/register')
@limiter.limit('10 per minute')
def register():
    data = payload()
    email = text(data, 'email', 180, True).lower()
    password = text(data, 'password', 128, True)
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email): raise ValueError('Enter a valid email.')
    if len(password) < 10: raise ValueError('Use at least 10 characters for your password.')
    user = User(name=text(data, 'name', 100, True), email=email, password_hash=generate_password_hash(password), role='student')
    try:
        db.session.add(user); db.session.flush()
        db.session.add(StudentProfile(user_id=user.id, student_code='EN-' + uuid.uuid4().hex[:10].upper()))
        db.session.commit()
    except IntegrityError:
        db.session.rollback(); raise ValueError('An account already uses this email.')
    session.clear(); login_user(user)
    return {'redirect': '/dashboard'}, 201

@auth.post('/api/auth/login')
@limiter.limit('10 per minute')
def login_api():
    data = payload()
    user = User.query.filter_by(email=text(data, 'email', 180).lower()).first()
    if not user or not check_password_hash(user.password_hash, text(data, 'password', 128)) or not user.active:
        return {'error': 'Email or password is incorrect.'}, 401
    session.clear(); login_user(user)
    return {'redirect': '/dashboard'}

@auth.post('/api/auth/logout')
@login_required
def logout():
    logout_user(); session.clear()
    return {'redirect': '/login'}
