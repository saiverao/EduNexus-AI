import io
import json
import zipfile
import pytest
import pymupdf
from docx import Document
from app.models import db, User, AcademicRecord, StudentProfile, LearningTask
from app.services.intelligence import evaluate_answer, gemini_admission

RECORD={'subject':'Algorithms','semester':2,'marks':82,'internal':78,'attendance':90,'assignments':85,'feedback':'Good progress'}
FEATURES={'previous_marks':78,'attendance':90,'study_hours':3,'assignments':85,'internal':80,'prior_performance':75}

def test_public_pages(client):
    for path in ['/','/login','/register','/health']: assert client.get(path).status_code==200
    assert client.get('/dashboard').status_code==302
    assert client.get('/api/dashboard').status_code==401

def test_registration_does_not_escalate_role(client,app):
    r=client.post('/api/auth/register',json={'name':'New Student','email':'new@example.test','password':'new-password-123','role':'admin'})
    assert r.status_code==201
    with app.app_context(): assert User.query.filter_by(email='new@example.test').first().role=='student'
    assert client.get('/api/admin/users').status_code==403

@pytest.mark.parametrize('data',[{'name':'A','email':'invalid','password':'long-password'}, {'name':'A','email':'a@b.test','password':'short'}, {'name':'','email':'a@b.test','password':'long-password'}])
def test_registration_validation(client,data): assert client.post('/api/auth/register',json=data).status_code==400

def test_duplicate_registration(client):
    assert client.post('/api/auth/register',json={'name':'A','email':'student@example.test','password':'long-password'}).status_code==400

def test_login_logout(client,login):
    assert client.post('/api/auth/login',json={'email':'student@example.test','password':'wrong'}).status_code==401
    assert login().status_code==200
    assert client.get('/api/profile').json['profile']['student_code']=='TEST-1'
    assert client.post('/api/auth/logout').status_code==200
    assert client.get('/api/profile').status_code==401

@pytest.mark.parametrize('role,expected',[('student',1),('teacher',1),('admin',2),('unassigned',0)])
def test_student_scope(client,login,role,expected):
    login(role); assert len(client.get('/api/students').json['students'])==expected

@pytest.mark.parametrize('role,expected',[('student',200),('teacher',200),('admin',200),('other',403),('unassigned',403)])
def test_record_authorization(client,login,role,expected):
    login(role); assert client.get('/api/students/1/records').status_code==expected

def test_academic_crud(client,login):
    login(); r=client.post('/api/students/1/records',json=RECORD); assert r.status_code==201
    rid=r.json['id']; assert client.put('/api/records/'+str(rid),json=RECORD|{'marks':91}).json['marks']==91
    assert client.get('/api/students/1/records').json['records'][0]['marks']==91
    assert client.delete('/api/records/'+str(rid)).status_code==200
    assert client.get('/api/students/1/records').json['records']==[]

@pytest.mark.parametrize('key,value',[('previous_marks',101),('attendance',-1),('study_hours','NaN'),('assignments','infinity')])
def test_prediction_validation(client,login,key,value):
    login(); assert client.post('/api/performance',json=FEATURES|{key:value}).status_code==400

def test_csv_atomic_import_and_export(client,login):
    login(); header='subject,semester,marks,internal,attendance,assignments,feedback\n'
    bad=header+'Math,1,90,80,90,80,Good\nPhysics,1,101,80,90,80,Bad\n'
    assert client.post('/api/students/1/import',data={'file':(io.BytesIO(bad.encode()),'records.csv')}).status_code==400
    assert client.get('/api/students/1/records').json['records']==[]
    good=header+'=SUM(A1),1,90,80,90,80,Good\n'
    assert client.post('/api/students/1/import',data={'file':(io.BytesIO(good.encode()),'records.csv')}).status_code==200
    assert "'=SUM(A1)" in client.get('/api/students/1/export').text

def test_prediction_model_report_and_privacy(client,login):
    login(); r=client.post('/api/performance',json=FEATURES); assert r.status_code==200
    assert 0<=r.json['marks']<=100 and r.json['model']=='Linear Regression'
    rid=r.json['id']; report=client.get(f'/api/reports/performance/{rid}'); assert report.data.startswith(b'%PDF')
    login('other'); assert client.get(f'/api/reports/performance/{rid}').status_code==403
    assert client.delete(f'/api/history/performance/{rid}').status_code==403

