# EduNexus AI API

All `/api` routes use session authentication except login and registration. Every mutation also requires a CSRF token from `<meta name="csrf-token">` on a rendered page, sent as `X-CSRFToken`. Fetch a new page after signing in because the session is rotated. JSON bodies must be objects. Errors return an `error` message for validation, authentication, CSRF, rate limits and oversized uploads; authorization failures use HTTP 403. Unauthenticated API requests return 401. Never embed credentials in JavaScript.

## Authentication and profile

| Method | Route | Body / behavior |
|---|---|---|
| POST | `/api/auth/register` | `name,email,password`; student role only; password minimum 10 chars |
| POST | `/api/auth/login` | `email,password`; returns redirect |
| POST | `/api/auth/logout` | Clears session |
| GET | `/api/profile` | Current profile |
| DELETE | `/api/profile` | `password`; deletes own dependent private data; final admin protected |
| GET | `/api/dashboard` | Scoped academic statistics, tasks, notifications and personal activity |

## Student management

| Method | Route | Body / behavior |
|---|---|---|
| GET | `/api/students?q=&sort=name` | Own student, assigned students for teachers, all for admin |
| PUT | `/api/students/{id}` | Profile fields; only admin may set teacher_id |
| GET/POST | `/api/students/{id}/records` | Read/add academic records |
| PUT/DELETE | `/api/records/{id}` | Update/delete within authorized student scope |
| POST | `/api/students/{id}/import` | Multipart `file`, UTF-8 CSV, at most 500 rows; all or nothing |
| GET | `/api/students/{id}/export` | CSV with spreadsheet formula escaping |

Academic record body: `subject,semester,marks,internal,attendance,assignments,feedback`. Percentages must be finite values in 0-100; semester 1-12. Student-entered records are self-reported, not institution-verified grades.

## Intelligence modules

| Method | Route | Inputs |
|---|---|---|
| GET | `/api/courses?q=&field=` | Search sample catalog |
| POST | `/api/admissions` | `question,marks,interests,consent` (boolean); consent permits optional Gemini question processing |
| POST | `/api/performance` | `previous_marks,attendance,study_hours,assignments,internal,prior_performance` |
| POST | `/api/resume` | Multipart PDF/DOCX `file`, `career` or `job` description; 5 MB request cap |
| GET | `/api/career-catalog` | Role list and requirements |
| POST | `/api/careers` | `interests,skills,background,industry,goals,projects` |
| POST | `/api/learning` | `career,skills,level,hours`; creates a new plan |
| PUT | `/api/learning/tasks/{id}` | `done` boolean; owner only |
| POST | `/api/interviews` | `career,type,difficulty`; type technical or HR; level beginner/intermediate/advanced |
| POST | `/api/interviews/{id}/answers` | `index,answer`; resubmission replaces that answer |
| GET | `/api/history/{module}` | Latest 20 owned results with IDs |
| DELETE | `/api/history/{module}/{id}` | Deletes owned result and dependent tasks/answers |
| GET | `/api/reports/{module}/{id}` | Private PDF; academic IDs refer to student profiles |

History module names: admissions, performance, resume, careers, learning, interviews. Report generation also supports academic. IDs are always authorization checked; knowing another user's ID does not grant access.

Performance example request:

```json
{"previous_marks":78,"attendance":90,"study_hours":3,"assignments":85,"internal":80,"prior_performance":75}
```

Response includes `id,marks,recommendations,factors,model,evaluation,method,disclaimer`. Resume responses include section checks, skill lists, extracted section lines, formula and privacy information. Interview scoring has four 25-point dimensions; technical correctness is only a keyword proxy, explicitly labeled.

## Administration

Admin-only endpoints: GET/POST `/api/admin/users`; PUT/DELETE `/api/admin/users/{id}`; GET `/api/admin/activity`; POST `/api/admin/courses`; PUT/DELETE `/api/admin/courses/{id}`; PUT `/api/admin/careers/{id}` (`skills,description,resource`; resource must be HTTPS). User creation accepts a role; public registration does not. Deactivating an account invalidates access on its next request. Deleting users removes their private results and dependent records.

## Optional Gemini and limits

`GEMINI_API_KEY` and `GEMINI_MODEL` are server-side environment variables. Admission requests only reach Google after explicit consent. No resume or academic record is sent. The integration calls `generateContent` with a 15-second timeout and falls back to deterministic guidance on missing keys, network failures or invalid responses. Live Gemini calls require an available model and account quota; no live paid API invocation is part of the test suite. Tests exercise success and timeout contracts using controlled responses.

Login/registration: 10/minute; resume uploads: 10/minute; admission requests: 20/minute; global: 300/minute per remote address. The limiter uses process memory and is appropriate only to this single-process demonstration. Configure shared storage and trusted proxy handling before scaling. CSRF tokens expire in one hour; refresh a page when prompted.
