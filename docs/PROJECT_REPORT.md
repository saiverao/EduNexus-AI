# EduNexus AI | Static edition

## 01. Project Overview

EduNexus AI brings seven education and career tools into one static browser workspace. Students practice skills and maintain fictional records. Teachers review assigned profiles. Administrators manage the local demonstration roster, career resources and sample admissions.

## 02. Problem Statement

Students need to connect course selection, study habits and career planning without installing a development environment. A static site can run these calculations locally. It cannot establish trusted institutional roles or synchronize separate devices.

## 03. Proposed Solution

Admission guidance ranks eligible sample courses by interest. Academic records combine marks, feedback, attendance and assignment completion. A trained regression estimates marks. Resume matching identifies sections and skill gaps. Five career matches lead into weekly plans, daily tasks and interview practice.

## 04. System Architecture

Relative HTML pages load the shared CSS and deferred JavaScript files. The workspace selects a view through its page query parameter. A local dispatcher handles the original interface requests without network API calls. LocalStorage holds profiles and results. SessionStorage holds the signed-in account ID for this tab.

## 05. Technologies and Tools Used

HTML5, CSS3 and vanilla JavaScript retain the original branding and layout. Bundled Chart.js renders interactive charts. PDF.js and Mammoth extract resume text. Papa Parse reads and writes CSV. jsPDF creates local reports. Edge and Playwright were used for quality assurance only.

## 06. Implementation Methodology

The Python release was preserved at c0cd309 on python-backup. Template rendering was replaced with four HTML entry points. The browser loads JSON catalogs, generates local student IDs and derives password hashes with salted PBKDF2-SHA256. Three seeded accounts support role demonstrations.

## 07. AI/ML Model Details

The original linear regression was exported to datasets/model.json with its six weights, intercept and training medians. Inference adds the intercept to the weighted sum of previous marks, attendance, study hours, assignment completion, internal marks and prior average. Results are clipped to 0-100 for display.
Training used 960 rows, validation 320 and final testing 320. Lowest validation RMSE selected linear regression. The fitted export reproduced MAE 4.2117, RMSE 5.2699 and R-squared 0.7877 on the original holdout. Synthetic outcomes favor linear relationships. Never base academic decisions on this estimate alone.

## 08. Dataset Information

The repository contains 1,600 synthetic performance examples, fourteen career profiles, four fictional course records, 168 templated questions, fourteen resource links and 29 skill keywords. Original datasets use the repository MIT license. Third-party learning resources retain their own terms.
Seed 42 reproduces the split. Sixteen cells per feature were masked. Training-partition medians filled missing values. The target was excluded from features. No real student database was migrated.

## 09. API Integrations

The browser fetches only static files. Web Crypto derives password hashes. File and Blob APIs handle uploads and downloads. No Gemini key or external inference service is used.
Career ranking combines 60% TF-IDF cosine similarity and 40% skill coverage. Resume readiness combines 40% section completeness, 40% job keyword coverage and 20% similarity. Interview feedback uses keyword and length proxies with four dimensions worth 25 points each. These heuristics cannot certify ATS outcomes or factual correctness.

## 10. Screenshots of the Application

The following sixteen captures show the converted application in Edge under the project subpath. All accounts and resume examples are fictional. The two test runs recorded 22 and 5 successful checks respectively, including a console check in each run. See docs/TESTING.md for scope.

## 11. Challenges Faced

Root-relative Flask links broke subdirectory hosting. Relative page links and a query-based workspace resolved that constraint. The original test expected a server dashboard route, so browser navigation checks were updated to follow the static address. Browser storage also required explicit backup, restore and reset controls.

## 12. Future Enhancements

Validate predictions with representative consented data. Expand interview questions and rubric review, improve multilingual report fonts and add accessible speech input. A trusted institutional deployment would also require independently enforced authorization, shared persistence and recovery procedures.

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