def test_admission_sample_and_history(client,login,monkeypatch):
    monkeypatch.delenv('GEMINI_API_KEY',raising=False); login()
    r=client.post('/api/admissions',json={'question':'Scholarship documents?','marks':70,'interests':'data','consent':True})
    assert r.status_code==200 and 'sample' in r.json['answer']
    assert len(r.json['courses'])==4 and 'unavailable' in r.json['method']
    assert len(client.get('/api/history/admissions').json['history'])==1
    assert len(client.get('/api/courses?field=data').json['courses'])==1

def resume_docx():
    doc=Document(); doc.add_paragraph('Alex Example alex@example.test'); doc.add_paragraph('Education: Bachelor of Computer Science'); doc.add_paragraph('Skills: Python SQL communication'); doc.add_paragraph('Experience: software intern'); doc.add_paragraph('Projects: student analytics dashboard'); stream=io.BytesIO(); doc.save(stream); stream.seek(0); return stream

@pytest.mark.parametrize('file_type',['docx','pdf'])
def test_resume_upload_download_delete(client,login,file_type):
    login()
    if file_type=='docx': stream=resume_docx()
    else:
        doc=pymupdf.open(); page=doc.new_page(); page.insert_text((50,50),'Alex alex@example.test\nEducation Bachelor\nSkills Python SQL\nExperience intern\nProjects analytics'); stream=io.BytesIO(doc.tobytes()); doc.close()
    r=client.post('/api/resume',data={'file':(stream,'resume.'+file_type),'career':'Data Scientist'})
    assert r.status_code==200; assert 'python' in r.json['skills']; assert 0<=r.json['score']<=100
    rid=r.json['id']; assert client.get(f'/api/reports/resume/{rid}').data.startswith(b'%PDF')
    assert client.delete(f'/api/history/resume/{rid}').status_code==200
    assert client.get('/api/history/resume').json['history']==[]

@pytest.mark.parametrize('name,content',[('resume.exe',b'bad'),('resume.pdf',b'bad'),('resume.docx',b'bad')])
def test_invalid_resume(client,login,name,content):
    login(); assert client.post('/api/resume',data={'file':(io.BytesIO(content),name),'career':'Data Scientist'}).status_code==400

def test_upload_limit(client,login):
    login(); assert client.post('/api/resume',data={'file':(io.BytesIO(b'a'*(5*1024*1024+1)),'resume.pdf'),'career':'Data Scientist'}).status_code==413

def test_career_ranking_save(client,login):
    login(); r=client.post('/api/careers',json={'skills':'python,statistics,sql,machine learning','interests':'Data Scientist'})
    assert r.status_code==200; careers=r.json['careers']; assert len(careers)==5
    assert careers[0]['title']=='Data Scientist' and careers[0]['score']>=careers[1]['score']
    assert client.put('/api/students/1',json={'preferred_career':careers[0]['title']}).status_code==200
    assert client.get('/api/profile').json['profile']['preferred_career']=='Data Scientist'

def test_learning_progress_ownership_and_regeneration(client,login):
    login(); data={'career':'Software Developer','skills':'python','level':'beginner','hours':8}
    r=client.post('/api/learning',json=data); assert r.status_code==200
    tid=r.json['tasks'][0]['id']; assert client.put(f'/api/learning/tasks/{tid}',json={'done':True}).json['done']
    assert client.put(f'/api/learning/tasks/{tid}',json={'done':'yes'}).status_code==400
    second=client.post('/api/learning',json=data); assert second.json['id']!=r.json['id']
    assert len(client.get('/api/history/learning').json['history'])==2
    login('other'); assert client.put(f'/api/learning/tasks/{tid}',json={'done':False}).status_code==403

def test_interview_score_history_retry(client,login):
    login(); data={'career':'Software Developer','type':'HR','difficulty':'beginner'}
    r=client.post('/api/interviews',json=data); assert r.status_code==200
    rid=r.json['id']; response=client.post(f'/api/interviews/{rid}/answers',json={'index':0,'answer':'In this situation my task was to fix a team issue. My action was to test the approach and measure the result.'})
    assert response.status_code==200 and response.json['score']>0
    assert client.post(f'/api/interviews/{rid}/answers',json={'index':9,'answer':'wrong'}).status_code==400
    assert client.get('/api/history/interviews').json['history'][0]['score']>0
    assert client.get(f'/api/reports/interviews/{rid}').data.startswith(b'%PDF')
    assert client.post('/api/interviews',json=data).json['id']!=rid

