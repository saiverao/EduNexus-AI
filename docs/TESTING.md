# Static browser verification | 13 December 2026

Microsoft Edge with Playwright, static files served through request interception at /EduNexus-AI/. Two independent sessions, including a repeated console check. No production Pages deployment was tested.

|Workflow|Observed|
|---|---|
|Landing page and navigation|PASS|
|Authentication pages|PASS|
|Student sign in and dashboard|PASS|
|Profile update|PASS|
|Admission chat, sample guidance and saved history|PASS|
|Admission course search|PASS|
|Academic create, edit and delete|PASS|
|Academic CSV download|PASS|
|ML prediction and Chart.js rendering|PASS|
|DOCX upload and private resume analysis|PASS|
|Resume analysis PDF download|PASS|
|Career recommendations and saving preference|PASS|
|Roadmap generation and persistent completion tracking|PASS|
|Interview creation, answer evaluation and session score|PASS|
|Interview retry|PASS|
|Progress analytics|PASS|
|Dark and light themes|PASS|
|Mobile 390px, tablet 768px and desktop 1440px responsiveness|PASS|
|Teacher assigned-student access|PASS|
|Administrator account and catalog dashboard|PASS|
|Secure logout|PASS|
|Browser console and uncaught JavaScript errors|PASS|
|Registration and session refresh|PASS|
|CSV import|PASS|
|PDF.js extraction|PASS|
|Backup, reset and restore|PASS|
|Browser console and uncaught JavaScript errors|PASS|

Model export replay on the original 320 holdout rows matched the metrics below. Visual widths checked at 390, 768 and 1440 pixels. No exhaustive cross-browser, hostile file or accessibility audit. Original test-results.xml and deployment/ are historical Python evidence only.
