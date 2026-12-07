# Test Report

## Environment
- Frontend: Vite production build
- Backend: Django 5.2 / Django REST Framework
- Database: Local SQLite
- Test date: 2026-12-07

## Actual results

| Test | Result | Evidence |
|---|---:|---|
| API health | Pass | `{"status":"ok","service":"FounderConnect AI"}` |
| Django system check | Pass | No issues found |
| Startup retrieval | Pass | 10 records returned |
| Recommendation retrieval | Pass | 10 ranked founder records returned |
| Email generation | Pass | Subject and personalised body returned; 640-character sample body |
| Frontend production build | Pass | Vite completed successfully |
| Synthetic profile creation | Pass | Session profile saved under name `Synthetic Candidate` |
| Synthetic PDF upload | Pass | Name and email extracted from an in-memory PDF |
| Outreach create | Pass | Draft record created and returned |
| Test-send preview | Pass | Returned `preview_only` with `delivered=false` when SMTP is unconfigured |
| Cross-session ownership | Implemented | Profile and outreach records are associated with a Django session key |
| Profile page live verification | Pass | Profile fields, skill tags and array values render correctly after normalization |
| Discover page live verification | Pass | Startup cards and source links render in the responsive browser UI |
| Sidebar live verification | Pass | PascalCase icon components render; no lowercase React component warnings |
| Vercel frontend deployment | Pass | https://founderconnect-ai.vercel.app returned HTTP 200 |
| Vercel API health deployment | Pass | https://founderconnect-api.vercel.app/api/health/ returned `{"status":"ok","service":"FounderConnect AI"}` |
