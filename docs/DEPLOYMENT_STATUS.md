# Historical Python deployment only. This page does not verify GitHub Pages.

# Deployment status

[Live demonstration](https://edunexus-ai-n7jd.onrender.com) · [Health endpoint](https://edunexus-ai-n7jd.onrender.com/health)

Verified on 13 December 2026 in India. Render served application commit 0ad523a on its free Singapore service. All 14 [live checks](deployment/live-results.json) passed, including registration, seven module workflows, secure session cookies, mobile layout, PDF download and removal of the temporary test account. The browser reported no console errors.

[Landing page](deployment/live-landing.png) · [Student dashboard](deployment/live-dashboard.png)

Use fictional data. SQLite storage may reset after a restart or deployment. The service can take a minute to wake after inactivity.

To repeat the checks with Microsoft Edge installed, run `python -m scripts.live_verify https://edunexus-ai-n7jd.onrender.com`. This creates a temporary student account and deletes it at the end of a successful run.
