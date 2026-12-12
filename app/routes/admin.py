import uuid
from flask import Blueprint, abort
from flask_login import current_user, logout_user
from werkzeug.security import generate_password_hash
from ..models import *
from ..utils import *

admin=Blueprint('admin',__name__)
errors(admin)

@admin.get('/api/admin/users')
@roles('admin')
def users(): return {'users':[{'id':u.id,'name':u.name,'email':u.email,'role':u.role,'active':u.active} for u in User.query.all()]}

@admin.post('/api/admin/users')
@roles('admin')
def create_user():
    from .auth import re
    data=payload(); role=text(data,'role',20)
    if role not in ['student','teacher','admin']: raise ValueError('Invalid role.')
    password=text(data,'password',128,True); email=text(data,'email',180,True).lower()
    if len(password)<10 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise ValueError('Use a valid email and a password of at least 10 characters.')
    if User.query.filter_by(email=email).first(): raise ValueError('Email already registered.')
    user=User(name=text(data,'name',100,True),email=email,role=role,password_hash=generate_password_hash(password))
    db.session.add(user); db.session.flush()
    if role=='student': db.session.add(StudentProfile(user_id=user.id,student_code='EN-'+uuid.uuid4().hex[:10].upper()))
    if role=='teacher': db.session.add(TeacherProfile(user_id=user.id))
    audit('Created user account'); db.session.commit()
    return {'id':user.id},201

@admin.put('/api/admin/users/<int:uid>')
@roles('admin')
def update_user(uid):
    user=db.get_or_404(User,uid); data=payload()
    if uid==current_user.id: raise ValueError('You cannot disable your own administrator account.')
    if 'active' in data:
        if not isinstance(data['active'],bool): raise ValueError('active must be boolean.')
        user.active=data['active']
    if 'name' in data: user.name=text(data,'name',100,True)
    audit('Updated user account'); db.session.commit()
    return {'message':'Account updated.'}

def erase_user(user):
    uid=user.id
    for path in LearningPath.query.filter_by(user_id=uid): LearningTask.query.filter_by(path_id=path.id).delete()
    for session in InterviewSession.query.filter_by(user_id=uid): InterviewAnswer.query.filter_by(session_id=session.id).delete()
    for model in [ResumeAnalysis,PerformancePrediction,CareerRecommendation,LearningPath,InterviewSession,ChatHistory,Notification,ActivityLog]: model.query.filter_by(user_id=uid).delete()
    student=StudentProfile.query.filter_by(user_id=uid).first()
    if student:
        for r in AcademicRecord.query.filter_by(student_id=student.id):
            Attendance.query.filter_by(record_id=r.id).delete(); Assignment.query.filter_by(record_id=r.id).delete()
        AcademicRecord.query.filter_by(student_id=student.id).delete(); StudentSkill.query.filter_by(student_id=student.id).delete(); db.session.delete(student)
    StudentProfile.query.filter_by(teacher_id=uid).update({'teacher_id':None})
    TeacherProfile.query.filter_by(user_id=uid).delete(); db.session.delete(user)

@admin.delete('/api/admin/users/<int:uid>')
@roles('admin')
def delete_user(uid):
    if uid==current_user.id: raise ValueError('Use your profile to delete your own account.')
    erase_user(db.get_or_404(User,uid)); audit('Deleted user account'); db.session.commit()
    return {'message':'Account and private data deleted.'}

@admin.delete('/api/profile')
@roles('student','teacher','admin')
def delete_self():
    from werkzeug.security import check_password_hash
    if not check_password_hash(current_user.password_hash,text(payload(),'password',128)): abort(403)
    if current_user.role=='admin' and User.query.filter_by(role='admin',active=True).count()==1: raise ValueError('Create another active administrator first.')
    user=db.session.get(User,current_user.id); logout_user(); erase_user(user); db.session.commit()
    return {'redirect':'/'}

@admin.post('/api/admin/courses')
@roles('admin')
def add_course(): return save_course()

@admin.put('/api/admin/courses/<int:cid>')
@roles('admin')
def edit_course(cid): return save_course(db.get_or_404(Course,cid))

def save_course(course=None):
    data=payload(); course=course or Course()
    for key in ['name','college','field']: setattr(course,key,text(data,key,100,True))
    course.minimum_marks=number(data,'minimum_marks'); course.description=text(data,'description',2000)
    course.sample=True
    db.session.add(course); db.session.flush()
    admission=Admission.query.filter_by(course_id=course.id).first() or Admission(course_id=course.id)
    for key in ['procedure','documents','scholarship']: setattr(admission,key,text(data,key,2000,True))
    db.session.add(admission); audit('Updated sample admission catalog'); db.session.commit()
    return {'id':course.id}

@admin.delete('/api/admin/courses/<int:cid>')
@roles('admin')
def delete_course(cid):
    course=db.get_or_404(Course,cid); Admission.query.filter_by(course_id=cid).delete(); db.session.delete(course); db.session.commit()
    return {'message':'Course deleted.'}

@admin.get('/api/admin/activity')
@roles('admin')
def activity(): return {'activities':[{'user_id':a.user_id,'action':a.data['action'],'date':a.created_at.isoformat()} for a in ActivityLog.query.order_by(ActivityLog.id.desc()).limit(100)]}

@admin.put('/api/admin/careers/<int:cid>')
@roles('admin')
def edit_career(cid):
    career=db.get_or_404(CareerProfile,cid); data=payload()
    for key in ['skills','description']: setattr(career,key,text(data,key,3000,True))
    if 'resource' in data:
        from urllib.parse import urlparse
        resource=text(data,'resource',300,True)
        parsed=urlparse(resource)
        if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError('Learning resources must use a valid HTTPS URL without credentials.')
        career.resource=resource
    audit('Updated career catalog'); db.session.commit()
    return {'message':'Career profile updated.'}
