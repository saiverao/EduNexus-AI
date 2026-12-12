"""Generate editable report, diagrams, testing evidence and a paginated academic PDF."""
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from html import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle
from reportlab.pdfgen import canvas
import pymupdf

ROOT=Path(__file__).resolve().parents[1]; DOCS=ROOT/'docs'; DIAGRAMS=DOCS/'diagrams'
NAVY='#172841'; INDIGO='#5555df'; CYAN='#27aabb'; MUTED='#607089'; LIGHT='#eff2fa'

def diagrams():
    DIAGRAMS.mkdir(exist_ok=True,parents=True)
    configs={
      'system-architecture':('Three-tier system architecture',[
        (45,235,190,110,'PRESENTATION',['HTML / CSS / JavaScript','Responsive role workspaces','Chart.js + accessible forms']),
        (305,235,190,110,'APPLICATION',['Flask Blueprints / REST','Login + RBAC + CSRF','Validation + rate limiting']),
        (565,235,190,110,'DATA & INTELLIGENCE',['SQLite / SQLAlchemy','Scikit-learn + Joblib','TF-IDF + rules + PDF reports']),
        (305,55,190,100,'OPTIONAL EXTERNAL AI',['Gemini admission guidance','Explicit question consent','15-second timeout + fallback'])],[(235,290,305,290),(495,290,565,290),(400,235,400,155)],'Browser sends authenticated requests. The server owns authorization, data and intelligence. No secrets enter client code.'),
      'database-er':('Database relationships and ownership',[
        (20,320,220,90,'USER',['PK id; unique email; role','Password hash; active; timestamp']),
        (290,320,220,90,'STUDENT / TEACHER PROFILE',['FK user_id; student_code','FK teacher_id -> User']),
        (560,320,220,90,'ACADEMIC RECORD',['FK student_id; subject; marks','Attendance / Assignment -> record_id']),
        (20,175,220,100,'PRIVATE RESULTS',['FK user_id -> User','Resume / Prediction / Recommendation','Chat / Notification / Activity log']),
        (290,175,220,100,'LEARNING PATH',['FK user_id -> User','LearningTask FK path_id','week; day; done']),
        (560,175,220,100,'INTERVIEW SESSION',['FK user_id -> User','InterviewAnswer FK session_id','unique session + question_index']),
        (20,35,220,90,'COURSE -> ADMISSION',['Admission FK course_id','Sample flag; threshold; checklist']),
        (290,35,220,90,'CAREER PROFILE',['Unique title; skills; description','Curated learning resource URL']),
        (560,35,220,90,'STUDENT SKILL',['FK student_id -> StudentProfile','Normalized skill name'])],[(240,365,290,365),(510,365,560,365),(130,320,130,275),(400,320,400,275),(670,320,670,275),(780,320,780,125)],'All entities have primary keys and timestamps. Owned result tables use User foreign keys. Arrows summarize logical relationships; full schema is in app/models.py.'),
      'use-cases':('User roles and primary use cases',[
        (35,260,220,130,'STUDENT',['Manage profile and own records','Explore all seven modules','Save progress; download reports','Delete own private data']),
        (290,260,220,130,'TEACHER / COUNSELLOR',['View assigned students','Edit academic records','Provide feedback','Identify support needs']),
        (545,260,220,130,'ADMINISTRATOR',['Manage accounts + assignments','Manage courses and career catalog','Review platform academic analytics','Review application activity']),
        (290,65,220,110,'SERVER AUTHORIZATION',['Flask-Login session identity','Role checks + ownership checks','No public role escalation'])],[(145,260,350,175),(400,260,400,175),(655,260,450,175)],'Backend scope: students see themselves, teachers see assigned students, administrators manage the institution. Private AI histories remain owner-only.'),
      'application-workflow':('Application workflow',[
        (35,270,150,100,'01 / ENTER',['Register or sign in','Secure session']),
        (225,270,150,100,'02 / CONTEXT',['Update profile','Academic records']),
        (415,270,150,100,'03 / EXPLORE',['Admission + careers','Performance + resume']),
        (605,270,150,100,'04 / PRACTICE',['Learning roadmap','Interview session']),
        (225,70,150,100,'06 / REFLECT',['Analytics + feedback','Revise your plan']),
        (415,70,150,100,'05 / SAVE',['Private history','Progress + PDF export'])],[(185,320,225,320),(375,320,415,320),(565,320,605,320),(680,270,490,170),(415,120,375,120),(300,170,300,270)],'Every mutation passes CSRF, input validation and authorization before a transaction commits. Errors are surfaced with actionable feedback.')}
    for name,(title,boxes,arrows,caption) in configs.items():
        path=DIAGRAMS/(name+'.pdf'); c=canvas.Canvas(str(path),pagesize=(800,480))
        c.setFillColor(colors.HexColor(NAVY)); c.setFont('Helvetica-Bold',22); c.drawString(25,445,title)
        for x,y,w,h,label,lines in boxes:
            c.setFillColor(colors.HexColor(LIGHT));c.setStrokeColor(colors.HexColor('#d9e0ef'));c.roundRect(x,y,w,h,10,fill=1,stroke=1)
            c.setFillColor(colors.HexColor(INDIGO));c.setFont('Helvetica-Bold',10);c.drawString(x+13,y+h-23,label)
            c.setFillColor(colors.HexColor(NAVY));c.setFont('Helvetica',9)
            for i,line in enumerate(lines):c.drawString(x+13,y+h-43-i*15,line)
        c.setStrokeColor(colors.HexColor(CYAN));c.setLineWidth(1.7)
        for x1,y1,x2,y2 in arrows:
            c.line(x1,y1,x2,y2);angle=math.atan2(y2-y1,x2-x1)
            for sign in [-1,1]:c.line(x2,y2,x2-8*math.cos(angle+sign*.45),y2-8*math.sin(angle+sign*.45))
        c.setFont('Helvetica',8);c.setFillColor(colors.HexColor(MUTED))
        # Captions appear in the report to avoid diagram overlap.
        c.showPage();c.save()
        with pymupdf.open(path) as pdf: pdf[0].get_pixmap(matrix=pymupdf.Matrix(1.8,1.8)).save(DIAGRAMS/(name+'.png'))
    (DIAGRAMS/'README.md').write_text('# Architecture diagrams\n\nGenerated from the implemented architecture by `python -m scripts.build_docs`. PNG previews and vector PDF originals are included. Database relationships are summarized; authoritative field-level schema: `app/models.py`.\n',encoding='utf-8')

