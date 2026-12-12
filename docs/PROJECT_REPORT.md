# EduNexus AI - Project Report

Education & Career Intelligence Platform

Hackathon submission | December 12, 2026

## 01. Project Overview

EduNexus AI is a unified education and career intelligence workspace for students, teachers/counsellors and administrators. It connects academic records, course discovery, performance estimates, resume feedback, career exploration, learning plans and interview practice.

The objective is to replace fragmented tools with a clear, traceable journey from student context to practical next steps. Students retain private module histories and downloadable reports. Teachers support assigned students; administrators maintain accounts and institutional demonstration catalogs.

Expected impact is improved organization and more informed guidance conversations. No measured educational outcome or employment improvement is claimed. The current deliverable is a functional hackathon demonstration with clearly identified synthetic and sample data.

## 02. Problem Statement

The official brief asks for an AI-Powered Education & Career Intelligence Platform combining seven mandatory modules: AI Admission Assistant, Smart Student Management, Student Performance Prediction, AI Resume Analyzer, Career Recommendation Engine, Personalized Learning Path Generator and AI Interview Preparation Assistant.

Students often maintain academic records, course information, resumes and learning plans across disconnected systems. Career options may be difficult to translate into daily learning actions. Teachers need a scoped view of records and feedback, while institutions need account and catalog administration.

The central technical challenge is to provide useful, explainable functionality without requiring a paid API, while protecting private information and avoiding misleading claims about admissions, model accuracy or ATS scores.

## 03. Proposed Solution

Admission Assistant: searchable sample courses, qualification thresholds, procedural guidance, document checklists, scholarship pointers, FAQs and saved chat history. Optional Gemini support requires explicit consent and has a local fallback.

Student Management: generated student IDs, profiles, course/semester details, subject records, attendance, assignment completion, feedback, CRUD, search/sort, scoped teacher access, CSV import/export and academic PDF reports.

Performance Prediction: a saved Scikit-learn pipeline predicts estimated marks from six inputs, displays charts and support suggestions, and exposes the model evaluation and synthetic-data limitation.

Resume Analyzer: PDF/DOCX parsing, section extraction, keyword skill detection, target-role/job-description comparison, TF-IDF similarity, transparent readiness score, improvement guidance, saved reports and deletion.

Career Recommendation: top five results from fourteen career profiles, combining text similarity and skill coverage. Each result shows reasons, existing/missing skills, learning resources, a development roadmap and a save preference action.

Learning Path Generator: beginner/intermediate/advanced schedules based on current skills and weekly hours, five daily tasks per week, curated resources, project milestones, persistent checkboxes, regeneration and PDF export.

Interview Assistant: role/type/difficulty selection, typed answers, a transparent four-part rubric, suggested answer structures, improvement areas, session averages, private history, retries and final PDF reports.

## 04. System Architecture

The presentation tier uses server-rendered Jinja templates with HTML5, CSS3 and JavaScript. Shared forms call authenticated REST endpoints. Chart.js is bundled locally so charts do not depend on a runtime CDN.

The application tier uses Flask Blueprints for authentication, pages, student records, intelligence and administration. Services isolate document parsing, recommendation logic, prediction and PDF generation. Server checks enforce roles and object ownership, independent of visible navigation.

The data tier uses SQLite through SQLAlchemy with primary keys, foreign keys, timestamps, uniqueness constraints and numeric checks. Foreign-key enforcement is enabled. Private results are stored in dedicated user-owned tables. Learning tasks and interview answers reference their parent sessions.

Request flow: browser input -> CSRF/authentication -> scoped authorization -> validation -> service/model -> database transaction -> JSON response -> escaped interface rendering. Uploaded resumes are processed in memory and discarded. Only derived analysis is retained.

## 05. Technologies and Tools Used

Frontend: HTML5, CSS3, JavaScript, Jinja2 templates and Chart.js 4.4.8. The visual system uses navy, white, indigo and cyan; responsive grids, labeled forms, keyboard focus, a mobile sidebar, dark/light themes, empty states, loading messages and status notifications.

Backend and storage: Python 3.14, Flask, Flask-SQLAlchemy, SQLite, Flask-Login, Werkzeug password hashing, Flask-WTF CSRF and Flask-Limiter. Waitress provides the production WSGI server.

Intelligence and processing: Scikit-learn, Pandas, NumPy, Joblib, PyMuPDF, python-docx and Requests for optional Gemini. ReportLab generates personal reports and this project report.

Quality and delivery: Pytest for unit/API/integration/security checks, Playwright with Microsoft Edge for real workflows and screenshots, Git/GitHub for version control, Render configuration for hosting, and a Dockerfile for optional container deployment. Exact installed versions are captured in requirements-lock.txt.

