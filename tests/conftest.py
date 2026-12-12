import pytest
from werkzeug.security import generate_password_hash
from app import create_app
from app.models import db, User, StudentProfile, TeacherProfile
from scripts.init_db import initialize

@pytest.fixture
def app():
    app=create_app({'TESTING':True,'SQLALCHEMY_DATABASE_URI':'sqlite://','WTF_CSRF_ENABLED':False,'RATELIMIT_ENABLED':False,'SECRET_KEY':'test-secret-only'})
    with app.app_context():
        initialize()
        for role in ['student','teacher','admin','other','unassigned']:
            user=User(name=role,email=role+'@example.test',role='student' if role=='other' else 'teacher' if role=='unassigned' else role,password_hash=generate_password_hash('test-password-123'))
            db.session.add(user)
        db.session.flush()
        db.session.add(StudentProfile(user_id=1,student_code='TEST-1',teacher_id=2))
        db.session.add(StudentProfile(user_id=4,student_code='TEST-2'))
        db.session.add(TeacherProfile(user_id=2)); db.session.commit()
    yield app
    with app.app_context(): db.session.remove(); db.drop_all()

@pytest.fixture
def client(app): return app.test_client()

@pytest.fixture
def login(client):
    def perform(role='student'):
        return client.post('/api/auth/login',json={'email':role+'@example.test','password':'test-password-123'})
    return perform
