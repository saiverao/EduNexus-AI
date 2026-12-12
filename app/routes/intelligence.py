import json
import math
from flask import Blueprint, request, abort, send_file
from flask_login import current_user, login_required
from ..models import *
from ..utils import *
from ..services.intelligence import careers, predict, extract_resume, analyze_resume, evaluate_answer, gemini_admission, ROOT
from ..services.reports import pdf_report
from .. import limiter
from ml.preprocessing import FEATURES

intelligence=Blueprint('intelligence',__name__)
errors(intelligence)
RESULTS={'performance':PerformancePrediction,'resume':ResumeAnalysis,'careers':CareerRecommendation,'learning':LearningPath,'interviews':InterviewSession,'admissions':ChatHistory}

def save(model,data,action):
    row=model(user_id=current_user.id,data=data); db.session.add(row); audit(action); db.session.commit()
    return {'id':row.id,**data}

def owned(model,rid):
    row=db.get_or_404(model,rid)
    if row.user_id!=current_user.id: abort(403)
    return row

def courses_data():
    output=[]
    for c in Course.query.all():
        admission=Admission.query.filter_by(course_id=c.id).first()
        output.append({'id':c.id,'name':c.name,'college':c.college,'field':c.field,'minimum_marks':c.minimum_marks,'description':c.description,'sample':c.sample,'procedure':admission.procedure if admission else '', 'documents':admission.documents if admission else '', 'scholarship':admission.scholarship if admission else ''})
    return output

@intelligence.get('/api/courses')
@login_required
def list_courses():
    query=request.args.get('q','').lower(); field=request.args.get('field','').lower()
    return {'courses':[c for c in courses_data() if query in (c['name']+' '+c['description']+' '+c['college']).lower() and field in c['field'].lower()]}

@intelligence.post('/api/admissions')
@login_required
@limiter.limit('20 per minute')
def admission_chat():
    data=payload(); question=text(data,'question',2000,True); marks=number(data,'marks')
    interests=text(data,'interests',300).lower()
    catalog=courses_data(); eligible=[c for c in catalog if marks>=c['minimum_marks']]
    eligible.sort(key=lambda c:interests in (c['description']+' '+c['field']).lower(),reverse=True)
    answer='These are sample admission records, not official offers. Based on your marks, you meet the sample threshold for '+(', '.join(c['name'] for c in eligible) or 'none of the current sample courses')+'. '
    lower=question.lower()
    if 'scholar' in lower: answer+='Check the National Scholarship Portal and the institution website for verified criteria and deadlines. '
    elif 'document' in lower: answer+='Typical documents include identity proof, transcripts and a photograph. Confirm each institution’s official checklist. '
    else: answer+='Review the official prospectus, confirm prerequisites, complete the application, and follow the institution’s selection process. No official fees or deadlines are supplied here. '
    method='Rule-based guidance'
    if data.get('consent') is True:
        generated=gemini_admission(question,catalog)
        if generated: answer=generated; method='AI-generated with Gemini; verify against official sources'
        else: method='Rule-based guidance (external AI unavailable)'
    return save(ChatHistory,{'question':question,'answer':answer,'courses':eligible,'method':method},'Asked admission assistant')

@intelligence.post('/api/performance')
@login_required
def performance():
    data=payload(); features={k:number(data,k,0,12 if k=='study_hours' else 100) for k in FEATURES}
    return save(PerformancePrediction,predict(features),'Generated performance estimate')

@intelligence.get('/api/career-catalog')
@login_required
def catalog(): return {'careers':[{'id':c.id,'title':c.title,'skills':c.skills,'description':c.description,'resource':c.resource} for c in CareerProfile.query.order_by(CareerProfile.id)]}

@intelligence.post('/api/careers')
@login_required
def career_matches():
    data=payload(); profile={k:text(data,k,2000) for k in ['interests','skills','background','industry','goals','projects']}
    if not any(profile.values()): raise ValueError('Add at least one interest, skill or goal.')
    return save(CareerRecommendation,{'careers':careers(profile),'method':'Content-based TF-IDF similarity (60%) + explicit skill coverage (40%). Scores are ranking aids, not probabilities.'},'Explored career matches')

@intelligence.post('/api/resume')
@login_required
@limiter.limit('10 per minute')
def resume():
    upload=request.files.get('file')
    if not upload: raise ValueError('Choose a resume file.')
    job=text(request.form,'job',10000)
    if not job:
        career=CareerProfile.query.filter_by(title=text(request.form,'career',100)).first()
        job=career.title+' '+career.skills if career else ''
    if not job: raise ValueError('Select a target career or enter a job description.')
    result=analyze_resume(extract_resume(upload),job)
    return save(ResumeAnalysis,result,'Analyzed resume')

