import csv
import io
from flask import Blueprint, request, Response, abort
from flask_login import current_user, login_required
from ..models import *
from ..utils import *

students = Blueprint('students', __name__)
errors(students)

def visible_students():
    query = StudentProfile.query
    if current_user.role == 'student': query = query.filter_by(user_id=current_user.id)
    if current_user.role == 'teacher': query = query.filter_by(teacher_id=current_user.id)
    return query

def serialize(student):
    return {key: getattr(student, key) for key in ['id','student_code','teacher_id','course','semester','interests','skills','background','industry','goals','projects','preferred_career']} | {'name': student.user.name, 'email': student.user.email}

def record_json(record):
    attendance = Attendance.query.filter_by(record_id=record.id).first()
    assignment = Assignment.query.filter_by(record_id=record.id).first()
    return {'id':record.id,'student_id':record.student_id,'subject':record.subject,'semester':record.semester,'marks':record.marks,'internal':record.internal,'feedback':record.feedback,'attendance':attendance.percentage if attendance else 0,'assignments':assignment.completion if assignment else 0}

@students.get('/api/students')
@login_required
def list_students():
    rows = [serialize(s) for s in visible_students().all()]
    search = request.args.get('q','').lower()
    rows = [s for s in rows if search in (s['name'] + s['student_code'] + s['course']).lower()]
    sort = request.args.get('sort','name')
    if sort not in ['name','course','semester','student_code']: sort='name'
    return {'students': sorted(rows,key=lambda s:s[sort])}

@students.get('/api/profile')
@login_required
def profile():
    student = StudentProfile.query.filter_by(user_id=current_user.id).first()
    return {'profile':serialize(student) if student else {'name':current_user.name,'email':current_user.email,'role':current_user.role}}

@students.put('/api/students/<int:sid>')
@login_required
def update_student(sid):
    student = student_access(sid); data = payload()
    for key in ['course','interests','skills','background','industry','goals','projects','preferred_career']:
        if key in data: setattr(student,key,text(data,key,1000))
    if 'semester' in data: student.semester = int(number(data,'semester',1,12))
    if 'name' in data: student.user.name = text(data,'name',100,True)
    if 'teacher_id' in data and current_user.role == 'admin':
        teacher = db.session.get(User,int(number(data,'teacher_id',1,1000000)))
        if not teacher or teacher.role != 'teacher': raise ValueError('Choose a teacher account.')
        student.teacher_id=teacher.id
    StudentSkill.query.filter_by(student_id=sid).delete()
    for skill in set(student.skills.split(',')):
        if skill.strip(): db.session.add(StudentSkill(student_id=sid,name=skill.strip()[:100]))
    audit('Updated student profile'); db.session.commit()
    return {'profile':serialize(student)}

@students.get('/api/students/<int:sid>/records')
@login_required
def records(sid):
    student_access(sid)
    return {'records':[record_json(r) for r in AcademicRecord.query.filter_by(student_id=sid).order_by(AcademicRecord.semester,AcademicRecord.id).all()]}

def save_record(sid, data, record=None):
    student_access(sid)
    record = record or AcademicRecord(student_id=sid)
    record.subject=text(data,'subject',100,True)
    record.semester=int(number(data,'semester',1,12))
    record.marks=number(data,'marks'); record.internal=number(data,'internal')
    record.feedback=text(data,'feedback',2000)
    attendance=number(data,'attendance'); completion=number(data,'assignments')
    db.session.add(record); db.session.flush()
    a=Attendance.query.filter_by(record_id=record.id).first() or Attendance(record_id=record.id)
    a.percentage=attendance; db.session.add(a)
    a=Assignment.query.filter_by(record_id=record.id).first() or Assignment(record_id=record.id)
    a.completion=completion; db.session.add(a)
    return record

@students.post('/api/students/<int:sid>/records')
@roles('admin','teacher','student')
def add_record(sid):
    record=save_record(sid,payload()); audit('Added academic record'); db.session.commit()
    return record_json(record),201

@students.put('/api/records/<int:rid>')
@login_required
def edit_record(rid):
    record=db.get_or_404(AcademicRecord,rid)
    save_record(record.student_id,payload(),record); audit('Updated academic record'); db.session.commit()
    return record_json(record)

@students.delete('/api/records/<int:rid>')
@login_required
def delete_record(rid):
    record=db.get_or_404(AcademicRecord,rid); student_access(record.student_id)
    Attendance.query.filter_by(record_id=rid).delete(); Assignment.query.filter_by(record_id=rid).delete()
    db.session.delete(record); audit('Deleted academic record'); db.session.commit()
    return {'message':'Record deleted.'}

@students.post('/api/students/<int:sid>/import')
@login_required
def import_csv(sid):
    student_access(sid)
    upload=request.files.get('file')
    if not upload or not upload.filename.lower().endswith('.csv'): raise ValueError('Choose a CSV file.')
    try: rows=list(csv.DictReader(io.StringIO(upload.read().decode('utf-8-sig'))))
    except UnicodeError: raise ValueError('Use UTF-8 CSV format.')
    if not rows or len(rows)>500: raise ValueError('Import between 1 and 500 records.')
    for row in rows: save_record(sid,row)
    audit('Imported academic CSV'); db.session.commit()
    return {'message':f'Imported {len(rows)} records.'}

@students.get('/api/students/<int:sid>/export')
@login_required
def export_csv(sid):
    student_access(sid); stream=io.StringIO()
    writer=csv.DictWriter(stream,fieldnames=['subject','semester','marks','internal','attendance','assignments','feedback'])
    writer.writeheader()
    for record in AcademicRecord.query.filter_by(student_id=sid):
        row=record_json(record)
        # Prevent formula injection when the CSV is opened in spreadsheet software.
        writer.writerow({k:("'"+str(row[k]) if str(row[k]).startswith(('=','+','-','@','\t','\r')) else row[k]) for k in writer.fieldnames})
    return Response(stream.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=academic-records.csv'})

@students.get('/api/dashboard')
@login_required
def dashboard():
    ids=[s.id for s in visible_students().all()]
    records=AcademicRecord.query.filter(AcademicRecord.student_id.in_(ids)).all()
    marks=[r.marks for r in records]
    paths=LearningPath.query.filter_by(user_id=current_user.id).all()
    tasks=LearningTask.query.filter(LearningTask.path_id.in_([p.id for p in paths])).all()
    return {'students':len(ids),'average':round(sum(marks)/len(marks),1) if marks else 0,'records':[record_json(r) for r in records],
            'support':len({r.student_id for r in records if r.marks<50}), 'completed_tasks':sum(t.done for t in tasks),'total_tasks':len(tasks),
            'activities':[{'action':a.data['action'],'date':a.created_at.isoformat()} for a in ActivityLog.query.filter_by(user_id=current_user.id).order_by(ActivityLog.id.desc()).limit(12)],
            'notifications':[n.data for n in Notification.query.filter_by(user_id=current_user.id).order_by(Notification.id.desc()).limit(5)]}