def test_admin_account_lifecycle(client,login):
    login('admin'); r=client.post('/api/admin/users',json={'name':'New Teacher','email':'newteacher@example.test','password':'test-password-123','role':'teacher'})
    assert r.status_code==201; uid=r.json['id']
    assert client.put('/api/students/1',json={'teacher_id':uid}).status_code==200
    assert client.put(f'/api/admin/users/{uid}',json={'active':False}).status_code==200
    assert client.post('/api/auth/login',json={'email':'newteacher@example.test','password':'test-password-123'}).status_code==401
    assert client.delete(f'/api/admin/users/{uid}').status_code==200
    assert client.put('/api/admin/users/3',json={'active':False}).status_code==400

def test_admin_course_crud(client,login):
    login('admin'); data={'name':'Test course','college':'Example college','field':'data','minimum_marks':50,'description':'Demo','procedure':'Check official site','documents':'Verify checklist','scholarship':'Verify provider'}
    r=client.post('/api/admin/courses',json=data); assert r.status_code==200
    cid=r.json['id']; assert client.put(f'/api/admin/courses/{cid}',json=data|{'name':'Edited course'}).status_code==200
    assert client.delete(f'/api/admin/courses/{cid}').status_code==200

def test_delete_account_removes_private_dependencies(client,login,app):
    login(); client.post('/api/students/1/records',json=RECORD); client.post('/api/learning',json={'career':'Data Scientist','level':'beginner','hours':5,'skills':''}); client.post('/api/interviews',json={'career':'Data Scientist','type':'HR','difficulty':'beginner'})
    assert client.delete('/api/profile',json={'password':'wrong'}).status_code==403
    assert client.delete('/api/profile',json={'password':'test-password-123'}).status_code==200
    with app.app_context():
        assert db.session.get(User,1) is None and AcademicRecord.query.count()==0 and LearningTask.query.count()==0
    assert client.get('/api/profile').status_code==401

def test_csrf_and_security_headers(app):
    app.config['WTF_CSRF_ENABLED']=True; client=app.test_client()
    assert client.post('/api/auth/login',json={}).status_code==400
    response=client.get('/login'); assert "default-src 'self'" in response.headers['Content-Security-Policy']; assert response.headers['X-Frame-Options']=='DENY'

def test_gemini_timeout_fallback(monkeypatch):
    import requests
    monkeypatch.setenv('GEMINI_API_KEY','test-key')
    def timeout(*a,**kw): raise requests.Timeout()
    monkeypatch.setattr(requests,'post',timeout)
    assert gemini_admission('Question?',[]) is None

def test_gemini_success_contract(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY','test-key')
    class Response:
        def raise_for_status(self): pass
        def json(self): return {'candidates':[{'content':{'parts':[{'text':'Sample guidance'}]}}]}
    monkeypatch.setattr('requests.post',lambda *a,**kw:Response())
    assert gemini_admission('Question?',[])=='Sample guidance'

def test_production_requires_strong_secret(monkeypatch):
    from app import create_app
    monkeypatch.setenv('APP_ENV','production'); monkeypatch.setenv('SECRET_KEY','short')
    with pytest.raises(RuntimeError): create_app()

def test_json_shape_validation(client,login):
    login(); assert client.post('/api/performance',json=['wrong']).status_code==400

def test_admin_learning_resource_validation(client,login):
    login('admin')
    data={'skills':'python,sql','description':'Learn data skills','resource':'https://docs.python.org/3/tutorial/'}
    assert client.put('/api/admin/careers/1',json=data).status_code==200
    assert client.get('/api/career-catalog').json['careers'][0]['resource']==data['resource']
    assert client.put('/api/admin/careers/1',json=data|{'resource':'javascript:alert(1)'}).status_code==400
    assert client.get('/api/career-catalog').json['careers'][0]['resource']==data['resource']

def test_auth_form_fallback_uses_post(client):
    assert b'<form method="post"' in client.get('/login').data
    assert b'<form method="post"' in client.get('/register').data
