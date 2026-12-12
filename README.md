# EduNexus AI

**Your future, connected.** An AI-powered education and career intelligence platform built with Flask, SQLite and Scikit-learn. Seven connected modules help students understand their academics, explore careers, improve resumes, plan learning and practice interviews. Teachers support assigned students; administrators manage accounts and catalogs.

[Project report PDF](docs/EduNexus_AI_Project_Report.pdf) · [Editable report](docs/PROJECT_REPORT.md) · [API reference](docs/API.md) · [Testing evidence](docs/TESTING.md) · [Deployment guide](docs/DEPLOYMENT.md)

![EduNexus AI student dashboard](docs/screenshots/04-student-dashboard.png)

## Problem and solution

Academic records, admission research, career planning and interview practice are often fragmented. EduNexus brings them into one authenticated workspace, with transparent methods and practical next steps. Every intelligence result identifies whether it is ML-generated, AI-generated or rule-based. The core application works without any external API key or paid subscription.

This is a hackathon demonstration. Admission records are fictional samples; the prediction model is trained on synthetic data. Scores are guidance aids, not admission decisions, employment guarantees or actual commercial ATS results.

## Seven implemented modules

| Module | Working capabilities |
|---|---|
| AI Admission Assistant | Search/filter sample courses, eligibility thresholds, procedures, documents, scholarship pointers, FAQs, chat history, optional consent-based Gemini and offline fallback |
| Smart Student Management | Student IDs and profiles, course/semester data, academic CRUD, attendance, assignments, feedback, teacher scope, search/sort, atomic CSV import, safe CSV export, academic PDF |
| Performance Prediction | Reproducible training, three-model comparison, validation-based selection, saved pipeline, six-feature inference, charts, support suggestions, private history and reports |
| Resume Analyzer | PDF/DOCX parsing, skill and section extraction, job matching, missing skills, transparent readiness score, suggestions, downloadable analysis and deletion |
| Career Recommendation | Fourteen careers, top-five TF-IDF/skill matches, reasons, required/existing/missing skills, resources, roadmap and saved preferred career |
| Learning Path Generator | Skill-gap plan, three levels, weekly schedule and daily tasks, resources, project milestone, persistent completion, regeneration, history and PDF |
| Interview Preparation | Career/type/difficulty selection, typed answers, transparent rubric, suggested structures, improvement feedback, session score, history, retry and PDF |

Additional features: role dashboards, progress analytics, private activity history, welcome notifications, dark/light themes, responsive navigation and account/data deletion. Optional voice input, bilingual interfaces and scheduled reminders are future enhancements.

## Technology stack

- HTML5, CSS3, JavaScript, Jinja2 and locally bundled Chart.js 4.4.8.
- Python 3.14, Flask, SQLAlchemy/SQLite, Flask-Login, Flask-WTF, Flask-Limiter and Waitress.
- Scikit-learn, Pandas, NumPy, Joblib, TF-IDF/cosine similarity and transparent rules.
- Optional Gemini REST API, PyMuPDF, python-docx and ReportLab.
- Pytest and Playwright with Microsoft Edge; Git/GitHub and Render deployment configuration.

## Architecture

![System architecture](docs/diagrams/system-architecture.png)

The browser calls authenticated REST APIs. Flask validates inputs, enforces roles and object ownership, invokes service modules, then commits scoped database changes. Private resume files are processed in memory and discarded. Original uploads, database files and development credentials are excluded from Git.

[Database ER diagram](docs/diagrams/database-er.png) · [Use cases](docs/diagrams/use-cases.png) · [Workflow](docs/diagrams/application-workflow.png)

```text
app/
  __init__.py          App factory, sessions, CSRF, limits and headers
  models.py            SQLAlchemy entities, constraints and ownership
  routes/              Authentication, pages, students, intelligence, admin
  services/            Intelligence algorithms, extraction and PDF reports
  templates/           Landing, authentication and dashboard shell
  static/              CSS, JavaScript, SVG logo and bundled Chart.js
datasets/              Synthetic benchmark and original sample catalogs
ml/                    Training, evaluation, preprocessing and saved model
scripts/               Initialization, seed, production server, admin bootstrap,
                       browser verification and report generation
tests/                 Backend, API, authorization and validation tests
docs/                  Report, diagrams, screenshots and raw test evidence
instance/              Local private database and credentials (ignored)
```

