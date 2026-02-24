# SupplyMind AI

AI-powered supply chain platform with forecasting, risk analytics, and operational APIs.

## Stack

- Backend: Django 4.2 + Django REST Framework
- Database: MongoDB (Atlas or local) via `pymongo` / `mongoengine`
- Docs: Swagger UI + ReDoc via `drf-spectacular`
- Frontend: Next.js
- AI/ML: scikit-learn, pandas, numpy

## Project Structure

```text
supplymind-ai/
|-- backend/
|   |-- api/                 # Main Django project (active settings module)
|   |-- inventory/           # Mongo-backed inventory endpoints
|   |-- orders/              # Mongo-backed orders endpoints
|   |-- risk_analytics/      # Mongo-backed risk analytics endpoints
|   |-- ai_services/         # Forecasting / risk / copilot logic
|   `-- requirements.txt
|-- frontend/
`-- README.md
```

## Backend Setup

### 1) Install dependencies

```bash
cd backend
python -m venv venv
venv\Scripts\activate    # Windows
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### 2) Configure environment

Create or update `backend/.env`:

```env
MONGO_DB_NAME=supplymind_db
MONGO_URI=localhost

SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```


### 3) Run backend

```bash
python manage.py runserver
```

## API Docs (Swagger)

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`

## Main API Routes

- Root: `GET /`
- Health: `GET /api/health/`
- Info: `GET /api/info/`
- Dashboard: `GET /api/dashboard/`
- Forecasts: `GET /api/forecasts/`
- Risks (AI summary): `GET /api/risks/`
- Copilot: `POST /api/copilot/`

### Domain APIs

- Inventory: `/api/inventory/`
- Orders: `/api/orders/`
- Risk Analytics: `/api/risk-analytics/`

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend default URL: `http://localhost:3000`


## License

MIT
