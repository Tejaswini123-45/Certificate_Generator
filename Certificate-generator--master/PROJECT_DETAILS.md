# PROJECT_DETAILS.md

> Factual inventory of this repository. Raw facts only, cited to file paths. Where a fact is deduced from usage rather than stated, it is marked `(inferred)`. Where a fact cannot be determined from the code, it is marked `Not found in code`.

---

## 1. Identity

- **Name:** CertFlow AI. Backend API title `CertFlow AI API` ([backend/app/main.py:35](backend/app/main.py#L35)); frontend package name `certflow-ai-frontend` ([frontend/package.json:2](frontend/package.json#L2)).
- **One-line purpose:** "Certificate Generation SaaS Platform - Production Ready" ([backend/app/main.py:36](backend/app/main.py#L36)). Tagline "Generate. Verify. Deliver." ([frontend/src/pages/LandingPage.jsx:14](frontend/src/pages/LandingPage.jsx#L14)).
- **README:** No top-level `README.md` is tracked. Untracked docs exist: `START_HERE.md`, `SYSTEM_STATUS.md`, `ADMIN_CREDENTIALS.md` (all untracked per git status).
- **License:** Not found in code (no LICENSE file).
- **Version:** Backend `1.0.0` ([backend/app/main.py:37](backend/app/main.py#L37)); frontend `1.0.0` ([frontend/package.json:4](frontend/package.json#L4)).
- **Primary languages:** Python (backend, FastAPI) and JavaScript/JSX (frontend, React). Backend `backend/app` totals ~2,318 lines of Python; counted frontend source ~856 lines of JS/JSX/CSS.
- **Tracked files:** 50 files (`git ls-files`).

---

## 2. Repo structure

```
.
├── .gitignore                      # ignores venv, node_modules, dist, .env, __pycache__
├── assets/
│   └── logo.png                    # project logo (97 KB)
├── cert_config.json                # standalone certificate config + sample participants list
├── certificate_template.png        # sample certificate template image (3.9 KB)
├── docker-compose.yml              # backend + frontend + redis + nginx services
├── run_dev.py                      # dev runner: starts backend (uvicorn) + frontend (vite)
├── setup.py                        # dev setup: creates venv, installs deps, makes dirs
├── backend/
│   ├── .env.example                # sample environment variables
│   ├── Dockerfile                  # python:3.11-slim image for the API
│   ├── requirements.txt            # Python dependencies
│   └── app/
│       ├── __init__.py
│       ├── main.py                 # FastAPI app, middleware, routers, lifespan
│       ├── config.py               # Pydantic Settings (env config)
│       ├── database.py             # Motor/MongoDB connection + mock fallback
│       ├── database_mock.py        # file-backed in-memory mock DB
│       ├── agents/
│       │   └── participant_processor.py   # LangGraph + Groq Excel-processing workflow (NOT wired in)
│       ├── middleware/
│       │   ├── auth_middleware.py  # JWT + password hashing + admin dependency
│       │   ├── error_handler.py    # exception handlers
│       │   ├── rate_limiter.py     # slowapi limiter
│       │   └── security.py         # input validation/sanitization helpers
│       ├── models/
│       │   ├── admin.py            # Admin Pydantic models + Token models
│       │   ├── event.py            # Event + CertificateConfig models
│       │   ├── participant.py      # Participant models + status enum
│       │   └── token.py            # claim Token models + status enum
│       ├── routes/
│       │   ├── __init__.py
│       │   ├── auth.py             # /auth register, login, me
│       │   ├── events.py           # /events CRUD + template upload
│       │   ├── participants.py     # /participants add/bulk/excel/list/resend
│       │   ├── certificates.py     # /certificates claim/verify/check-status
│       │   └── ai_insights.py      # /ai-insights (router defined, NOT registered)
│       └── services/
│           ├── certificate_generator.py   # Pillow-based image text rendering
│           ├── email_service.py    # AgentMail HTTP email sender
│           └── token_service.py    # one-time claim token create/validate/use
└── frontend/
    ├── Dockerfile                  # node:18-alpine build + vite preview
    ├── index.html                  # Vite HTML entry, loads Inter font
    ├── package.json                # React/Vite deps + scripts
    ├── package-lock.json
    ├── postcss.config.js           # tailwind + autoprefixer
    ├── tailwind.config.js          # purple/accent theme, Inter font
    ├── vite.config.js              # port 5173, /api proxy to :8000
    └── src/
        ├── main.jsx                # React root render
        ├── App.jsx                 # router + routes + Toaster
        ├── index.css               # Tailwind layers + component classes
        ├── pages/
        │   ├── LandingPage.jsx     # marketing landing page
        │   ├── AdminLogin.jsx      # admin login form
        │   ├── AdminDashboard.jsx  # events + participants management UI
        │   ├── ParticipantClaim.jsx# email + event ID claim form
        │   └── VerifyEmail.jsx     # token verify + certificate download
        ├── services/
        │   └── api.js              # axios client + API method wrappers
        └── store/
            └── authStore.js        # Zustand auth state (token in localStorage)
```

**Untracked (present on disk, not committed) — from git status:**
- `ADMIN_CREDENTIALS.md`, `START_HERE.md`, `SYSTEM_STATUS.md` — operational docs.
- `test_api.py`, `test_complete_flow.py` — test scripts at repo root.
- `backend/mock_data_admins.json`, `backend/mock_data_events.json`, `backend/mock_data_participants.json` — mock DB persistence files (runtime-generated).
- `backend/uploads/` — uploaded templates (contains 2 PNG files under `templates/`).

---

## 3. Tech stack & dependencies

### Backend (Python)
Declared in [backend/requirements.txt](backend/requirements.txt):

| Package | Version | Use |
|---|---|---|
| fastapi | 0.109.0 | Web framework / API ([backend/app/main.py:1](backend/app/main.py#L1)) |
| uvicorn[standard] | 0.27.0 | ASGI server (run command) |
| motor | 3.6.0 | Async MongoDB driver ([backend/app/database.py:1](backend/app/database.py#L1)) |
| pymongo | 4.9.0 | MongoDB driver / BSON `ObjectId` |
| pydantic | 2.13.3 | Data models/validation |
| pydantic[email] | 2.13.3 | `EmailStr` validation |
| email-validator | 2.3.0 | Email validation backend for Pydantic |
| pydantic-settings | 2.1.0 | Env-driven settings ([backend/app/config.py:1](backend/app/config.py#L1)) |
| python-jose[cryptography] | 3.3.0 | JWT encode/decode ([backend/app/middleware/auth_middleware.py:3](backend/app/middleware/auth_middleware.py#L3)) |
| passlib[bcrypt] | 1.7.4 | Listed; **not used** — auth uses `hashlib.sha256` instead ([backend/app/middleware/auth_middleware.py:19](backend/app/middleware/auth_middleware.py#L19)) |
| python-multipart | 0.0.6 | Form/file upload parsing |
| Pillow | 10.2.0 | Certificate image generation ([backend/app/services/certificate_generator.py:1](backend/app/services/certificate_generator.py#L1)) |
| requests | 2.31.0 | HTTP client for AgentMail ([backend/app/services/email_service.py:1](backend/app/services/email_service.py#L1)) |
| openpyxl | 3.1.2 | Excel engine for pandas `read_excel` (inferred) |
| pandas | 2.2.0 | Excel parsing ([backend/app/routes/participants.py:6](backend/app/routes/participants.py#L6)) |
| python-dotenv | 1.0.0 | `.env` loading (inferred) |
| slowapi | 0.1.9 | Rate limiting ([backend/app/middleware/rate_limiter.py:1](backend/app/middleware/rate_limiter.py#L1)) |

**Imported but NOT declared in requirements.txt:**
- `langgraph` (StateGraph, END) — [backend/app/agents/participant_processor.py:8](backend/app/agents/participant_processor.py#L8)
- `langchain_groq` (ChatGroq) — [backend/app/agents/participant_processor.py:9](backend/app/agents/participant_processor.py#L9), [backend/app/routes/ai_insights.py:5](backend/app/routes/ai_insights.py#L5)
- `langchain` (HumanMessage, SystemMessage) — [backend/app/agents/participant_processor.py:10](backend/app/agents/participant_processor.py#L10), [backend/app/routes/ai_insights.py:6](backend/app/routes/ai_insights.py#L6)
- `bson` (ObjectId) — provided transitively by pymongo.

### Frontend (JavaScript)
Declared in [frontend/package.json](frontend/package.json):

| Package | Version | Use |
|---|---|---|
| react | ^18.2.0 | UI library |
| react-dom | ^18.2.0 | DOM renderer |
| react-router-dom | ^6.21.0 | Routing ([frontend/src/App.jsx:1](frontend/src/App.jsx#L1)) |
| axios | ^1.6.5 | HTTP client ([frontend/src/services/api.js:1](frontend/src/services/api.js#L1)) |
| zustand | ^4.4.7 | State store ([frontend/src/store/authStore.js:1](frontend/src/store/authStore.js#L1)) |
| react-hot-toast | ^2.4.1 | Toast notifications ([frontend/src/App.jsx:2](frontend/src/App.jsx#L2)) |
| lucide-react | ^0.309.0 | Icons |
| clsx | ^2.1.0 | Conditional classNames (declared) |

**Dev dependencies:** `@types/react ^18.2.48`, `@types/react-dom ^18.2.18`, `@vitejs/plugin-react ^4.2.1`, `autoprefixer ^10.4.16`, `postcss ^8.4.33`, `tailwindcss ^3.4.1`, `vite ^5.0.11`.

### Runtimes / images
- Backend Docker base: `python:3.11-slim` ([backend/Dockerfile:1](backend/Dockerfile#L1)).
- Frontend Docker base: `node:18-alpine` ([frontend/Dockerfile:1](frontend/Dockerfile#L1)).
- `setup.py` requires Python 3.8+ ([setup.py:106](setup.py#L106)) and Node.js 16+ ([setup.py:112](setup.py#L112)).

---

## 4. Entry points & run commands

- **Backend entry point:** `app.main:app` (FastAPI instance) run via uvicorn. Command: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000` ([run_dev.py:29](run_dev.py#L29), [backend/Dockerfile:24](backend/Dockerfile#L24)).
- **Frontend entry point:** `frontend/src/main.jsx` (loaded by `index.html`).
- **Frontend npm scripts** ([frontend/package.json:6-10](frontend/package.json#L6-L10)): `dev` → `vite`; `build` → `vite build`; `preview` → `vite preview`.
- **`setup.py`** ([setup.py](setup.py)): creates `backend/uploads/templates`, `backend/uploads/certificates`, `backend/logs`; creates Python venv and installs `requirements.txt`; runs `npm install` for frontend.
- **`run_dev.py`** ([run_dev.py](run_dev.py)): launches backend (uvicorn from `backend/venv`) then frontend (`npm run dev`); expects `backend/venv` and `frontend/node_modules` to exist.
- **Docker / compose** ([docker-compose.yml](docker-compose.yml)): `docker-compose up` builds and runs four services — `backend` (8000), `frontend` (5173), `redis` (7-alpine, 6379), `nginx` (alpine, 80/443). `nginx` mounts `./nginx.conf` and `./ssl` — **neither file exists in the repo** (Not found in code).
- **Frontend Docker run:** `npm run preview -- --host 0.0.0.0 --port 5173` ([frontend/Dockerfile:21](frontend/Dockerfile#L21)).

---

## 5. Configuration & environment

### Backend settings ([backend/app/config.py](backend/app/config.py))
Loaded from `.env` (`env_file = ".env"`, case-insensitive). Fields:

| Setting | Env var | Default | Required? |
|---|---|---|---|
| `mongodb_url` | MONGODB_URL | — | Yes (no default) |
| `database_name` | DATABASE_NAME | `certflow_ai` | No |
| `secret_key` | SECRET_KEY | — | Yes |
| `algorithm` | ALGORITHM | `HS256` | No |
| `access_token_expire_minutes` | ACCESS_TOKEN_EXPIRE_MINUTES | `30` | No |
| `agentmail_api_key` | AGENTMAIL_API_KEY | — | Yes |
| `agentmail_from_email` | AGENTMAIL_FROM_EMAIL | — | Yes |
| `agentmail_from_name` | AGENTMAIL_FROM_NAME | `CertFlow AI` | No |
| `groq_api_key` | GROQ_API_KEY | — | **Yes (no default)** |
| `groq_model` | GROQ_MODEL | `llama-3.1-70b-versatile` | No |
| `frontend_url` | FRONTEND_URL | `http://localhost:5173` | No |
| `backend_url` | BACKEND_URL | `http://localhost:8000` | No |
| `token_expiry_minutes` | TOKEN_EXPIRY_MINUTES | `15` | No |
| `rate_limit_per_minute` | RATE_LIMIT_PER_MINUTE | `60` | No |

**Inconsistency (factual):** `groq_api_key` is required by `config.py` (no default) but `GROQ_API_KEY` is **not present** in [backend/.env.example](backend/.env.example), and `GROQ_API_KEY` is not in `docker-compose.yml` env list.

### `.env.example` contents ([backend/.env.example](backend/.env.example))
Defines: `MONGODB_URL` (Atlas SRV string with placeholder user/pass), `DATABASE_NAME=certflow_ai`, `SECRET_KEY` (placeholder), `ALGORITHM=HS256`, `ACCESS_TOKEN_EXPIRE_MINUTES=30`, `AGENTMAIL_API_KEY` (a literal `am_us_...` key string is committed in the example), `AGENTMAIL_FROM_EMAIL=noreply@certflow.ai`, `AGENTMAIL_FROM_NAME=CertFlow AI`, `FRONTEND_URL`, `BACKEND_URL`, `TOKEN_EXPIRY_MINUTES=15`, `RATE_LIMIT_PER_MINUTE=60`.

### Frontend env
- `VITE_API_URL` — API base URL, default `http://localhost:8000/api` ([frontend/src/services/api.js:4](frontend/src/services/api.js#L4)).
- Set to `http://localhost:8000/api` in docker-compose ([docker-compose.yml:30](docker-compose.yml#L30)).

### docker-compose backend env ([docker-compose.yml:10-16](docker-compose.yml#L10-L16))
`MONGODB_URL`, `DATABASE_NAME=certflow_ai`, `SECRET_KEY`, `AGENTMAIL_API_KEY`, `AGENTMAIL_FROM_EMAIL`, `FRONTEND_URL=http://localhost:5173`.

### Secrets location
- Expected in `backend/.env` (git-ignored via [.gitignore:7](.gitignore#L7)). `.env.example` provides the template (and embeds a real-looking AgentMail key value).
- `SECRET_KEY` used for JWT signing ([backend/app/middleware/auth_middleware.py:46](backend/app/middleware/auth_middleware.py#L46)).

### Feature flags
- AI features disabled via commented-out code, not config flags: `app.include_router(ai_insights.router ...)` is commented ([backend/app/main.py:65](backend/app/main.py#L65)); AI processor import/usage commented in participants route ([backend/app/routes/participants.py:17-26](backend/app/routes/participants.py#L17-L26), [:139-146](backend/app/routes/participants.py#L139-L146)).

---

## 6. Architecture facts

- **Two-tier app:** React SPA frontend (Vite) + FastAPI backend, communicating over REST/JSON. Frontend dev server proxies `/api` → `http://localhost:8000` ([frontend/vite.config.js:8-13](frontend/vite.config.js#L8-L13)); axios base URL is `http://localhost:8000/api` ([frontend/src/services/api.js:4](frontend/src/services/api.js#L4)).
- **Backend app assembly** ([backend/app/main.py](backend/app/main.py)): creates `FastAPI` with `lifespan` (connects to Mongo on startup, swallows failure), registers slowapi limiter, three exception handlers, CORS middleware, and includes four routers under prefix `/api`: `auth`, `events`, `participants`, `certificates`. The `ai_insights` router is **not** included (line 65 commented).
- **Module responsibilities:**
  - `routes/*` — HTTP handlers, depend on `get_database` and (for admin routes) `get_current_active_admin`.
  - `services/token_service.py` — claim token lifecycle (create/validate/mark used).
  - `services/certificate_generator.py` — renders name onto template image with Pillow.
  - `services/email_service.py` — sends email via AgentMail REST API.
  - `middleware/*` — auth (JWT), rate limiting, error handling, input sanitization.
  - `models/*` — Pydantic request/response/in-DB schemas.
  - `agents/participant_processor.py` — standalone LangGraph workflow, **not imported anywhere active** (import commented out).
- **DB access pattern:** every route depends on `get_database` ([backend/app/database.py:11](backend/app/database.py#L11)), which returns the real Mongo DB or falls back to a file-backed mock (`database_mock.py`) if connection fails.
- **Connections out:** HTTP POST to AgentMail `https://api.agentmail.io/v1/send` ([backend/app/services/email_service.py:14,82](backend/app/services/email_service.py#L14)); (when enabled) Groq LLM via `langchain_groq.ChatGroq.ainvoke`.

---

## 7. Data layer

- **DB engine:** MongoDB (via Motor async driver, MongoDB Atlas SRV connection string). A file-backed mock DB is the fallback ([backend/app/database_mock.py](backend/app/database_mock.py)).
- **Mock DB:** `MockCollection` persists each collection to `mock_data_<name>.json` in the working dir; supports `find_one`, `insert_one`, `insert_many`, `update_one` (`$set`, `$inc`), and a chainable `find().sort().limit().to_list()` (sort/limit are no-ops) ([backend/app/database_mock.py:10-122](backend/app/database_mock.py#L10-L122)). Mock files present: `mock_data_admins.json`, `mock_data_events.json`, `mock_data_participants.json`.
- **No ODM/migrations:** collections are accessed by attribute (`db.admins`, `db.events`, etc.); no schema migrations or index definitions found in code.

### Collections / entities

**admins** (model [backend/app/models/admin.py](backend/app/models/admin.py); written in [backend/app/routes/auth.py:60-67](backend/app/routes/auth.py#L60-L67)):
- `_id` (ObjectId/str), `email` (EmailStr, unique by check), `full_name` (str), `organization` (str|null), `hashed_password` (str, SHA-256 hex), `created_at` (datetime), `is_active` (bool, default True).

**events** (model [backend/app/models/event.py](backend/app/models/event.py); written in [backend/app/routes/events.py:26-35](backend/app/routes/events.py#L26-L35)):
- `_id`, `name` (str), `description` (str|null), `event_date` (datetime|null), `admin_id` (str), `template_url` (str|null), `certificate_config` (object, see below), `total_participants` (int, default 0), `claimed_count` (int, default 0), `created_at`, `updated_at`.

**CertificateConfig** (embedded; [backend/app/models/event.py:6-15](backend/app/models/event.py#L6-L15)):
- `name_x` (int=500), `name_y` (int=400), `font_size` (int=60), `font_family` (str="Arial"), `font_weight` (str="Regular"), `is_italic` (bool=False), `font_color` (tuple[int,int,int]=(0,0,0)), `stroke_width` (int=0), `stroke_color` (tuple=(0,0,0)).

**participants** (model [backend/app/models/participant.py](backend/app/models/participant.py); written in [backend/app/routes/participants.py:52-56](backend/app/routes/participants.py#L52-L56)):
- `_id`, `email` (EmailStr), `registered_name` (str), `event_id` (str), `display_name` (str|null), `status` (enum `pending`/`claimed`, default `pending`), `token` (str|null), `token_expiry` (datetime|null), `claimed_at` (datetime|null), `certificate_url` (str|null), `created_at`.

**tokens** (model [backend/app/models/token.py](backend/app/models/token.py); written in [backend/app/services/token_service.py:29-37](backend/app/services/token_service.py#L29-L37)):
- `_id`, `token` (str, `secrets.token_urlsafe(32)`), `participant_id` (str), `event_id` (str), `status` (enum `active`/`used`/`expired`, default `active`), `created_at`, `expires_at`, `used_at` (datetime|null).

**processing_logs** (no Pydantic model; written by the AI agent [backend/app/agents/participant_processor.py:359-372](backend/app/agents/participant_processor.py#L359-L372); read by ai_insights [backend/app/routes/ai_insights.py:128,167](backend/app/routes/ai_insights.py#L128)):
- `event_id`, `processed_at`, `total_rows`, `valid_count`, `duplicate_count`, `error_count`, `errors` (list), `ai_suggestions` (list), `processing_summary` (str), `status` (str). Only written by the disabled agent path.

### Relationships
- `events.admin_id` → `admins._id` (ownership; enforced in every event/participant query).
- `participants.event_id` → `events._id` (stored as string).
- `tokens.participant_id` → `participants._id`; `tokens.event_id` → `events._id`.

---

## 8. API surface

Base prefix `/api` (added in `main.py`). All admin-scoped routes require a bearer JWT via `get_current_active_admin`.

### Auth — [backend/app/routes/auth.py](backend/app/routes/auth.py) (prefix `/api/auth`)
| Method | Path | Handler | Auth | Purpose |
|---|---|---|---|---|
| POST | `/api/auth/register` | `register_admin` ([:25](backend/app/routes/auth.py#L25)) | public, rate `5/minute` | Create admin (validates email/password, sanitizes name/org) |
| POST | `/api/auth/login` | `login` ([:89](backend/app/routes/auth.py#L89)) | public, rate `10/minute` | OAuth2 password login → JWT |
| GET | `/api/auth/me` | `get_current_admin_info` ([:135](backend/app/routes/auth.py#L135)) | admin | Return current admin |

### Events — [backend/app/routes/events.py](backend/app/routes/events.py) (prefix `/api/events`)
| Method | Path | Handler | Purpose |
|---|---|---|---|
| POST | `/api/events/` | `create_event` ([:20](backend/app/routes/events.py#L20)) | Create event for current admin |
| GET | `/api/events/` | `list_events` ([:55](backend/app/routes/events.py#L55)) | List admin's events (limit 100) |
| GET | `/api/events/{event_id}` | `get_event` ([:66](backend/app/routes/events.py#L66)) | Get one event |
| PATCH | `/api/events/{event_id}` | `update_event` ([:83](backend/app/routes/events.py#L83)) | Partial update |
| POST | `/api/events/{event_id}/template` | `upload_template` ([:105](backend/app/routes/events.py#L105)) | Upload PNG/JPG template to `uploads/templates/` |
| DELETE | `/api/events/{event_id}` | `delete_event` ([:130](backend/app/routes/events.py#L130)) | Delete event (204) |

### Participants — [backend/app/routes/participants.py](backend/app/routes/participants.py) (prefix `/api/participants`)
| Method | Path | Handler | Purpose |
|---|---|---|---|
| POST | `/api/participants/` | `add_participant` ([:29](backend/app/routes/participants.py#L29)) | Add one participant (dup check) |
| POST | `/api/participants/bulk` | `add_participants_bulk` ([:70](backend/app/routes/participants.py#L70)) | Add many participants |
| POST | `/api/participants/upload-excel` | `upload_excel` ([:116](backend/app/routes/participants.py#L116)) | Excel import (AI path commented; basic pandas processing used). Requires `email` + `name` columns. `event_id` is a **query param** |
| POST | `/api/participants/upload-excel-basic` | `upload_excel_basic` ([:208](backend/app/routes/participants.py#L208)) | Excel import without AI; reads via `BytesIO` |
| GET | `/api/participants/event/{event_id}` | `list_participants` ([:273](backend/app/routes/participants.py#L273)) | List participants for event (limit 1000) |
| POST | `/api/participants/resend-email/{participant_id}` | `resend_verification` ([:293](backend/app/routes/participants.py#L293)) | Regenerate token + send email |

### Certificates — [backend/app/routes/certificates.py](backend/app/routes/certificates.py) (prefix `/api/certificates`)
| Method | Path | Handler | Auth | Purpose |
|---|---|---|---|---|
| POST | `/api/certificates/claim` | `claim_certificate` ([:19](backend/app/routes/certificates.py#L19)) | public | Look up participant, create token, email claim link |
| POST | `/api/certificates/verify` | `verify_and_generate` ([:81](backend/app/routes/certificates.py#L81)) | public | Validate token, generate cert PNG (StreamingResponse), mark claimed |
| GET | `/api/certificates/check-status/{email}/{event_id}` | `check_claim_status` ([:152](backend/app/routes/certificates.py#L152)) | public | Return claim status |

### AI Insights — [backend/app/routes/ai_insights.py](backend/app/routes/ai_insights.py) (prefix `/api/ai-insights`) — **router NOT registered** ([backend/app/main.py:65](backend/app/main.py#L65))
| Method | Path | Handler | Purpose |
|---|---|---|---|
| GET | `/api/ai-insights/event/{event_id}` | `get_event_insights` ([:83](backend/app/routes/ai_insights.py#L83)) | LLM insights for an event |
| GET | `/api/ai-insights/processing-analysis` | `get_processing_analysis` ([:118](backend/app/routes/ai_insights.py#L118)) | LLM analysis of processing logs |
| GET | `/api/ai-insights/dashboard-summary` | `get_dashboard_summary` ([:153](backend/app/routes/ai_insights.py#L153)) | LLM executive summary + metrics |

### Root — [backend/app/main.py](backend/app/main.py)
| Method | Path | Purpose |
|---|---|---|
| GET | `/` | API metadata ([:67](backend/app/main.py#L67)) |
| GET | `/health` | Health check `{"status":"healthy"}` ([:75](backend/app/main.py#L75)) |

### Frontend API client wrappers — [frontend/src/services/api.js](frontend/src/services/api.js)
`authAPI` (register/login/getMe), `eventAPI` (create/list/get/update/delete/uploadTemplate), `participantAPI` (add/bulkAdd/uploadExcel/list/resendEmail), `certificateAPI` (claim/verify/checkStatus), `aiAPI` (getEventInsights/getProcessingAnalysis/getDashboardSummary — calls the unregistered routes).

### External/third-party APIs called
- **AgentMail** — `POST https://api.agentmail.io/v1/send`, Bearer auth ([backend/app/services/email_service.py:14,76-86](backend/app/services/email_service.py#L76-L86)).
- **Groq** (via `langchain_groq.ChatGroq`) — model default `llama-3.1-70b-versatile` ([backend/app/config.py:21](backend/app/config.py#L21)); used in `ai_insights.py` and `participant_processor.py` (both currently inactive).
- **MongoDB Atlas** — via Motor connection string.
- **Google Fonts** — Inter font loaded in [frontend/index.html:7-9](frontend/index.html#L7-L9).

---

## 9. Authentication & authorization

- **Scheme:** OAuth2 password flow + JWT bearer. `OAuth2PasswordBearer(tokenUrl="/api/auth/login")` ([backend/app/middleware/auth_middleware.py:13](backend/app/middleware/auth_middleware.py#L13)).
- **JWT:** signed with `SECRET_KEY` and `HS256` ([backend/app/middleware/auth_middleware.py:46](backend/app/middleware/auth_middleware.py#L46)); token payload includes `sub` (email), `exp`, `iat`, `type="access_token"`; default expiry 30 min ([backend/app/config.py:11](backend/app/config.py#L11)).
- **Token validation:** `get_current_admin` decodes JWT, checks `type == "access_token"`, loads admin by email ([backend/app/middleware/auth_middleware.py:49-76](backend/app/middleware/auth_middleware.py#L49-L76)); `get_current_active_admin` additionally checks `is_active` ([:78-84](backend/app/middleware/auth_middleware.py#L78-L84)).
- **Password hashing:** `hashlib.sha256(password).hexdigest()` — **not** bcrypt; functions are explicitly commented "Simple SHA256 hash for testing (not production-ready)" ([backend/app/middleware/auth_middleware.py:15-29](backend/app/middleware/auth_middleware.py#L15-L29)). `passlib[bcrypt]` is in requirements but unused.
- **Enforcement points:** all `events`, `participants` routes and `auth/me` require `get_current_active_admin`. Authorization is ownership-based: queries always filter `admin_id == current_admin.id`. `certificates/*` endpoints are public (no auth) — secured instead by one-time emailed tokens.
- **Frontend auth:** JWT stored in `localStorage` under `token` ([frontend/src/store/authStore.js:6](frontend/src/store/authStore.js#L6)); axios request interceptor attaches `Authorization: Bearer` ([frontend/src/services/api.js:11-20](frontend/src/services/api.js#L11-L20)); response interceptor redirects to `/admin/login` on 401 ([frontend/src/services/api.js:23-32](frontend/src/services/api.js#L23-L32)); `ProtectedRoute` gates `/admin/dashboard` ([frontend/src/App.jsx:12-15](frontend/src/App.jsx#L12-L15)).

---

## 10. Core logic

| Function | File | What it does |
|---|---|---|
| `CertificateGenerator.generate` | [backend/app/services/certificate_generator.py:28](backend/app/services/certificate_generator.py#L28) | Copies template image, computes centered text width via `textbbox`, draws name (optional stroke), returns PNG bytes |
| `CertificateGenerator._get_font` | [backend/app/services/certificate_generator.py:19](backend/app/services/certificate_generator.py#L19) | Loads a TrueType font from fallback list (`arial.ttf`, DejaVu, Helvetica) else default bitmap font |
| `TokenService.generate_token` | [backend/app/services/token_service.py:13](backend/app/services/token_service.py#L13) | `secrets.token_urlsafe(32)` random token |
| `TokenService.create_token` | [backend/app/services/token_service.py:18](backend/app/services/token_service.py#L18) | Persists token doc with `expires_at = now + token_expiry_minutes` |
| `TokenService.validate_token` | [backend/app/services/token_service.py:44](backend/app/services/token_service.py#L44) | Rejects missing/used/expired tokens; marks expired ones |
| `TokenService.mark_token_used` | [backend/app/services/token_service.py:71](backend/app/services/token_service.py#L71) | Sets status `used` + `used_at` |
| `EmailService.send_verification_email` | [backend/app/services/email_service.py:16](backend/app/services/email_service.py#L16) | Builds HTML claim email with link `{frontend_url}/verify?token=...`, POSTs to AgentMail; returns `status_code == 200` |
| `claim_certificate` | [backend/app/routes/certificates.py:19](backend/app/routes/certificates.py#L19) | Validates participant + not-claimed, creates token, stores on participant, sends email |
| `verify_and_generate` | [backend/app/routes/certificates.py:81](backend/app/routes/certificates.py#L81) | Validates token, generates cert, marks token used + participant claimed, `$inc claimed_count`, streams PNG |
| `SecurityMiddleware.validate_email` | [backend/app/middleware/security.py:10](backend/app/middleware/security.py#L10) | Regex email check |
| `SecurityMiddleware.sanitize_string` | [backend/app/middleware/security.py:16](backend/app/middleware/security.py#L16) | Strips `<>"'` chars and truncates |
| `AIParticipantProcessor.process` (+ nodes) | [backend/app/agents/participant_processor.py:377](backend/app/agents/participant_processor.py#L377) | LangGraph 8-node workflow: parse_excel → ai_data_analysis → clean_data → detect_duplicates → ai_quality_check → insert_to_db → send_emails → generate_summary. **Currently unused** (imports commented out) |

---

## 11. Background / async work

- **No queues, cron, or task runners** found (Celery/RQ/APScheduler absent). `redis` is declared in docker-compose ([docker-compose.yml:35-39](docker-compose.yml#L35-L39)) but **nothing in the code connects to Redis** (Not found in code).
- **No websockets/streaming** except `StreamingResponse` returning the generated certificate PNG ([backend/app/routes/certificates.py:143](backend/app/routes/certificates.py#L143)).
- All route handlers are `async`; email send uses a synchronous `requests.post` inside an async function ([backend/app/services/email_service.py:81](backend/app/services/email_service.py#L81)).
- **LangGraph workflow** ([backend/app/agents/participant_processor.py](backend/app/agents/participant_processor.py)) defines a multi-step async pipeline but is not invoked from any active route.

---

## 12. Tests

- **No formal test framework configured** (no pytest config, no CI). Tests are standalone scripts using `requests` against a running server.
- **Root scripts (untracked):**
  - `test_api.py` ([test_api.py](test_api.py)) — 6 checks: health, admin registration, login, get-admin-info, create-event, list-events. Custom pass/fail printing; targets `http://localhost:8000`.
  - `test_complete_flow.py` (untracked, ~15.9 KB) — comprehensive end-to-end flow script (per `START_HERE.md`, "10/10 tests").
- **Coverage areas (by the scripts):** auth, event create/list. No unit tests for services, token logic, or certificate generation.

---

## 13. Build, CI/CD & deployment

- **Dockerfiles:** backend ([backend/Dockerfile](backend/Dockerfile)) installs gcc + pip deps, creates upload dirs, runs uvicorn on 8000; frontend ([frontend/Dockerfile](frontend/Dockerfile)) runs `npm ci --only=production`, `npm run build`, serves with `vite preview`.
- **Compose:** [docker-compose.yml](docker-compose.yml) — services `backend`, `frontend`, `redis`, `nginx`; `restart: unless-stopped`; backend mounts `./backend/uploads`. **Missing referenced files:** `nginx.conf`, `./ssl` (Not found in code).
- **CI/CD:** None found (no `.github/`, GitLab CI, Jenkins, etc.).
- **IaC:** None found.
- **Hosting indicators:** MongoDB Atlas (SRV string in `.env.example`); AgentMail SaaS; otherwise self-hosted via Docker. No cloud provider config files found.
- **Environment stages:** Only local/dev settings present; production noted aspirationally in titles/comments. CORS allows `frontend_url` plus `localhost:5173`/`5174` ([backend/app/main.py:51-57](backend/app/main.py#L51-L57)).

---

## 14. Observability

- **Logging:** Python `logging` used only in the global error handler ([backend/app/middleware/error_handler.py:8,40](backend/app/middleware/error_handler.py#L8)); elsewhere `print()` statements (e.g., DB connection [backend/app/database.py:27-37](backend/app/database.py#L27-L37), email errors [backend/app/services/email_service.py:91](backend/app/services/email_service.py#L91)).
- **Error tracking:** No Sentry/etc. Three FastAPI exception handlers convert errors to JSON ([backend/app/middleware/error_handler.py](backend/app/middleware/error_handler.py)).
- **Monitoring/metrics:** Only the `/health` endpoint. No Prometheus/metrics instrumentation found.

---

## 15. Performance / scale features

- **Rate limiting:** slowapi global default `{rate_limit_per_minute}/minute` ([backend/app/middleware/rate_limiter.py:10-13](backend/app/middleware/rate_limiter.py#L10-L13)); per-route limits on register (`5/minute`) and login (`10/minute`) ([backend/app/routes/auth.py:24,88](backend/app/routes/auth.py#L24)).
- **Pagination/limits:** fixed `to_list` caps — events 100, participants 1000, insights 50, logs 20 — but no offset/cursor pagination.
- **Caching:** `functools.lru_cache` on `get_settings` ([backend/app/config.py:35](backend/app/config.py#L35)). No response/data caching. Redis declared but unused.
- **Indexing:** No DB index definitions in code.
- **Batching:** `insert_many` for bulk participant inserts ([backend/app/routes/participants.py:102,179,256](backend/app/routes/participants.py#L102)).

---

## 16. Code-quality signals

- **Linters/formatters/type-checkers:** None configured (no ESLint, Prettier, ruff, flake8, mypy, black config files found).
- **Type hints:** Python type hints and Pydantic models used throughout backend; TypeScript types declared as devDeps but frontend is `.jsx` (no `tsconfig.json`, no `.ts`/`.tsx` files).
- **TODO/FIXME/HACK comments:** No literal `TODO`/`FIXME`/`HACK` tags found. Disabled-feature markers:
  - "Temporarily disabled AI insights due to dependency conflicts" — [backend/app/main.py:64](backend/app/main.py#L64)
  - "Temporarily disabled AI processor due to dependency conflicts" — [backend/app/routes/participants.py:17](backend/app/routes/participants.py#L17), [:21](backend/app/routes/participants.py#L21)
  - "Temporarily disabled AI processing - using basic Excel processing" — [backend/app/routes/participants.py:139](backend/app/routes/participants.py#L139)
- **Self-documented non-production code:** SHA-256 password hashing explicitly labeled "not production-ready" ([backend/app/middleware/auth_middleware.py:18,28](backend/app/middleware/auth_middleware.py#L18)).
- **Duplication:** `upload_excel` and `upload_excel_basic` contain near-identical pandas logic ([backend/app/routes/participants.py:116-205, 208-270](backend/app/routes/participants.py#L116-L205)).

---

## 17. Metrics / data present

- **Sample/runtime data files (untracked):**
  - `backend/mock_data_admins.json` (~2.3 KB) — multiple `Test Admin` records (`admin_<timestamp>@certflow.ai`), all sharing one SHA-256 password hash.
  - `backend/mock_data_events.json` (~3.8 KB) — `Test Event 2024` records.
  - `backend/mock_data_participants.json` (~0.4 KB) — `John Doe` test participants, status `pending`.
- **Uploaded templates:** 2 PNGs under `backend/uploads/templates/` (prefixed `69e7ce6c40d136f1ca166dd9_`).
- **`cert_config.json`** ([cert_config.json](cert_config.json)) — standalone config: `name_x=500, name_y=400, font_size=76, font_weight=Bold, stroke_width=3`, `participants: ["f","ghx","dd","hh","hhl"]`, `template_path: certificate_template.png`. (Not referenced by backend code — appears to belong to a separate/earlier desktop tool.)
- **Benchmarks:** None found in code.

---

## 18. Git facts

- **Commit count:** 1 (`git rev-list --count HEAD`).
- **Only commit:** `b660ca4 Initial commit (excluding venv)`.
- **Contributors:** 1 — `KARTHIK-BATTIPROLU` (git user `KARTHIK-BATTIPROLU`, email from config `plikitha_csb233239@mgit.ac.in`).
- **Last commit date:** 2026-04-21 22:41:37 +0530.
- **Current branch:** `master` (also the main branch).
- **Working tree (uncommitted):** 6 tracked files modified — `backend/app/main.py`, `backend/app/models/participant.py`, `backend/app/routes/auth.py`, `backend/app/routes/events.py`, `backend/app/routes/participants.py`, `frontend/src/services/api.js` (36 insertions, 16 deletions). Untracked: `ADMIN_CREDENTIALS.md`, `START_HERE.md`, `SYSTEM_STATUS.md`, `test_api.py`, `test_complete_flow.py`, `backend/mock_data_*.json`, `backend/uploads/`.

---

## 19. Unknowns (not determinable from code)

- The actual deployment target/host (no cloud config or CI present).
- `nginx.conf` and `./ssl` contents — referenced by docker-compose but absent from the repo.
- Whether `GROQ_API_KEY` is provisioned anywhere at runtime (required by `config.py` but absent from `.env.example` and compose) — and thus whether the app currently boots with the default `Settings()` without a real `.env`.
- The intended resolution of the "dependency conflicts" that disabled the AI/LangGraph features; the precise versions of `langgraph`/`langchain`/`langchain_groq` expected (none pinned in `requirements.txt`).
- Origin/ownership of `cert_config.json` + `certificate_template.png` at repo root (appear unrelated to the FastAPI/React app's runtime).
- Contents of `test_complete_flow.py`, `SYSTEM_STATUS.md`, `ADMIN_CREDENTIALS.md` beyond what `START_HERE.md` summarizes (claimed "10/10 tests"; default admin `admin@certflow.ai` / `Admin123!`).
- Whether the seeded/default admin (`admin@certflow.ai`) is created by a script or only manually via the register endpoint.
- Real production secrets (`SECRET_KEY`, Mongo credentials) — expected in git-ignored `backend/.env`.
- Frontend has no Event ID discovery UI for participants (claim form requires a manually entered `event_id`); how organizers distribute event IDs is not specified in code.
