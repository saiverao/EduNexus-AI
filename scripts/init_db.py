import json
from pathlib import Path
from app import create_app
from app.models import db, CareerProfile, Course, Admission
from scripts.catalog import CAREERS, COURSES, question_bank

def initialize():
    db.create_all()
    if not CareerProfile.query.first():
        for title,skills,description,resource in CAREERS: db.session.add(CareerProfile(title=title,skills=skills,description=description,resource=resource))
    if not Course.query.first():
        for name,college,field,marks,description in COURSES:
            course=Course(name=name,college=college,field=field,minimum_marks=marks,description=description,sample=True)
            db.session.add(course); db.session.flush()
            db.session.add(Admission(course_id=course.id,procedure='Sample process: check the official prospectus, complete the application, submit documents, and follow institutional selection instructions.',documents='Identity document, academic transcripts, photograph, and category certificate if applicable. Confirm the official checklist.',scholarship='Explore the National Scholarship Portal or the institution website. Eligibility, amounts and deadlines must be verified with the provider.'))
    db.session.commit()

def write_catalogs():
    root=Path(__file__).resolve().parents[1]/'datasets'; root.mkdir(exist_ok=True)
    catalogs={'careers':[dict(zip(['title','skills','description','resource'],c)) for c in CAREERS], 'admissions':[dict(zip(['name','college','field','minimum_marks','description'],c))|{'sample':True} for c in COURSES], 'interview_questions':question_bank(), 'learning_resources':[{'career':c[0],'url':c[3]} for c in CAREERS], 'resume_keywords':sorted(set(','.join(c[1] for c in CAREERS).split(',')))}
    for name,content in catalogs.items(): (root/f'{name}.json').write_text(json.dumps(content,indent=2),encoding='utf-8')

if __name__=='__main__':
    with create_app().app_context(): initialize()
    write_catalogs()
    print('Schema and sample catalogs initialized. No default accounts created.')
