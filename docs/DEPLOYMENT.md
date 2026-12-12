# Deployment

## Local production-style server

Use Python 3.14 and the tested lock file. `python -m scripts.serve` starts Waitress, initializes the schema and sample catalogs, and never creates default accounts. Debug mode is off. Set `PORT` as needed.

For a production HTTPS service set `APP_ENV=production`, a random `SECRET_KEY` of at least 32 characters, and a database URL pointing at durable storage. Session cookies become Secure, HttpOnly and SameSite=Lax. Do not use production mode over plain local HTTP because secure cookies will not be sent.

Create the initial administrator with `python -m scripts.create_admin` in the hosting shell. Password entry is hidden and is not passed in a command argument. The public registration page only creates students. Use administration to create and assign teachers.

## Render free demonstration

The repository includes `render.yaml`. Connect only `https://github.com/saiverao/EduNexus-AI`, branch `main`, and choose the free Python web service in Singapore. Build with `pip install -r requirements-lock.txt && python -m ml.train_model`. Start with `python -m scripts.serve`. Health endpoint: `/health`.

Set `PYTHON_VERSION=3.14.0`, `APP_ENV=production`, `DEMO_EPHEMERAL=true`, `DATABASE_URL=sqlite:///edunexus.db`, and a generated secret. Gemini is optional. Do not publish the local development accounts or their credentials.

Render free services use an ephemeral filesystem and do not support persistent disks. SQLite data may disappear at restart or redeploy. The app displays a public demonstration banner when `DEMO_EPHEMERAL=true`. Use fictional data only. Persistent disks require a paid service; no paid resource is authorized by this project. A durable SQLite production deployment needs an appropriate persistent host/volume, backups and a retention policy.

Official references: [Free service limitations](https://render.com/docs/free), [Web services](https://render.com/docs/web-services), [Persistent disks](https://render.com/docs/disks). Checked December 12, 2026.

## Container deployment

Build the included Dockerfile and supply secrets at runtime. Mount a persistent volume at `/app/instance` with ownership writable by the `edunexus` user. Never copy `.env`, local SQLite files or resumes into the image. The Docker image is provided as a deployment option; local Docker execution is not claimed unless separately tested.

## Before real institutional use

Replace sample catalogs with reviewed institutional records, validate the predictive model on consented representative data, enforce an institution-owned grade workflow, add email verification and password recovery, deploy shared rate-limit storage, configure backups, test recovery, and complete accessibility and privacy reviews. This is a hackathon demonstration, not a production student information system.
