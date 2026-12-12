import json
import os
import secrets
from pathlib import Path
from werkzeug.security import generate_password_hash
from app import create_app
from app.models import *
from scripts.init_db import initialize, write_catalogs

def seed():
    if os.getenv('APP_ENV')=='production': raise RuntimeError('Development seeding is forbidden in production.')
    initialize(); credentials=[]; users={}
    for role,name in [('teacher','Dr. Maya Rao'),('admin','Alex Morgan'),('student','Aarav Patel')]:
        email=f'{role}@edunexus.test'; user=User.query.filter_by(email=email).first()
        if not user:
            password=secrets.token_urlsafe(16)
            user=User(name=name,email=email,role=role,password_hash=generate_password_hash(password)); db.session.add(user); db.session.flush()
            credentials.append({'role':role,'email':email,'password':password})
        users[role]=user
    if not TeacherProfile.query.filter_by(user_id=users['teacher'].id).first(): db.session.add(TeacherProfile(user_id=users['teacher'].id))
    if not StudentProfile.query.filter_by(user_id=users['student'].id).first():
        student=StudentProfile(user_id=users['student'].id,student_code='EN-DEMO-001',teacher_id=users['teacher'].id,course='B.Tech Computer Science',semester=3,interests='data science, intelligent applications',skills='python,sql,communication',background='Computer science undergraduate',industry='technology',goals='Build useful AI products',projects='Student analytics dashboard')
        db.session.add(student); db.session.flush()
        for subject,mark in [('Data Structures',84),('Mathematics',78),('Database Systems',91),('Computer Networks',72)]:
            record=AcademicRecord(student_id=student.id,subject=subject,semester=3,marks=mark,internal=mark-3,feedback='Keep practicing with applied projects.')
            db.session.add(record); db.session.flush(); db.session.add(Attendance(record_id=record.id,percentage=89)); db.session.add(Assignment(record_id=record.id,completion=85))
        db.session.add(Notification(user_id=users['student'].id,data={'message':'Welcome! Complete your profile, then explore your career matches.'}))
    db.session.commit()
    path=Path('instance/dev-accounts.json')
    if credentials:
        previous=json.loads(path.read_text()) if path.exists() else []
        path.write_text(json.dumps(previous+credentials,indent=2))
    write_catalogs()
    print('Development accounts are stored privately in instance/dev-accounts.json. Existing passwords were preserved.')

if __name__=='__main__':
    with create_app().app_context(): seed()