@intelligence.post('/api/learning')
@login_required
def learning():
    data=payload(); title=text(data,'career',100,True)
    career=CareerProfile.query.filter_by(title=title).first()
    if not career: raise ValueError('Choose a career from the catalog.')
    level=text(data,'level',30)
    if level not in ['beginner','intermediate','advanced']: raise ValueError('Choose a valid experience level.')
    hours=number(data,'hours',1,40); skills=text(data,'skills',2000)
    from ..services.intelligence import keywords
    required=career.skills.split(','); existing=keywords(skills,required)
    missing=[s for s in required if s not in existing]
    topics=missing or ['applied portfolio project','technical communication']
    hours_per_topic={'beginner':12,'intermediate':8,'advanced':5}[level]
    weeks=max(1,math.ceil(len(topics)*hours_per_topic/hours))
    tasks=[]
    for week in range(1,weeks+1):
        topic=topics[min(len(topics)-1,int((week-1)*len(topics)/weeks))]
        for day,verb in enumerate(['Read and take notes on','Practice examples in','Solve a small challenge in','Build a project feature using','Review and explain'],1): tasks.append({'week':week,'day':day,'title':f'{verb} {topic}'})
    row=LearningPath(user_id=current_user.id,data={'career':title,'level':level,'hours':hours,'weeks':weeks,'missing':missing,'resource':career.resource,'daily_hours':round(hours/5,1),'milestone':'Ship an applied project with a README, tests and a short demonstration.','method':'Rule-based schedule using skill gaps and available study time.'})
    db.session.add(row); db.session.flush()
    for task in tasks: db.session.add(LearningTask(path_id=row.id,**task))
    audit('Generated learning roadmap'); db.session.commit()
    return path_json(row)

def path_json(row): return {'id':row.id,**row.data,'tasks':[{'id':t.id,'title':t.title,'week':t.week,'day':t.day,'done':t.done} for t in LearningTask.query.filter_by(path_id=row.id).order_by(LearningTask.id)]}

@intelligence.put('/api/learning/tasks/<int:tid>')
@login_required
def task_update(tid):
    task=db.get_or_404(LearningTask,tid); owned(LearningPath,task.path_id)
    value=payload().get('done')
    if not isinstance(value,bool): raise ValueError('done must be boolean.')
    task.done=value; db.session.commit(); return {'done':task.done}

@intelligence.post('/api/interviews')
@login_required
def start_interview():
    data=payload(); career=text(data,'career',100,True); kind=text(data,'type',30); difficulty=text(data,'difficulty',30)
    bank=json.loads((ROOT/'datasets/interview_questions.json').read_text())
    questions=[q for q in bank if q['role']==career and q['type']==kind and q['difficulty']==difficulty]
    if not questions: raise ValueError('Choose a valid role, interview type and difficulty.')
    return save(InterviewSession,{'career':career,'type':kind,'difficulty':difficulty,'questions':questions},'Started interview practice')

@intelligence.post('/api/interviews/<int:rid>/answers')
@login_required
def answer_interview(rid):
    session=owned(InterviewSession,rid); data=payload()
    index=int(number(data,'index',0,len(session.data['questions'])-1)); answer=text(data,'answer',10000,True)
    evaluation=evaluate_answer(answer,session.data['questions'][index])
    row=InterviewAnswer.query.filter_by(session_id=rid,question_index=index).first() or InterviewAnswer(session_id=rid,question_index=index)
    row.answer=answer; row.evaluation=evaluation; db.session.add(row); audit('Practiced interview answer'); db.session.commit()
    return evaluation

@intelligence.get('/api/history/<module>')
@login_required
def history(module):
    if module not in RESULTS: abort(404)
    rows=RESULTS[module].query.filter_by(user_id=current_user.id).order_by(RESULTS[module].id.desc()).limit(20).all()
    output=[]
    for row in rows:
        data=path_json(row) if module=='learning' else {'id':row.id,**row.data}
        if module=='interviews':
            answers=InterviewAnswer.query.filter_by(session_id=row.id).all()
            data['answers']=[{'index':a.question_index,'answer':a.answer,**a.evaluation} for a in answers]
            data['score']=round(sum(a.evaluation['score'] for a in answers)/len(answers),1) if answers else 0
        output.append(data)
    return {'history':output}

@intelligence.delete('/api/history/<module>/<int:rid>')
@login_required
def delete_result(module,rid):
    if module not in RESULTS: abort(404)
    row=owned(RESULTS[module],rid)
    if module=='learning': LearningTask.query.filter_by(path_id=rid).delete()
    if module=='interviews': InterviewAnswer.query.filter_by(session_id=rid).delete()
    db.session.delete(row); db.session.commit(); return {'message':'Saved result deleted.'}

@intelligence.get('/api/reports/<module>/<int:rid>')
@login_required
def report(module,rid):
    if module=='academic':
        from .students import record_json
        student=student_access(rid)
        data={'student':student.user.name,'records':[record_json(r) for r in AcademicRecord.query.filter_by(student_id=rid)]}
    else:
        if module not in RESULTS: abort(404)
        row=owned(RESULTS[module],rid); data=path_json(row) if module=='learning' else row.data.copy()
        if module=='interviews':
            answers=InterviewAnswer.query.filter_by(session_id=rid).all()
            data['answers']=[{'question':row.data['questions'][a.question_index]['question'],'answer':a.answer,**a.evaluation} for a in answers]
            data['session_score']=round(sum(a.evaluation['score'] for a in answers)/len(answers),1) if answers else 0
    return send_file(pdf_report(module.title()+' Report',data),mimetype='application/pdf',as_attachment=True,download_name=f'edunexus-{module}.pdf')
