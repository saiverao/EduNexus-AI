# EduNexus AI | Static edition

**[Launch EduNexus AI on GitHub Pages](https://saiverao.github.io/EduNexus-AI/)** · [Live verification results](docs/TESTING.md)

Seven education and career tools powered by HTML, CSS and vanilla JavaScript. No build, backend, package installation or API key is required.

![Student workspace](docs/screenshots/04-student-dashboard.png)

## [Try the judge demo](https://saiverao.github.io/EduNexus-AI/workspace.html?page=dashboard#judge)

Open a fictional student profile in one click. The demo keeps its data in the current tab and discards it on exit. Your existing local accounts stay separate.

1. Explore the five readiness signals and follow the suggested next step.
2. Open Performance to see the effect of each input relative to the training medians.
3. Compare a sample resume with a role or job description. Turn missing keywords into a learning plan.
4. Choose a career and jump between roadmap weeks. Check off tasks to update weekly progress.

[Submission PDF](FINAL_SUBMISSION/EduNexus_AI_Project_Report.pdf) · [Eight live screenshots](FINAL_SUBMISSION/Screenshots)

## Start

Open this branch in VS Code, right-click index.html and select **Open with Live Server**. Use localhost or 127.0.0.1. On GitHub Pages use HTTPS. Opening via file:// prevents reliable JSON loading and Web Crypto access.

Register a fictional student or sign in with a demo account. All three use the public demonstration password **Explore2026!**.

| Role | Email | Try |
|---|---|---|
| Student | student@edunexus.test | Check sample eligibility, edit marks, estimate performance and compare a fictional PDF or DOCX with a job |
| Teacher | teacher@edunexus.test | Open assigned academic records and enter feedback |
| Administrator | admin@edunexus.test | Manage accounts, sample courses, career requirements and backups |

Save a career match to preselect a roadmap. Set weekly hours, complete tasks and revisit progress. Choose HR or technical questions and submit answers for rubric feedback. Use Download PDF for local reports. Academic CSV headers are subject,semester,marks,internal,attendance,assignments,feedback.

## Data and limits

This is a browser prototype. Anyone with device access can read or change data and roles. Use fictional details and trusted small documents only. Passwords are salted PBKDF2 hashes. The demo password is public. Resume excerpts and interview answers remain in browser storage. Scanned documents require OCR elsewhere. Reports use standard PDF fonts with limited international character coverage.

LocalStorage persists on the same browser profile and origin. Different ports, devices and browsers do not synchronize. SessionStorage keeps the login in the tab. In Administration use Export backup, Restore backup or Reset demo. Exports include all users and hashes. Only restore trusted, unmodified backups. Reset clears local demo data. Storage quotas apply. No original SQLite user records were copied.

## Architecture and model

index.html, login.html and register.html lead to workspace.html?page=dashboard. app/static/js/app.js renders the interface, store.js handles local operations, insights.js connects the judge demo and student insights, tools.js implements inference and reports, and storage.js handles administrative backups. Bundled libraries and datasets use relative paths.

The [export](datasets/model.json) retains the original linear regression coefficients and medians. Replaying 320 synthetic test rows yielded MAE 4.2117, RMSE 5.2699 and R² 0.7877. These estimates have no real-world validation. Career and resume scores use TF-IDF and keywords. Admissions, plans and interview scoring use rules. No Gemini requests are made. Interview scores cannot establish factual accuracy.

## Review and publish

The Python release remains on [python-backup](https://github.com/saiverao/EduNexus-AI/tree/python-backup). The conversion replaces Flask sessions, SQLite, Joblib inference and server reports with tab sessions, local browser data, JSON coefficients and jsPDF. The original Render site is separate.

GitHub Pages publishes the root of `main`. The empty .nojekyll file permits direct static publishing. All seven modules passed live browser verification on 13 December 2026. No installation or terminal commands are needed. Use fictional data and the demonstration accounts above.

[Report](docs/EduNexus_AI_Project_Report.pdf) · [Editable report](docs/PROJECT_REPORT.md) · [Tests](docs/TESTING.md) · [Screenshots](docs/screenshots) · [Dataset provenance](datasets/README.md) · [Credits](docs/THIRD_PARTY.md)

MIT license. Historical deployment evidence and Python test XML describe the backup release only.