## 06. Implementation Methodology

The existing workspace and Git configuration were inspected first. The workspace was empty and the specified GitHub repository was cloned without overwriting files. Implementation followed database/authentication, student/admission workflows, prediction training, resume/career services, learning/interview tools, responsive UI, security testing, screenshots, documentation and deployment preparation.

Database initialization is idempotent and creates schema plus sample catalogs. Development seeding is separate, forbidden in production, and generates unique passwords stored in ignored instance/dev-accounts.json. Public registration cannot choose an elevated role. Production administration uses a hidden-password interactive bootstrap script.

Security includes hashed passwords, session rotation at login, backend RBAC, owner checks, CSRF, finite numeric validation, escaped dynamic HTML, a restrictive content policy, upload size/type/content checks, ZIP expansion limits, CSV formula escaping and transactional imports. Account deletion removes dependent private rows.

Executed validation: 43 backend/API tests and 22 browser workflow checks passed. Real screenshots were captured after starting the application. Tests found and resolved a NumPy conversion defect and a JavaScript parsing defect. Full details and raw evidence are in docs/TESTING.md, test-results.xml and browser-results.json.

Deployment uses a Python web service, not GitHub Pages. Render free hosting is a demonstration because its local filesystem is ephemeral. Production debug is disabled, secure cookies are enabled under production mode, and a long environment secret is mandatory. Deployment verification is recorded separately in docs/DEPLOYMENT_STATUS.md when available.

## 07. AI/ML Model Details

Six input features are previous examination marks, attendance percentage, daily study hours, assignment completion, internal marks and earlier academic performance. The final examination mark is the target and is never included as an input. Duplicate rows and missing targets are removed; a training-only median imputer handles missing feature values.

The 1,600-row synthetic dataset is split deterministically into 960 training, 320 validation and 320 test examples. Linear Regression, Random Forest (120 trees, maximum depth 12) and Decision Tree (maximum depth 8, minimum leaf size 8) are compared. Seed 42 controls generation and splits.

Model selection uses the lowest validation RMSE. Linear Regression was selected and refitted on training plus validation data. The untouched test set produced MAE 4.2117, RMSE 5.2699 and R-squared 0.7877. These are measured results from the saved pipeline, not fabricated accuracy claims.

The generator is predominantly linear, which favors the selected algorithm. Synthetic holdout performance cannot establish usefulness for real student populations, fairness or causality. Input charts explain observed values, not causal feature effects. Model outputs are educational estimates and must never be the sole basis for academic decisions.

Career matching uses 60% TF-IDF cosine similarity and 40% explicit required-skill coverage. Resume readiness uses 40% section completeness, 40% job-keyword coverage and 20% TF-IDF similarity. This is not an actual commercial ATS score. Learning schedules and interview feedback are rule-based; answer keywords and length cannot verify technical truth.

## 08. Dataset Information

All included data is original demonstration material under the repository MIT license. No real student records or uploaded resumes are committed. Source scripts reproduce the synthetic benchmark and catalogs. Full provenance and field documentation are in datasets/README.md.

Student performance: 1,600 synthetic records and seven columns, including the target. Sixteen feature values per input column are intentionally missing. Final marks are a weighted feature combination plus Gaussian noise, clipped to 0-100. The imputation pipeline is fitted without access to the test data.

Career profiles: 14 original examples spanning AI, machine learning, analytics, software, cloud, security, robotics, mechanical design, UX, business, product and marketing. Admission catalog: four fictional institutions/courses with clearly marked sample thresholds and generic procedures.

Interview bank: 168 original template questions across fourteen roles, three difficulty settings and two interview types. Learning resources: fourteen links to established educational sites and official documentation. Resume vocabulary: 29 unique skills derived from career profiles.

The catalogs are small and editorial. They do not guarantee eligibility, admission, funding, employability or skill completeness. No official deadlines, fees or scholarship qualifications are invented. External linked content retains its original license and is not redistributed.

## 09. API Integrations

Internal APIs cover authentication, scoped student CRUD, academic CSV operations, admission assistance, prediction, resume uploads, career ranking, learning paths/tasks, interview sessions/answers, dashboard analytics, history deletion and private PDF exports. docs/API.md documents paths, methods, payloads, response semantics and access rules.

Example prediction POST /api/performance: previous_marks=78, attendance=90, study_hours=3, assignments=85, internal=80, prior_performance=75. The response contains an owned result ID, estimated marks, support recommendations, input factors, model name, evaluation, method and limitations.