## Installation on Windows

Prerequisites: Git and Python 3.14. The lock file records the environment actually tested. Create a virtual environment so dependencies do not alter global Python packages.

```powershell
git clone https://github.com/saiverao/EduNexus-AI.git
cd EduNexus-AI
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-lock.txt
Copy-Item .env.example .env
python -m ml.train_model
python -m scripts.init_db
python -m scripts.seed_dev
python run.py
```

Open **http://127.0.0.1:5000**. If PowerShell activation is restricted, invoke `.\.venv\Scripts\python.exe` directly in each command. For macOS/Linux, use `python3.14 -m venv .venv` and `source .venv/bin/activate`; the remaining Python commands are the same. Linux hosting trains its own model during build to match installed dependencies.

### Environment configuration

Set a random `SECRET_KEY` in `.env`. Generate one with `python -c "import secrets; print(secrets.token_hex(32))"`. Never commit it. With no environment secret in development, the app stores a generated secret in the ignored instance directory.

| Variable | Purpose |
|---|---|
| `APP_ENV` | `development` locally; `production` requires a strong secret and HTTPS cookies |
| `SECRET_KEY` | Random session/CSRF secret, at least 32 characters in production |
| `DATABASE_URL` | Defaults to `sqlite:///edunexus.db` under Flask's instance directory |
| `GEMINI_API_KEY` | Optional; leave blank for complete offline functionality |
| `GEMINI_MODEL` | Configurable model identifier, default `gemini-2.5-flash`; availability depends on the provider |
| `COOKIE_SECURE` | Set true behind HTTPS; production enables this automatically |
| `PORT` | Waitress listening port, defaults to 5000 |
| `DEMO_EPHEMERAL` | Set true for free hosting with nonpersistent storage; displays a demo warning |

Gemini receives only an admission question plus sample catalog after the user checks the consent box. No resumes or academic records are transmitted. Missing keys, timeouts and invalid provider responses fall back to local guidance. Live Gemini output is not claimed as tested without an authorized key.

### Development accounts

`python -m scripts.seed_dev` creates these separate fictional accounts:

| Role | Login email | Password |
|---|---|---|
| Student | `student@edunexus.test` | Generated locally; read `instance/dev-accounts.json` |
| Teacher | `teacher@edunexus.test` | Generated locally; read `instance/dev-accounts.json` |
| Administrator | `admin@edunexus.test` | Generated locally; read `instance/dev-accounts.json` |

Display your local login details with `Get-Content instance/dev-accounts.json` (PowerShell) or `cat instance/dev-accounts.json` (macOS/Linux). Passwords are deliberately not published in this repository. Rerunning the seed preserves existing accounts and passwords. It refuses to run with `APP_ENV=production`.

The student is assigned to the teacher and has four fictional academic records. Sign in as administrator to create additional accounts. On Academic Records, open a student and use “Update student profile” to assign a teacher account ID from Administration. Public registration creates students only.

Production starts without development users. Create the first administrator interactively with `python -m scripts.create_admin`; it reads the password without echoing it.

## Machine learning: actual results

```powershell
python -m ml.train_model
python -m ml.evaluate_model
```

Seed: 42. Synthetic rows: 1,600. Split: 960 training / 320 validation / 320 test. Median imputation is fitted inside the training pipeline. Selection uses validation RMSE; the chosen model is refitted on train + validation before untouched test evaluation.

| Model | Validation RMSE | Test MAE | Test RMSE | Test R² |
|---|---:|---:|---:|---:|
| **Linear Regression (selected)** | **4.8210** | **4.2117** | **5.2699** | **0.7877** |
| Random Forest | 6.0318 | 4.6616 | 5.7944 | 0.7434 |
| Decision Tree | 8.0030 | 5.9466 | 7.4254 | 0.5786 |