def build():
    diagrams()
    metrics=json.loads((ROOT/'ml/trained_models/metrics.json').read_text())
    tests=ET.parse(DOCS/'test-results.xml').getroot()
    cases=tests.findall('.//testcase'); failures=sum(1 for c in cases if c.find('failure') is not None or c.find('error') is not None)
    browser=json.loads((DOCS/'browser-results.json').read_text())
    assert failures==0 and not browser['console_errors']
    testing='# Testing report\n\nExecuted December 12, 2026. Python 3.14, Windows, Microsoft Edge via Playwright.\n\n'
    testing+=f'Backend/API: **{len(cases)} passed, {failures} failed**. Browser: **{len(browser["checks"])} workflow checks passed**; no browser console or uncaught JavaScript errors.\n\n'
    testing+='| Test case | Expected | Actual | Status |\n|---|---|---|---|\n'
    for c in cases: testing+=f'| {c.attrib["name"]} | Assertions in tests/test_application.py hold | Assertions passed | PASS |\n'
    for c in browser['checks']:testing+=f'| {c["test"]} | {c["expected"]} | {c["actual"]} | {c["status"]} |\n'
    testing+='\n## Bugs found and resolved\n\n- Resume scoring attempted to convert a one-dimensional NumPy result into a scalar. Indexing the exact cosine-similarity cell fixed PDF and DOCX analysis.\n- A missing closing expression in the administrator UI prevented the JavaScript bundle from parsing. Syntax checking and the full browser suite verify the correction.\n- Login forms now use POST as their fallback method so credentials are not placed in a URL if JavaScript fails. Development passwords were rotated after diagnosis.\n- Invalid non-object JSON now returns a validation error rather than producing an internal server error.\n- An initial prediction validation test used an irrelevant key; it was corrected to exercise previous_marks. This was a test defect, not a model failure.\n\n## Scope and limits\n\nTests cover all seven modules, role and object access, CSRF, file parsing and size limits, CSV atomicity and formula escaping, private PDF downloads, deletion, model inference, optional-AI timeout fallback, responsive widths 390/768/1440, and browser errors. Gemini live credentials, real student data, independent accessibility audits, load testing and Docker execution are not asserted. Browser registration page rendering and API registration behavior are covered separately.\n'
    (DOCS/'TESTING.md').write_text(testing,encoding='utf-8')
    selected=metrics['test'][metrics['selected_model']]
    sections=[
    ('01. Project Overview',[
      'EduNexus AI is a unified education and career intelligence workspace for students, teachers/counsellors and administrators. It connects academic records, course discovery, performance estimates, resume feedback, career exploration, learning plans and interview practice.',
      'The objective is to replace fragmented tools with a clear, traceable journey from student context to practical next steps. Students retain private module histories and downloadable reports. Teachers support assigned students; administrators maintain accounts and institutional demonstration catalogs.',
      'Expected impact is improved organization and more informed guidance conversations. No measured educational outcome or employment improvement is claimed. The current deliverable is a functional hackathon demonstration with clearly identified synthetic and sample data.']),
    ('02. Problem Statement',[
      'The official brief asks for an AI-Powered Education & Career Intelligence Platform combining seven mandatory modules: AI Admission Assistant, Smart Student Management, Student Performance Prediction, AI Resume Analyzer, Career Recommendation Engine, Personalized Learning Path Generator and AI Interview Preparation Assistant.',
      'Students often maintain academic records, course information, resumes and learning plans across disconnected systems. Career options may be difficult to translate into daily learning actions. Teachers need a scoped view of records and feedback, while institutions need account and catalog administration.',
      'The central technical challenge is to provide useful, explainable functionality without requiring a paid API, while protecting private information and avoiding misleading claims about admissions, model accuracy or ATS scores.']),
    ('03. Proposed Solution',[
      'Admission Assistant: searchable sample courses, qualification thresholds, procedural guidance, document checklists, scholarship pointers, FAQs and saved chat history. Optional Gemini support requires explicit consent and has a local fallback.',
      'Student Management: generated student IDs, profiles, course/semester details, subject records, attendance, assignment completion, feedback, CRUD, search/sort, scoped teacher access, CSV import/export and academic PDF reports.',
      'Performance Prediction: a saved Scikit-learn pipeline predicts estimated marks from six inputs, displays charts and support suggestions, and exposes the model evaluation and synthetic-data limitation.',
      'Resume Analyzer: PDF/DOCX parsing, section extraction, keyword skill detection, target-role/job-description comparison, TF-IDF similarity, transparent readiness score, improvement guidance, saved reports and deletion.',
      'Career Recommendation: top five results from fourteen career profiles, combining text similarity and skill coverage. Each result shows reasons, existing/missing skills, learning resources, a development roadmap and a save preference action.',
      'Learning Path Generator: beginner/intermediate/advanced schedules based on current skills and weekly hours, five daily tasks per week, curated resources, project milestones, persistent checkboxes, regeneration and PDF export.',
      'Interview Assistant: role/type/difficulty selection, typed answers, a transparent four-part rubric, suggested answer structures, improvement areas, session averages, private history, retries and final PDF reports.']),
    ('04. System Architecture',[
      'The presentation tier uses server-rendered Jinja templates with HTML5, CSS3 and JavaScript. Shared forms call authenticated REST endpoints. Chart.js is bundled locally so charts do not depend on a runtime CDN.',
      'The application tier uses Flask Blueprints for authentication, pages, student records, intelligence and administration. Services isolate document parsing, recommendation logic, prediction and PDF generation. Server checks enforce roles and object ownership, independent of visible navigation.',
      'The data tier uses SQLite through SQLAlchemy with primary keys, foreign keys, timestamps, uniqueness constraints and numeric checks. Foreign-key enforcement is enabled. Private results are stored in dedicated user-owned tables. Learning tasks and interview answers reference their parent sessions.',
      'Request flow: browser input -> CSRF/authentication -> scoped authorization -> validation -> service/model -> database transaction -> JSON response -> escaped interface rendering. Uploaded resumes are processed in memory and discarded. Only derived analysis is retained.']),
    ('05. Technologies and Tools Used',[
      'Frontend: HTML5, CSS3, JavaScript, Jinja2 templates and Chart.js 4.4.8. The visual system uses navy, white, indigo and cyan; responsive grids, labeled forms, keyboard focus, a mobile sidebar, dark/light themes, empty states, loading messages and status notifications.',
      'Backend and storage: Python 3.14, Flask, Flask-SQLAlchemy, SQLite, Flask-Login, Werkzeug password hashing, Flask-WTF CSRF and Flask-Limiter. Waitress provides the production WSGI server.',
      'Intelligence and processing: Scikit-learn, Pandas, NumPy, Joblib, PyMuPDF, python-docx and Requests for optional Gemini. ReportLab generates personal reports and this project report.',
      'Quality and delivery: Pytest for unit/API/integration/security checks, Playwright with Microsoft Edge for real workflows and screenshots, Git/GitHub for version control, Render configuration for hosting, and a Dockerfile for optional container deployment. Exact installed versions are captured in requirements-lock.txt.']),
    ('06. Implementation Methodology',[
      'The existing workspace and Git configuration were inspected first. The workspace was empty and the specified GitHub repository was cloned without overwriting files. Implementation followed database/authentication, student/admission workflows, prediction training, resume/career services, learning/interview tools, responsive UI, security testing, screenshots, documentation and deployment preparation.',
      'Database initialization is idempotent and creates schema plus sample catalogs. Development seeding is separate, forbidden in production, and generates unique passwords stored in ignored instance/dev-accounts.json. Public registration cannot choose an elevated role. Production administration uses a hidden-password interactive bootstrap script.',
      'Security includes hashed passwords, session rotation at login, backend RBAC, owner checks, CSRF, finite numeric validation, escaped dynamic HTML, a restrictive content policy, upload size/type/content checks, ZIP expansion limits, CSV formula escaping and transactional imports. Account deletion removes dependent private rows.',
      f'Executed validation: {len(cases)} backend/API tests and {len(browser["checks"])} browser workflow checks passed. Real screenshots were captured after starting the application. Tests found and resolved a NumPy conversion defect and a JavaScript parsing defect. Full details and raw evidence are in docs/TESTING.md, test-results.xml and browser-results.json.',
      'Deployment uses a Python web service, not GitHub Pages. Render free hosting is a demonstration because its local filesystem is ephemeral. Production debug is disabled, secure cookies are enabled under production mode, and a long environment secret is mandatory. Deployment verification is recorded separately in docs/DEPLOYMENT_STATUS.md when available.']),
    ('07. AI/ML Model Details',[
      'Six input features are previous examination marks, attendance percentage, daily study hours, assignment completion, internal marks and earlier academic performance. The final examination mark is the target and is never included as an input. Duplicate rows and missing targets are removed; a training-only median imputer handles missing feature values.',
      'The 1,600-row synthetic dataset is split deterministically into 960 training, 320 validation and 320 test examples. Linear Regression, Random Forest (120 trees, maximum depth 12) and Decision Tree (maximum depth 8, minimum leaf size 8) are compared. Seed 42 controls generation and splits.',
      f'Model selection uses the lowest validation RMSE. {metrics["selected_model"]} was selected and refitted on training plus validation data. The untouched test set produced MAE {selected["MAE"]}, RMSE {selected["RMSE"]} and R-squared {selected["R2"]}. These are measured results from the saved pipeline, not fabricated accuracy claims.',
      'The generator is predominantly linear, which favors the selected algorithm. Synthetic holdout performance cannot establish usefulness for real student populations, fairness or causality. Input charts explain observed values, not causal feature effects. Model outputs are educational estimates and must never be the sole basis for academic decisions.',
      'Career matching uses 60% TF-IDF cosine similarity and 40% explicit required-skill coverage. Resume readiness uses 40% section completeness, 40% job-keyword coverage and 20% TF-IDF similarity. This is not an actual commercial ATS score. Learning schedules and interview feedback are rule-based; answer keywords and length cannot verify technical truth.']),
    ('08. Dataset Information',[
      'All included data is original demonstration material under the repository MIT license. No real student records or uploaded resumes are committed. Source scripts reproduce the synthetic benchmark and catalogs. Full provenance and field documentation are in datasets/README.md.',
      'Student performance: 1,600 synthetic records and seven columns, including the target. Sixteen feature values per input column are intentionally missing. Final marks are a weighted feature combination plus Gaussian noise, clipped to 0-100. The imputation pipeline is fitted without access to the test data.',
      'Career profiles: 14 original examples spanning AI, machine learning, analytics, software, cloud, security, robotics, mechanical design, UX, business, product and marketing. Admission catalog: four fictional institutions/courses with clearly marked sample thresholds and generic procedures.',
      'Interview bank: 168 original template questions across fourteen roles, three difficulty settings and two interview types. Learning resources: fourteen links to established educational sites and official documentation. Resume vocabulary: 29 unique skills derived from career profiles.',
      'The catalogs are small and editorial. They do not guarantee eligibility, admission, funding, employability or skill completeness. No official deadlines, fees or scholarship qualifications are invented. External linked content retains its original license and is not redistributed.']),
    ('09. API Integrations',[
      'Internal APIs cover authentication, scoped student CRUD, academic CSV operations, admission assistance, prediction, resume uploads, career ranking, learning paths/tasks, interview sessions/answers, dashboard analytics, history deletion and private PDF exports. docs/API.md documents paths, methods, payloads, response semantics and access rules.',
      'Example prediction POST /api/performance: previous_marks=78, attendance=90, study_hours=3, assignments=85, internal=80, prior_performance=75. The response contains an owned result ID, estimated marks, support recommendations, input factors, model name, evaluation, method and limitations.',
      'Optional Gemini integration uses server-side environment credentials and the generateContent endpoint with a 15-second timeout. Only an admission question and the sample catalog are transmitted after explicit consent. Missing keys or external failures return local guidance. Academic records and resume contents are not transmitted.',
      'Login and registration are rate-limited to ten requests per minute per remote address; resume uploads ten, admissions twenty, and a global ceiling of three hundred. The single-process in-memory limiter must be replaced with shared storage for a scaled deployment. Live Gemini availability is not asserted; controlled success/failure contracts are tested.']),
    ('10. Screenshots of the Application',[
      'The following images are actual Microsoft Edge screenshots captured through Playwright from the running local Flask/Waitress application. They show synthetic development accounts and demonstration data, not real students. No conceptual mockups or AI-generated screenshots are used.',
      'Coverage includes the landing page, authentication, all three role dashboards, all seven modules, progress analytics, mobile layout and dark mode. Original full-resolution PNG files are included in docs/screenshots for detailed inspection.']),
    ('11. Challenges Faced',[
      'Workspace permissions initially blocked Git metadata creation and package downloads. Explicit scoped execution allowed cloning the authorized repository and installing dependencies without modifying unrelated files. Headless Edge also required execution outside the restricted sandbox; the local WSGI server was moved into the same reachable context.',
      'The installed NumPy version rejects implicit conversion of a one-element array to a float. Resume TF-IDF scoring originally indexed only one dimension of the similarity matrix. Indexing [0,0] fixed both PDF and DOCX flows, and regression tests passed.',
      'A nested administrator template expression caused the browser script to fail parsing. Node syntax checking identified the problem; the expression was corrected and real browser workflows were rerun. Login fallback forms were changed to POST, and development credentials used during diagnosis were rotated.',
      'A cleanly passing API suite was not enough to establish that browser controls worked. The browser suite therefore exercises actual forms, uploads, downloads, task persistence, retries, role dashboards, themes and responsive navigation. Raw results are retained instead of substituting unexecuted test claims.',
      'Free Python hosting cannot provide durable local SQLite storage on Render. The deployment configuration makes this limitation explicit and displays a demo banner. Paid storage is not provisioned without separate authorization.']),
    ('12. Future Enhancements',[
      'Validate advanced predictive models using consented, representative institutional datasets with fairness checks, calibration and uncertainty estimates. Extend recommendations with reviewed job-market data and richer skill taxonomies.',
      'Add multilingual English/Hindi interfaces, a mobile application, university integrations, verified admission feeds and real-time job recommendations. Expand role-specific technical interview banks and introduce evidence-based answer evaluation with educator review.',
      'Add email verification, password recovery, institutional single sign-on, immutable verified grade workflows, schema migrations, scheduled reminders, accessible voice input, shared rate limiting and audited data retention. Improve granular consent and export controls.',
      'For institutional scale, move to managed persistent infrastructure, automated backups and restore drills, continuous deployment, observability, background job processing, load testing and a full accessibility audit. These are future improvements, not claims about the delivered demonstration.'])]
    markdown='# EduNexus AI - Project Report\n\nEducation & Career Intelligence Platform\n\nHackathon submission | December 12, 2026\n\n'
    for title,paras in sections: markdown+='## '+title+'\n\n'+'\n\n'.join(paras)+'\n\n'
    markdown+='## Evaluation evidence\n\n| Model | Validation RMSE | Test MAE | Test RMSE | Test R2 |\n|---|---:|---:|---:|---:|\n'
    for name,result in metrics['test'].items():markdown+=f'| {name} | {metrics["validation"][name]["RMSE"]} | {result["MAE"]} | {result["RMSE"]} | {result["R2"]} |\n'
    markdown+='\n## Figures\n\n'+''.join(f'![{p.stem}](diagrams/{p.name})\n\n' for p in DIAGRAMS.glob('*.png'))+''.join(f'![{p.stem}](screenshots/{p.name})\n\n' for p in sorted((DOCS/'screenshots').glob('*.png')))
    (DOCS/'PROJECT_REPORT.md').write_text(markdown.rstrip()+'\n',encoding='utf-8')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ReportTitle',fontName='Helvetica-Bold',fontSize=34,leading=40,textColor=colors.HexColor(NAVY),spaceAfter=22))
    styles.add(ParagraphStyle(name='ReportHeading',fontName='Helvetica-Bold',fontSize=22,leading=28,textColor=colors.HexColor(NAVY),spaceAfter=20))
    styles.add(ParagraphStyle(name='ReportBody',fontName='Helvetica',fontSize=11,leading=17,textColor=colors.HexColor('#34445e'),spaceAfter=14))
    styles.add(ParagraphStyle(name='ReportSmall',fontName='Helvetica',fontSize=9,leading=13,textColor=colors.HexColor(MUTED),spaceAfter=10))
    width,height=landscape(A4); story=[]; page_map={}; current_page=1
    def para(t,style='ReportBody'): return Paragraph(escape(t),styles[style])
    story += [Spacer(1,58),para('EDUNEXUS AI','ReportTitle'),para('AI-Powered Education & Career Intelligence Platform','ReportHeading'),para('A connected journey from academic understanding to career direction.'),Spacer(1,35),para('HACKATHON PROJECT REPORT | DECEMBER 12, 2026'),para('Prepared for technical review and demonstration. Seven integrated modules, transparent intelligence methods, reproducible evaluation and actual application evidence.'),Spacer(1,28),para('Repository: https://github.com/saiverao/EduNexus-AI','ReportSmall'),para('Data classification: fictional development profiles, synthetic training data and sample admission catalogs.','ReportSmall'),PageBreak()]
    # Fixed one-page sections and explicit figure pages make the table of contents stable.
    screenshot_paths=sorted((DOCS/'screenshots').glob('*.png'))
    next_page=3
    for title,paras in sections:
        page_map[title]=next_page; next_page+=1
        if title.startswith('04.'):next_page+=4
        if title.startswith('07.'):next_page+=1
        if title.startswith('10.'):next_page+=len(screenshot_paths)
    story+=[para('Contents','ReportHeading')]
    rows=[[para(title,'ReportSmall'),str(page_map[title])] for title,_ in sections]
    table=Table(rows,colWidths=[650,45],rowHeights=30);table.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#e1e6f0')),('TEXTCOLOR',(-1,0),(-1,-1),colors.HexColor(INDIGO)),('ALIGN',(-1,0),(-1,-1),'RIGHT'),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
    story += [table,PageBreak()]
    for title,paras in sections:
        story.append(para(title,'ReportHeading'))
        # Seven module descriptions use slightly smaller type to remain a single readable page.
        for text in paras: story.append(para(text,'ReportSmall' if title.startswith('03.') else 'ReportBody'))
        story.append(PageBreak())
        if title.startswith('04.'):
            for name in ['system-architecture','database-er','use-cases','application-workflow']:
                story.append(para(name.replace('-',' ').title(),'ReportHeading'))
                story.append(Image(str(DIAGRAMS/(name+'.png')),width=720,height=432))
                story.append(PageBreak())
        if title.startswith('07.'):
            story.append(para('Model comparison - actual evaluation','ReportHeading'))
            rows=[['Model','Validation RMSE','Test MAE','Test RMSE','Test R2']]+[[name,str(metrics['validation'][name]['RMSE']),str(r['MAE']),str(r['RMSE']),str(r['R2'])] for name,r in metrics['test'].items()]
            table=Table(rows,colWidths=[220,135,110,110,100],rowHeights=42);table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(NAVY)),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor(LIGHT),colors.white]),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('FONTSIZE',(0,0),(-1,-1),11),('LEFTPADDING',(0,0),(-1,-1),13)]));story += [table,Spacer(1,25),para('Selection: lowest validation RMSE. All three candidates are evaluated on the same 320-row untouched test partition after refitting on 1,280 development rows.'),para('Synthetic data favors a linear signal. These numbers do not demonstrate generalization to actual students. The saved Joblib artifact is loaded by the Flask inference endpoint.'),para('Evidence: ml/trained_models/metrics.json; reproduce with python -m ml.train_model and python -m ml.evaluate_model.','ReportSmall'),PageBreak()]
        if title.startswith('10.'):
            for path in screenshot_paths:
                title=path.stem[3:].replace('-',' ').title(); story.append(para(title,'ReportHeading'))
                from PIL import Image as PILImage
                with PILImage.open(path) as im: w,h=im.size
                scale=min(730/w,395/h)
                story.append(Image(str(path),width=w*scale,height=h*scale))
                story.append(Spacer(1,7));story.append(para('Actual application capture | '+path.name+' | Full-resolution original included in docs/screenshots.','ReportSmall'));story.append(PageBreak())
    if isinstance(story[-1],PageBreak):story.pop()
    def footer(c,doc):
        c.setStrokeColor(colors.HexColor('#dce2ee'));c.line(44,35,width-44,35);c.setFont('Helvetica',8);c.setFillColor(colors.HexColor(MUTED));c.drawString(44,23,'EDUNEXUS AI  /  HACKATHON PROJECT REPORT');c.drawRightString(width-44,23,f'{doc.page:02d}')
    path=DOCS/'EduNexus_AI_Project_Report.pdf'
    SimpleDocTemplate(str(path),pagesize=(width,height),leftMargin=48,rightMargin=48,topMargin=40,bottomMargin=47,title='EduNexus AI Project Report',author='EduNexus AI contributors').build(story,onFirstPage=footer,onLaterPages=footer)
    with pymupdf.open(path) as pdf:
        content='\n'.join(page.get_text() for page in pdf)
        for title,_ in sections: assert title in content,title
        # Ensure fixed section pagination has not drifted because of unexpected overflow.
        for title,page in page_map.items(): assert title in pdf[page-1].get_text(),(title,page)
        preview=ROOT/'tmp/pdf-review';preview.mkdir(parents=True,exist_ok=True)
        for i,page in enumerate(pdf): page.get_pixmap(matrix=pymupdf.Matrix(.75,.75)).save(preview/f'page-{i+1:02}.png')
        print(f'PDF verified: {len(pdf)} pages, {path.stat().st_size:,} bytes; all 12 sections and table-of-contents locations verified.')
    assert path.stat().st_size<10_000_000

if __name__=='__main__': build()
