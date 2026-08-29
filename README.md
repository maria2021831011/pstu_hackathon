# 💸 Money Movement

> A full-stack peer-to-peer digital wallet with smart spending analytics, audit-grade activity logging, and Bangladesh-localized time handling.

[![Status](https://img.shields.io/badge/status-active-success.svg)]()
[![Backend](https://img.shields.io/badge/backend-FastAPI-009688.svg)]()
[![Frontend](https://img.shields.io/badge/frontend-React%2019-61DAFB.svg)]()
[![Database](https://img.shields.io/badge/database-MongoDB-47A248.svg)]()
[![Auth](https://img.shields.io/badge/auth-JWT-orange.svg)]()
[![License](https://img.shields.io/badge/license-Internal-lightgrey.svg)]()

A production-grade money-movement platform built for the PSTU Hackathon. Combines secure money transfers, request-based payments, group collections, an **AI Smart Spending Assistant**, and a **BD-localized audit trail** — all in a single SPA.

---

## ✨ Highlights

| Feature | What it does |
| --- | --- |
| 🔐 **JWT Authentication** | Secure email/password login with protected routes |
| 💸 **Direct Transfers** | Send money to any registered user (atomic, idempotent) |
| 📨 **Money Requests** | Ask another user to pay you with a tracked status |
| 👥 **Group Requests** | Pool funds across multiple payers with per-participant tracking |
| 📊 **Transaction History** | Filterable wallet activity |
| 🔔 **Notifications** | In-app updates for incoming/outgoing events |
| 🤖 **AI Smart Spending Assistant** | Health score, top categories, monthly summary, unusual expenses, saving suggestions — pure deterministic analytics |
| 🧾 **Audit Log** | Every login, transfer, and request is recorded with UTC + Bangladesh time |
| 🇧🇩 **Bangladesh Timezone** | All timestamps anchored to Asia/Dhaka (UTC+6) |
| �� **Polished UI/UX** | Glass surfaces, gradients, full responsive layout, custom design tokens |

---

## 🏗️ Architecture

```
                          ┌─────────────────────────────────┐
                          │          React 19 SPA           │
                          │  Vite · React Router · Axios    │
                          └────────────────┬────────────────┘
                                           │  HTTPS (JWT)
                                           ▼
        ┌──────────────────────────────────────────────────────────┐
        │                   FastAPI Application                    │
        │  Routers: auth · users · accounts · transfers ·         │
        │           money-requests · group-requests ·             │
        │           transactions · ai · audit                     │
        └────────────────────────┬─────────────────────────────────┘
                                 │  PyMongo
                                 ▼
        ┌──────────────────────────────────────────────────────────┐
        │                    MongoDB Atlas                          │
        │  users · accounts · transactions · money_requests ·      │
        │  group_requests · notifications · audit_logs             │
        └──────────────────────────────────────────────────────────┘
```

### Project Structure

```text
money-movement/
├── backend/
│   ├── app/
│   │   ├── core/           # config, database, security
│   │   ├── dependencies/   # auth dependencies
│   │   ├── repositories/   # MongoDB access layer
│   │   ├── routers/        # FastAPI endpoints
│   │   ├── schemas/        # Pydantic models
│   │   ├── services/       # business logic
│   │   └── utils/          # timezone, helpers
│   ├── tests/
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/     # Layout, StatCard, AIInsights, ...
│   │   ├── context/        # AuthContext
│   │   ├── pages/          # Dashboard, Send, Request, ...
│   │   ├── services/       # API clients
│   │   └── utils/          # formatters, bdTime
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
└── README.md
```

---

## 🛠️ Tech Stack

### Backend
- **Python 3.11+** with FastAPI & Pydantic
- **MongoDB** via PyMongo (collections + indexed lookups)
- **JWT** auth via `python-jose`
- **bcrypt** for password hashing
- **Pydantic v2** schemas for request/response validation

### Frontend
- **React 19.2** + **React Router 7.18**
- **Vite 7** dev server / build tool
- **Axios** for HTTP with JWT interceptors
- Custom **CSS design system** (gradients, glass surfaces, motion timings)
- **Bangladesh-time aware** formatters

### Tooling
- Docker Compose for one-command bootstrap
- Uvicorn hot-reload for backend dev
- ESLint (frontend), pytest-ready backend

---

## 🚀 Getting Started

### Prerequisites

- Python **3.11+**
- Node.js **18+** & npm
- MongoDB instance (local or [Atlas](https://www.mongodb.com/atlas))

### 1. Clone & configure

```bash
git clone <your-repo-url>
cd money-movement
```

Create `backend/.env`:

```env
MONGODB_URI=mongodb+srv://<user>:<pass>@<cluster>.mongodb.net
DATABASE_NAME=money_movement
JWT_SECRET_KEY=replace-with-a-long-random-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### 2. Backend

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

- API → http://localhost:8000
- Swagger → http://localhost:8000/docs
- ReDoc → http://localhost:8000/redoc

### 3. Frontend

```bash
cd frontend
npm install
npm run dev -- --host
```

- UI → http://localhost:5173

### 4. Docker (alternative)

```bash
docker compose up --build
```

---

## 📡 API Reference

All endpoints are versioned under `/api/v1` and require JWT except `/auth/*`.

### Auth

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/auth/register` | Create account (audited) |
| `POST` | `/auth/login` | Issue JWT (audited, failure tracked) |

### Accounts & Users

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/accounts/me` | Current account + balance |
| `GET` | `/users/me` | Current user profile |
| `GET` | `/users` | User directory |

### Transfers & Transactions

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/transfers` | Send money (idempotency-key header, audited) |
| `GET` | `/transactions/history` | Paginated history |

### Money Requests

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/money-requests` | Create request (audited) |
| `GET` | `/money-requests` | List your requests |
| `POST` | `/money-requests/{id}/pay` | Pay a request (audited) |

### Group Requests

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/group-requests` | Create group pool |
| `GET` | `/group-requests` | List your group requests |
| `POST` | `/group-requests/{id}/pay` | Pay share |

### AI Insights

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/ai/insights` | Smart spending dashboard payload |

### Audit Log

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/audit/me?limit=50` | Your own activity log (BD + UTC timestamps) |

---

## 🤖 AI Smart Spending Assistant

Pure deterministic analytics on top of existing transaction data — **no external AI API**.

**Five insights computed every call:**

1. **Health Score (0–100)** — circular ring; weighted by net flow, spend/income ratio, anomalies
2. **Top Categories** — bar chart of where money is going (Transfers, Payments, ...)
3. **Monthly Summary** — last 3 months of spent/received/net
4. **Unusual Expenses** — median + 2× MAD statistical outlier detection
5. **Saving Suggestions** — rule-based actionable tips with estimated savings

**Why this design:**
- ⚡ Instant — no network latency
- 💸 Zero cost — no per-call API billing
- 🔌 Offline-safe — works without internet
- 🔒 Privacy-preserving — nothing leaves your backend

See `app/services/ai_insight_service.py` for the full algorithm.

---

## 🧾 Audit Logging

Every state-changing action is recorded into the `audit_logs` collection with:

| Field | Description |
| --- | --- |
| `user_id` | Subject of the action |
| `action` | e.g. `user.login`, `transfer.create`, `money_request.pay` |
| `resource` / `resource_id` | Target entity |
| `status` | `success` or `failure` |
| `ip` / `user_agent` | Request metadata |
| `metadata` | Action-specific JSON |
| `created_at_utc` | UTC timestamp |
| `created_at_bd` | Bangladesh time (UTC+6, Asia/Dhaka) |

> The audit logger **never** raises — logging failures are swallowed so business flows stay safe.

---

## ��🇩 Bangladesh Timezone Support

- `backend/app/utils/timezone.py` — `now_bd()`, `to_bd()`, `bd_isoformat()`
- `frontend/src/utils/bdTime.js` — `formatBDDateTime`, `bdRelativeTime`, `toBDDate`
- Every audit log stores both `created_at_utc` and `created_at_bd`
- `GET /audit/me` returns `server_time_bd` for client sync

Use `formatBDDateTime()` anywhere a user-visible timestamp is rendered.

---

## 🎨 Design System

Custom CSS design tokens in `frontend/src/index.css`:

- **Color tokens** — brand, surface, text, border, status
- **Gradient tokens** — `--grad-card`, `--brand-grad`
- **Motion tokens** — `--t-fast`, `--t-base`, `--t-slow`
- **Shadow tokens** — subtle → elevated
- **Fluid typography** — clamp() based responsive sizing

Component styling lives in `frontend/src/App.css` (240 / 240 braces balanced).

---

## 🧪 Testing

```bash
# Backend
cd backend
pytest                       # unit tests
python -m uvicorn app.main:app   # manual via /docs
```

```bash
# Frontend
cd frontend
npm run lint
npm run build
```

---

## 🛣️ Roadmap

- [ ] Pre-computed insight cache (Redis)
- [ ] Background job queue (Celery) for heavy analytics
- [ ] Rate limiting on `/ai/insights` and `/audit/*`
- [ ] ML-based cashflow forecasting
- [ ] Smart budget coach + goal tracking
- [ ] Push notifications (web push / FCM)
- [ ] Multi-currency support
- [ ] Mobile PWA build

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feat/my-feature`)
3. Commit your changes (`git commit -m "feat: add my feature"`)
4. Push to the branch (`git push origin feat/my-feature`)
5. Open a Pull Request

---

## 📄 License

Internal / Educational use unless a separate license is added by the project owner.

---

## 👥 Team

Built with ❤️ for **PSTU Hackathon**.

- Frontend & Backend engineering
- AI insights & audit pipeline
- Design system & UX