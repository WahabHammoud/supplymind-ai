# SupplyChain AI

AI-powered supply chain platform for inventory operations, order lifecycle management, risk analytics, anomaly detection, and copilot assistance.

## What The Project Does

SupplyMind AI helps teams run supply chain operations across five domains:

1. Inventory management: products, suppliers, warehouses, stock levels, alerts.
2. Orders management: purchase and sales orders, status workflows, analytics.
3. Risk analytics: risk events, supplier KPIs, anomalies, mitigations.
4. AI services: demand forecasts, risk assessment, anomaly detection.
5. Copilot: assistant endpoint for supply-chain questions.

## Tech Stack

- Backend: Django 4.2 + Django REST Framework
- Database: MongoDB (`pymongo` + `mongoengine`)
- API docs: `drf-spectacular` (Swagger / ReDoc)
- Frontends:
  - `frontapp/`: React + TypeScript + React Router (primary app)
  - `frontend/`: Next.js app (secondary/alternative app)
- AI/ML: `scikit-learn`, `pandas`, `numpy`

## Architecture (Active vs Legacy)

- Active backend entrypoint is `backend/manage.py` with `DJANGO_SETTINGS_MODULE=api.settings`.
- Active API routes are defined in `backend/api/urls.py`.
- Core business apps used by active API:
  - `inventory`
  - `orders`
  - `risk_analytics`
- AI routes are exposed under `/api/ai/*` from `backend/api/views.py`.

Note: The repository contains additional/legacy code paths (for example `supplymind_core` and an alternate `ai_copilot` module) that are not the main API surface wired by `api.urls`.

## Main API Surface

### Core

- `GET /api/health/`
- `GET /api/core/info/`
- `GET /api/core/dashboard/`

### AI

- `GET /api/ai/forecasts/`
- `GET /api/ai/risks/`
- `POST /api/ai/copilot/`
- `GET /api/ai/anomalies/`
- `POST /api/ai/anomalies/detect/`
- `GET /api/ai/anomalies/statistics/`

### Inventory

- Base: `/api/inventory/`
- Resources: `products`, `categories`, `suppliers`, `inventory`, `warehouses`, `movements`, `variants`, `alerts`
- Business actions include:
  - product activate/deactivate
  - stock adjust
  - low stock
  - warehouse inventory/stock summary
  - unresolved/resolve alerts

### Orders

- Base: `/api/orders/`
- `purchase-orders` CRUD
- Purchase actions: `approve`, `cancel`, `mark_delivered`
- Analytics: order/revenue summaries + revenue trends

### Risk Analytics

- Base: `/api/risk-analytics/`
- Resources: `risk-events`, `supplier-kpis`, `anomalies`, `mitigations`
- Analytics endpoints:
  - `POST /api/risk-analytics/analytics/query/`
  - `GET /api/risk-analytics/analytics/dashboard/`

## Frontend Route -> Backend Endpoint Map (`frontapp`)

This is the practical integration map currently used by screen code.

### Dashboard

Route: `/dashboard`

- `GET /api/inventory/products/`
- `GET /api/inventory/suppliers/`
- `GET /api/inventory/warehouses/`
- `GET /api/inventory/inventory/low_stock/`
- `GET /api/risk-analytics/risk-events/`
- `GET /api/orders/purchase-orders/analytics/`

### Inventory

Route: `/inventory`

- `GET /api/inventory/inventory/`
- `GET /api/inventory/inventory/low_stock/`
- `GET /api/inventory/alerts/unresolved/`

Route: `/inventory/products`

- `GET|POST /api/inventory/products/`
- `PUT|DELETE /api/inventory/products/{id}/`

Route: `/inventory/suppliers`

- `GET|POST /api/inventory/suppliers/`
- `PUT|DELETE /api/inventory/suppliers/{id}/`

Route: `/inventory/warehouses`

- `GET|POST /api/inventory/warehouses/`
- `PUT|DELETE /api/inventory/warehouses/{id}/`

### Orders

Route: `/orders/purchase`

- `GET|POST /api/orders/purchase-orders/`
- `POST /api/orders/purchase-orders/{id}/approve/`
- `POST /api/orders/purchase-orders/{id}/mark_delivered/`
- `POST /api/orders/purchase-orders/{id}/cancel/`
- Also fetches suppliers/products for creation UX:
  - `GET /api/inventory/suppliers/`
  - `GET /api/inventory/products/`

Route: `/orders/sales`

- `GET|POST /api/orders/sales-orders/`
- `POST /api/orders/sales-orders/{id}/confirm/`
- `POST /api/orders/sales-orders/{id}/ship/`
- `POST /api/orders/sales-orders/{id}/deliver/`
- `POST /api/orders/sales-orders/{id}/cancel/`

### Risk

Route: `/risk`

- `GET /api/risk-analytics/risk-events/`
- `GET /api/risk-analytics/mitigations/`

Route: `/risk/anomalies`

- `GET /api/risk-analytics/anomalies/`
- `GET /api/risk-analytics/anomalies/critical/`

Route: `/risk/supplier-kpis`

- `GET /api/risk-analytics/supplier-kpis/`

### Copilot And AI Anomalies

Route: `/copilot`

- `POST /api/ai/copilot/`

Route: `/anomalies`

- `GET /api/ai/anomalies/`

## Important Integration Notes

- `frontapp` uses `REACT_APP_API_URL` with fallback `http://localhost:8000/api`.
- Some client service methods reference endpoints not implemented in current backend (`bulk_*`, `export/*`). These calls will return 404 unless implemented.
- `frontend` (Next.js) includes some local route calls (for example `/api/chat`, `/api/settings`) that are separate from Django API routing.

## Backend Setup

### 1) Install dependencies

```bash
cd backend
python -m venv venv
venv\Scripts\activate    # Windows
pip install -r requirements.txt
```

### 2) Configure environment

Create `backend/.env`:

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

## Frontend Setup

### Primary frontend (`frontapp`)

```bash
cd frontapp
npm install
npm start
```

Default URL: `http://localhost:3000`

Set env if needed:

```env
REACT_APP_API_URL=http://localhost:8000/api
```

### Secondary frontend (`frontend`, Next.js)

```bash
cd frontend
npm install
npm run dev
```

Default URL: `http://localhost:3000`

## API Documentation

- Swagger: `http://127.0.0.1:8000/api/docs/swagger/`
- Schema: `http://127.0.0.1:8000/api/docs/schema/`
- ReDoc: `http://127.0.0.1:8000/api/docs/redoc/`

## License

MIT
