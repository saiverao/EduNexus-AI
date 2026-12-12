"""Create the first production administrator interactively, without command-line secrets."""
import getpass
import re
from werkzeug.security import generate_password_hash
from app import create_app
from app.models import db, User
from scripts.init_db import initialize

if __name__=='__main__':
    name=input('Administrator name: ').strip(); email=input('Email: ').strip().lower()
    password=getpass.getpass('Password (at least 12 characters): ')
    if not name or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or len(password)<12: raise SystemExit('Invalid name, email or password length.')
    if password!=getpass.getpass('Repeat password: '): raise SystemExit('Passwords differ.')
    with create_app().app_context():
        initialize()
        if User.query.filter_by(email=email).first(): raise SystemExit('Account already exists; no changes made.')
        db.session.add(User(name=name,email=email,role='admin',password_hash=generate_password_hash(password))); db.session.commit()
    print('Administrator created.')