[Raw metrics](ml/trained_models/metrics.json) · [Saved model](ml/trained_models/performance.joblib) · [Dataset documentation](datasets/README.md)

The synthetic generator favors linear relationships. These results prove reproducible implementation, not accuracy on real students. Predictions are estimates and must not be the sole basis for academic decisions. Only load the trusted model generated by this repository; Joblib files can execute code when loaded.

## Testing and screenshots

```powershell
python -m pytest -q --junitxml=docs/test-results.xml
node --check app/static/js/app.js
# Keep the app running in a separate terminal, with development accounts seeded:
python -m scripts.browser_verify
python -m scripts.build_docs
```

Verified locally: **43 backend/API tests passed** and **22 real-browser workflow checks passed**, with **zero browser console errors**. The browser script uses installed Microsoft Edge. It creates fictional module results in the local development accounts and saves 16 actual screenshots. It checks 390px mobile, 768px tablet and 1440px desktop layouts. API tests run in an isolated in-memory database.

Tests cover role and owner isolation, registration/login/logout, CSRF, CRUD, transactional CSV import, formula escaping, PDF/DOCX uploads, size/type checks, prediction, career ranking, task persistence, interview scoring/retries, private reports, deletion and Gemini fallback contracts. See [testing report](docs/TESTING.md), [JUnit evidence](docs/test-results.xml) and [browser evidence](docs/browser-results.json).

![Career discovery](docs/screenshots/11-career-recommendations.png)

[All 16 actual screenshots](docs/screenshots) include landing, login, registration, student/admin/teacher dashboards, admission assistant, student management, prediction, resume, careers, learning, interviews, analytics, mobile and dark mode.

## Documentation

The [professional PDF](docs/EduNexus_AI_Project_Report.pdf) contains the twelve required hackathon sections in order, a cover, table of contents, page numbers, architecture/ER/use-case/workflow diagrams, evaluation tables and actual screenshots. The editable source is [PROJECT_REPORT.md](docs/PROJECT_REPORT.md); regenerate with `python -m scripts.build_docs` after running the tests and browser capture.

## Deployment

Use a Python-compatible host; GitHub Pages cannot run this Flask backend. `render.yaml`, `Dockerfile` and `scripts/serve.py` are included. Waitress runs with debug disabled. See [deployment instructions](docs/DEPLOYMENT.md).

[Open the live EduNexus AI demo](https://edunexus-ai-n7jd.onrender.com) · [Deployment verification](docs/DEPLOYMENT_STATUS.md)

Create a student account using fictional details. The first visit after inactivity may take a minute while Render starts the server. Development accounts exist only on your local machine.

Render's free filesystem is ephemeral: SQLite accounts and histories may reset on restart or redeploy. The free deployment is for fictional demonstration data only. Durable institutional use needs persistent storage and backups. No paid infrastructure is required or provisioned by the local setup.

## Known limitations and future work

- Synthetic academic data and small editorial catalogs; no real admissions or job-market feed.
- Resume extraction requires selectable text; OCR is not included. Skill/section extraction is heuristic.
- Interview scoring uses keyword and length proxies; it cannot verify factual correctness. Difficulty settings are template-based.
- Student-entered marks are self-reported. A verified institutional grade workflow is future work.
- No email verification/password reset, SSO, database migrations, bilingual UI, voice input or scheduled reminder service.
- Single-process in-memory rate limiting; no load or independent accessibility audit is claimed.
- Free hosting lacks durable SQLite storage. Docker configuration and live Gemini are not claimed tested by the local suite.

Future enhancements include representative ML validation, richer interview banks, multilingual/mobile experiences, verified university integrations, real-time job recommendations and persistent scalable infrastructure.

## Credits and license

Project owner: [saiverao](https://github.com/saiverao). Implementation and documentation developed with Codex assistance. Original synthetic datasets and catalogs are included under the MIT license. Linked educational content remains owned by its respective providers. Chart.js and Python package notices are described in [third-party credits](docs/THIRD_PARTY.md).

[MIT License](LICENSE)