Optional Gemini integration uses server-side environment credentials and the generateContent endpoint with a 15-second timeout. Only an admission question and the sample catalog are transmitted after explicit consent. Missing keys or external failures return local guidance. Academic records and resume contents are not transmitted.

Login and registration are rate-limited to ten requests per minute per remote address; resume uploads ten, admissions twenty, and a global ceiling of three hundred. The single-process in-memory limiter must be replaced with shared storage for a scaled deployment. Live Gemini availability is not asserted; controlled success/failure contracts are tested.

## 10. Screenshots of the Application

The following images are actual Microsoft Edge screenshots captured through Playwright from the running local Flask/Waitress application. They show synthetic development accounts and demonstration data, not real students. No conceptual mockups or AI-generated screenshots are used.

Coverage includes the landing page, authentication, all three role dashboards, all seven modules, progress analytics, mobile layout and dark mode. Original full-resolution PNG files are included in docs/screenshots for detailed inspection.

## 11. Challenges Faced

Workspace permissions initially blocked Git metadata creation and package downloads. Explicit scoped execution allowed cloning the authorized repository and installing dependencies without modifying unrelated files. Headless Edge also required execution outside the restricted sandbox; the local WSGI server was moved into the same reachable context.

The installed NumPy version rejects implicit conversion of a one-element array to a float. Resume TF-IDF scoring originally indexed only one dimension of the similarity matrix. Indexing [0,0] fixed both PDF and DOCX flows, and regression tests passed.

A nested administrator template expression caused the browser script to fail parsing. Node syntax checking identified the problem; the expression was corrected and real browser workflows were rerun. Login fallback forms were changed to POST, and development credentials used during diagnosis were rotated.

A cleanly passing API suite was not enough to establish that browser controls worked. The browser suite therefore exercises actual forms, uploads, downloads, task persistence, retries, role dashboards, themes and responsive navigation. Raw results are retained instead of substituting unexecuted test claims.

Free Python hosting cannot provide durable local SQLite storage on Render. The deployment configuration makes this limitation explicit and displays a demo banner. Paid storage is not provisioned without separate authorization.

## 12. Future Enhancements

Validate advanced predictive models using consented, representative institutional datasets with fairness checks, calibration and uncertainty estimates. Extend recommendations with reviewed job-market data and richer skill taxonomies.

Add multilingual English/Hindi interfaces, a mobile application, university integrations, verified admission feeds and real-time job recommendations. Expand role-specific technical interview banks and introduce evidence-based answer evaluation with educator review.

Add email verification, password recovery, institutional single sign-on, immutable verified grade workflows, schema migrations, scheduled reminders, accessible voice input, shared rate limiting and audited data retention. Improve granular consent and export controls.

For institutional scale, move to managed persistent infrastructure, automated backups and restore drills, continuous deployment, observability, background job processing, load testing and a full accessibility audit. These are future improvements, not claims about the delivered demonstration.

## Evaluation evidence

| Model | Validation RMSE | Test MAE | Test RMSE | Test R2 |
|---|---:|---:|---:|---:|
| Linear Regression | 4.821 | 4.2117 | 5.2699 | 0.7877 |
| Random Forest | 6.0318 | 4.6616 | 5.7944 | 0.7434 |
| Decision Tree | 8.003 | 5.9466 | 7.4254 | 0.5786 |

## Figures

![application-workflow](diagrams/application-workflow.png)

![database-er](diagrams/database-er.png)

![system-architecture](diagrams/system-architecture.png)

![use-cases](diagrams/use-cases.png)

![01-landing](screenshots/01-landing.png)

![02-login](screenshots/02-login.png)

![03-registration](screenshots/03-registration.png)

![04-student-dashboard](screenshots/04-student-dashboard.png)

![05-administrator-dashboard](screenshots/05-administrator-dashboard.png)

![06-teacher-dashboard](screenshots/06-teacher-dashboard.png)

![07-admission-assistant](screenshots/07-admission-assistant.png)

![08-student-management](screenshots/08-student-management.png)

![09-performance-prediction](screenshots/09-performance-prediction.png)

![10-resume-analyzer](screenshots/10-resume-analyzer.png)

![11-career-recommendations](screenshots/11-career-recommendations.png)

![12-learning-roadmap](screenshots/12-learning-roadmap.png)

![13-interview-preparation](screenshots/13-interview-preparation.png)

![14-analytics-dashboard](screenshots/14-analytics-dashboard.png)

![15-mobile-interface](screenshots/15-mobile-interface.png)

![16-dark-mode](screenshots/16-dark-mode.png)
