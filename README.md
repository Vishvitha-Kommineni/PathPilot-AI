# PathPilot AI — Career Companion

A locally runnable full-stack career dashboard built with HTML/CSS/JavaScript, FastAPI, SQLite, JWT authentication, profile-based job matching, a database-backed directory of official Government and Private IT career portals, practice mock tests, saved jobs, roadmap progress, study resources, and an optional LLM assistant.

## Important data honesty
- The app starts with **no individual active vacancy records**. It never presents invented jobs as live vacancies.
- On first startup, the SQLite database is seeded idempotently with eight official Government and Private IT recruitment/career portal records. These are clearly labelled as portals, not as confirmed vacancies.
- The Search Jobs page shows both individual verified vacancy records (when added) and profile-matched official career portals. Your My Profile `Job preference` setting filters portal recommendations to Government, Private, or Any.
- Add an individual vacancy only after checking its official notice. Admin-managed vacancy records include the specific source/application URLs and verification timestamp.
- Included mock-test questions are clearly labeled **platform-created practice questions**, not official previous-year questions.
- The AI assistant uses a configured OpenAI-compatible API only when `OPENAI_API_KEY` is present. Without it, the app provides limited built-in guidance and clearly labels it.
- Career score is a transparent readiness indicator, not a hiring probability or official assessment.

## Requirements
- macOS (including Apple Silicon M1/M2/M3), Windows, or Linux
- Python 3.10+
- VS Code or another editor
- Internet connection only if you want to install packages or use the optional AI API

## Run on macOS
Open Terminal in this project folder:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Then open **http://127.0.0.1:8000**. API documentation is at **http://127.0.0.1:8000/docs**.

## AI setup (optional)
Edit `backend/.env` and set:
```env
OPENAI_API_KEY=your_private_key
OPENAI_MODEL=gpt-4o-mini
```
Restart the server. Never commit `.env` or share your API key. If the key is absent, built-in career guidance remains available.

## First use
1. Register an account.
2. Open My Profile and add your education, skills, preferred domain and location.
3. Use Search Jobs. The official portal directory is seeded automatically and recommendations are ranked using your skills, interests, degree, preferred domain and location. Individual vacancy cards appear only after a specific verified vacancy has been entered.
4. Take a platform-created practice mock test.
5. Track roadmap tasks and saved jobs.

## Official career portal directory

The database is seeded with official sources for NCS, SSC, UPSC, ISRO, DRDO, TCS India Careers, Infosys Careers and Microsoft Careers — India. The URLs lead to recruiting-body or employer websites. A portal listing does not mean that a vacancy is currently open; check the current notice, eligibility, age rules, deadline and application instructions on the destination site.

The authenticated endpoint `GET /api/jobs/sources` returns the portal directory ranked against the signed-in user profile. It respects `job_preference` (`Government`, `Private`, or `Any`). The authenticated `GET /api/jobs` endpoint remains reserved for individual vacancy records.

## Add verified job listings
This project intentionally does not scrape arbitrary job websites or fabricate vacancy data. Use the protected admin endpoint after you have independently verified the vacancy and have permission to list it.

For a local development account, set `ADMIN_EMAIL` in `.env` before registering that email. The account receives the admin flag at registration. Then use the interactive API docs (`/docs`) and authorize with a bearer token to call `POST /api/admin/jobs`.

Example JSON:
```json
{
  "title": "Example role title",
  "organization": "Recruiting organization",
  "domain": "Public administration",
  "location": "India",
  "description": "Summary based on the official notice.",
  "qualification": "As stated in the official notice",
  "age_min": null,
  "age_max": null,
  "experience_years": null,
  "required_skills": [],
  "salary": "As stated in official notice",
  "application_start": null,
  "application_deadline": null,
  "official_url": "https://official.example/",
  "notification_url": "https://official.example/notice",
  "source_name": "Official recruiting organization",
  "verified_at": "2026-12-10T00:00:00+00:00",
  "status": "active"
}
```
Use actual official URLs and current verification timestamps. Do not use the example values as a real vacancy.

## Security notes
- Passwords are hashed with PBKDF2.
- JWT tokens are signed using `SECRET_KEY`; change it before deployment.
- SQLite is for local development. For production, use PostgreSQL, HTTPS, secure cookie/token storage, rate limiting, email verification, password reset, backups, monitoring, and a reviewed deployment configuration.
- The included localStorage token approach is suitable only for a local student project/demo environment, not a hardened public production service.

## Tests
From `backend/` with the virtual environment active:
```bash
pytest ../tests -q
```
These tests cover API registration/login/profile, mock-test submission, and seeded official-source filtering. They are not a substitute for browser/device QA or a security audit.

## Project structure
```text
PathPilot-AI/
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── routers/
│   │   └── services/
│   ├── requirements.txt
│   └── .env.example
└── tests/
```

## Verified vacancy data (important)

PathPilot AI deliberately does **not** create sample/fake vacancy cards. The official career portal directory is separate from individual vacancy records. Individual vacancy cards appear only after a trusted administrator imports a specific notice and checks its details against the official notification.

For bulk import, an authenticated administrator can call `POST /api/admin/jobs/bulk` with a JSON body shaped as `{ "jobs": [ ... ] }`. Each item uses the same fields as `POST /api/admin/jobs` and must include `title`, `organization`, `official_url` (HTTPS), `source_name`, and `verified_at`; include qualification, skills, salary and application deadline only when the official notice states them. The endpoint is admin-only and returns the created record IDs. Do not use a general career-portal homepage as a vacancy's application URL.

Listings with an ISO date deadline (`YYYY-MM-DD`) are automatically hidden after that date. Listings with no deadline remain visible, but the UI marks the deadline as not stated. The current release does not claim to have a live official vacancy feed: automatic ingestion must be connected separately to a permitted official API/feed or another source whose terms allow it. Until then, the verified admin import and official portal directory are the honest data paths.

## Final dashboard update
- The Dashboard now renders up to three current, profile-matched verified vacancy cards, including eligibility status, salary, deadline, verification source and official links.
- Dashboard vacancy totals exclude dated vacancies whose application deadline has passed.
- The existing dashboard layout, login, profile, job search, official portal directory, roadmap, mock tests, study materials and assistant are retained.
- `START-MAC.command` is a convenience launcher for macOS. You can also follow the manual setup instructions above.

## Important limitation about automatic live vacancies
There is no universal public API that gives this app permissioned, structured live vacancy data from every government department and private employer. Some official portals provide searchable pages but not a public integration API/feed. Therefore this release does **not** pretend to automatically harvest every portal, and it does not invent job titles, salaries, deadlines or vacancies. The app supports verified individual vacancy records through the protected admin import API, then filters expired records and matches them to each user's profile. The official portal directory remains available for checking live openings directly. A live connector can be added only for a source that provides an official API/feed or explicitly permits automated access, with its authentication and usage terms respected.

### Admin import workflow
1. Set `ADMIN_EMAIL=your-admin-email@example.com` in `backend/.env` before registering that email.
2. Register/login with that account and obtain its bearer token from `/api/auth/login`.
3. Open `/docs`, authorize with the bearer token, and call `POST /api/admin/jobs` for one vacancy or `POST /api/admin/jobs/bulk` for multiple verified vacancies.
4. Use only vacancy details from the actual official notification. The application URL must be HTTPS and must be the specific official application/notice URL, not just a generic portal homepage.
5. The dashboard and Search Jobs page then show only active, profile-compatible records. Expired dated listings are hidden.

A blank import example is provided in `admin_vacancy_import_template.json`. Never use made-up values as vacancy data.
