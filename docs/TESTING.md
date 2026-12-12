# Testing report

Executed December 12, 2026. Python 3.14, Windows, Microsoft Edge via Playwright.

Backend/API: **43 passed, 0 failed**. Browser: **22 workflow checks passed**; no browser console or uncaught JavaScript errors.

| Test case | Expected | Actual | Status |
|---|---|---|---|
| test_public_pages | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_registration_does_not_escalate_role | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_registration_validation[data0] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_registration_validation[data1] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_registration_validation[data2] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_duplicate_registration | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_login_logout | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_student_scope[student-1] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_student_scope[teacher-1] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_student_scope[admin-2] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_student_scope[unassigned-0] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_record_authorization[student-200] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_record_authorization[teacher-200] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_record_authorization[admin-200] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_record_authorization[other-403] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_record_authorization[unassigned-403] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_academic_crud | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_prediction_validation[previous_marks-101] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_prediction_validation[attendance--1] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_prediction_validation[study_hours-NaN] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_prediction_validation[assignments-infinity] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_csv_atomic_import_and_export | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_prediction_model_report_and_privacy | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_admission_sample_and_history | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_resume_upload_download_delete[docx] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_resume_upload_download_delete[pdf] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_invalid_resume[resume.exe-bad] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_invalid_resume[resume.pdf-bad] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_invalid_resume[resume.docx-bad] | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_upload_limit | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_career_ranking_save | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_learning_progress_ownership_and_regeneration | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_interview_score_history_retry | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_admin_account_lifecycle | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_admin_course_crud | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_delete_account_removes_private_dependencies | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_csrf_and_security_headers | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_gemini_timeout_fallback | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_gemini_success_contract | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_production_requires_strong_secret | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_json_shape_validation | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_admin_learning_resource_validation | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| test_auth_form_fallback_uses_post | Assertions in tests/test_application.py hold | Assertions passed | PASS |
| Landing page and navigation | Workflow completes without browser errors | Passed | PASS |
| Authentication pages | Workflow completes without browser errors | Passed | PASS |
| Student sign in and dashboard | Workflow completes without browser errors | Passed | PASS |
| Profile update | Workflow completes without browser errors | Passed | PASS |
| Admission chat, sample guidance and saved history | Workflow completes without browser errors | Passed | PASS |
| Admission course search | Workflow completes without browser errors | Passed | PASS |
| Academic create, edit and delete | Workflow completes without browser errors | Passed | PASS |
| Academic CSV download | Workflow completes without browser errors | Passed | PASS |
| ML prediction and Chart.js rendering | Workflow completes without browser errors | Passed | PASS |
| DOCX upload and private resume analysis | Workflow completes without browser errors | Passed | PASS |
| Resume analysis PDF download | Workflow completes without browser errors | Passed | PASS |
| Career recommendations and saving preference | Workflow completes without browser errors | Passed | PASS |
| Roadmap generation and persistent completion tracking | Workflow completes without browser errors | Passed | PASS |
| Interview creation, answer evaluation and session score | Workflow completes without browser errors | Passed | PASS |
| Interview retry | Workflow completes without browser errors | Passed | PASS |
| Progress analytics | Workflow completes without browser errors | Passed | PASS |
| Dark and light themes | Workflow completes without browser errors | Passed | PASS |
| Mobile 390px, tablet 768px and desktop 1440px responsiveness | Workflow completes without browser errors | Passed | PASS |
| Teacher assigned-student access | Workflow completes without browser errors | Passed | PASS |
| Administrator account and catalog dashboard | Workflow completes without browser errors | Passed | PASS |
| Secure logout | Workflow completes without browser errors | Passed | PASS |
| Browser console and uncaught JavaScript errors | Workflow completes without browser errors | Passed | PASS |

## Bugs found and resolved

- Resume scoring attempted to convert a one-dimensional NumPy result into a scalar. Indexing the exact cosine-similarity cell fixed PDF and DOCX analysis.
- A missing closing expression in the administrator UI prevented the JavaScript bundle from parsing. Syntax checking and the full browser suite verify the correction.
- Login forms now use POST as their fallback method so credentials are not placed in a URL if JavaScript fails. Development passwords were rotated after diagnosis.
- Invalid non-object JSON now returns a validation error rather than producing an internal server error.
- An initial prediction validation test used an irrelevant key; it was corrected to exercise previous_marks. This was a test defect, not a model failure.

## Scope and limits

Tests cover all seven modules, role and object access, CSRF, file parsing and size limits, CSV atomicity and formula escaping, private PDF downloads, deletion, model inference, optional-AI timeout fallback, responsive widths 390/768/1440, and browser errors. Gemini live credentials, real student data, independent accessibility audits, load testing and Docker execution are not asserted. Browser registration page rendering and API registration behavior are covered separately.
