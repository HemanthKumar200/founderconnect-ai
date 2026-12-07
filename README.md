# FounderConnect AI

## Demo
- Frontend: https://founderconnect-ai.vercel.app
- API health: https://founderconnect-api.vercel.app/api/health/

FounderConnect AI is an evidence-based cold-outreach workspace for students and early-career candidates who want to discover relevant Indian startup founders.

## Features
- PDF resume upload and manual profile editing
- Ten sourced Indian startup records and founder profiles
- Dynamic founder relevance ranking with explanations
- Tone and purpose-aware email drafting
- Editable subject and body, copy, download and draft saving
- Safe test-email preview and configured-recipient restriction
- Outreach tracker and session-owned profile data

## Architecture
- React/Vite frontend
- Django REST Framework backend
- SQLite local database; Neon PostgreSQL through `DATABASE_URL`
- PyMuPDF for in-memory PDF text extraction
- Vercel static frontend plus Python serverless entry point

## Local setup
```powershell
cd frontend
npm install
npm run dev

# In another terminal
cd backend
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py seed_startups
py manage.py runserver 127.0.0.1:8001
```

Update `frontend/vite.config.js` if the backend host or port changes.

## Environment
Copy `.env.example` to `.env`. Django reads `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, CORS values and optional SMTP settings.

## Database
```powershell
cd backend
py manage.py makemigrations
py manage.py migrate
py manage.py seed_startups
```

## API
- `GET /api/health/`
- `GET|POST /api/profile/`
- `POST /api/profile/parse-resume/`
- `GET /api/startups/`
- `GET /api/startups/{id}/`
- `GET /api/founders/`
- `GET /api/founders/{id}/`
- `POST /api/recommendations/`
- `POST /api/emails/generate/`
- `POST /api/emails/test-send/`
- `GET|POST /api/outreach/`
- `PATCH|DELETE /api/outreach/{id}/`
- `GET /api/dashboard/`

## Matching methodology
The score combines skill overlap 40%, industry relevance 25%, preferred role 20%, experience/project relevance 10%, and location relevance 5%. It is explicitly a relevance heuristic, not a hiring probability.

## Email verification
No founder mailbox is inferred or published. A missing or unknown address remains unknown. MX checks establish domain validity, not mailbox existence. Real-founder sending is disabled.

## Vercel
Set production environment variables in Vercel, use a Neon `DATABASE_URL`, and deploy from the repository root:
```powershell
npm.cmd install -g vercel
vercel login
vercel
```
Run migrations and seed records in a controlled deployment or migration environment; do not run migrations on every serverless request.

## Privacy and security
- Resumes are processed in memory and never saved
- Uploads are limited to PDF and 3 MB
- Session ownership restricts profile/outreach access in this implementation
- Test sending is restricted to `TEST_RECIPIENT_EMAIL`
- No credentials are stored in source code

## Known limitations
- Resume parsing is lexical and layout-sensitive
- Dataset contains 10 sourced records, prioritising verification over quantity
- SMTP connectivity and production database provisioning require external configuration
- Session ownership is not a complete multi-tenant authentication system
