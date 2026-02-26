# API Endpoint Map

Source of truth: Django URL resolver with `DJANGO_SETTINGS_MODULE=api.settings` (current active project).

## Canonical Surface (Use These First)

These are the recommended routes to use from frontend/apps.

- `[PUBLIC]` `GET /api/health/`
- `[PUBLIC]` `GET /api/dashboard/`
- `[PUBLIC]` `GET /api/forecasts/`
- `[PUBLIC]` `GET /api/risks/`
- `[PUBLIC]` `POST /api/copilot/`
- `[PUBLIC]` `GET /api/inventory/inventory/`
- `[PUBLIC]` `GET /api/orders/purchase-orders/`
- `[PUBLIC]` `GET /api/orders/sales-orders/`
- `[PUBLIC]` `GET /api/risk-analytics/analytics/dashboard/`

## Core API (`api.views`)

- `[INTERNAL]` `GET /`
- `[PUBLIC]` `GET /api/health/`
- `[INTERNAL]` `GET /api/info/`
- `[PUBLIC]` `GET /api/dashboard/`
- `[PUBLIC]` `GET /api/forecasts/`
- `[PUBLIC]` `GET /api/risks/`
- `[PUBLIC]` `POST /api/copilot/`

## Documentation (`drf_spectacular`)

- `[INTERNAL/ADMIN]` `GET /api/schema/`
- `[INTERNAL/ADMIN]` `GET /api/docs/`
- `[INTERNAL/ADMIN]` `GET /api/redoc/`

## Inventory Module (`inventory`)

- `[INTERNAL]` `GET /api/inventory/` (module root)
- `[INTERNAL]` `GET /api/inventory/health/`
- `[PUBLIC]` `GET|POST /api/inventory/products/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/inventory/products/{id}/`
- `[PUBLIC]` `POST /api/inventory/products/{id}/activate/`
- `[PUBLIC]` `POST /api/inventory/products/{id}/deactivate/`
- `[PUBLIC]` `GET|POST /api/inventory/categories/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/inventory/categories/{id}/`
- `[PUBLIC]` `GET|POST /api/inventory/suppliers/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/inventory/suppliers/{id}/`
- `[PUBLIC]` `GET /api/inventory/suppliers/{id}/products/`
- `[PUBLIC]` `GET|POST /api/inventory/inventory/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/inventory/inventory/{id}/`
- `[PUBLIC]` `POST /api/inventory/inventory/{id}/adjust_stock/`
- `[PUBLIC]` `GET /api/inventory/inventory/low_stock/`
- `[PUBLIC]` `GET|POST /api/inventory/warehouses/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/inventory/warehouses/{id}/`
- `[PUBLIC]` `GET /api/inventory/warehouses/{id}/inventory/`
- `[PUBLIC]` `GET /api/inventory/warehouses/{id}/stock_summary/`
- `[PUBLIC]` `GET|POST /api/inventory/movements/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/inventory/movements/{id}/`
- `[PUBLIC]` `GET /api/inventory/movements/recent/`
- `[PUBLIC]` `GET|POST /api/inventory/variants/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/inventory/variants/{id}/`
- `[PUBLIC]` `GET|POST /api/inventory/alerts/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/inventory/alerts/{id}/`
- `[PUBLIC]` `POST /api/inventory/alerts/{id}/resolve/`
- `[PUBLIC]` `GET /api/inventory/alerts/unresolved/`

## Orders Module (`orders`)

- `[INTERNAL]` `GET /api/orders/` (router root)
- `[PUBLIC]` `GET|POST /api/orders/purchase-orders/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/orders/purchase-orders/{id}/`
- `[PUBLIC]` `POST /api/orders/purchase-orders/{id}/approve/`
- `[PUBLIC]` `POST /api/orders/purchase-orders/{id}/cancel/`
- `[PUBLIC]` `POST /api/orders/purchase-orders/{id}/mark_delivered/`
- `[PUBLIC]` `GET /api/orders/purchase-orders/analytics/`
- `[PUBLIC]` `GET|POST /api/orders/sales-orders/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/orders/sales-orders/{id}/`
- `[PUBLIC]` `POST /api/orders/sales-orders/{id}/confirm/`
- `[PUBLIC]` `POST /api/orders/sales-orders/{id}/ship/`
- `[PUBLIC]` `POST /api/orders/sales-orders/{id}/deliver/`
- `[PUBLIC]` `POST /api/orders/sales-orders/{id}/cancel/`
- `[PUBLIC]` `GET /api/orders/sales-orders/analytics/`
- `[PUBLIC]` `GET /api/orders/sales-orders/revenue_trends/`

## Risk Analytics Module (`risk_analytics`)

- `[INTERNAL]` `GET /api/risk-analytics/` (router root)
- `[PUBLIC]` `POST /api/risk-analytics/analytics/query/`
- `[PUBLIC]` `GET /api/risk-analytics/analytics/dashboard/`
- `[PUBLIC]` `GET|POST /api/risk-analytics/risk-events/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/risk-analytics/risk-events/{id}/`
- `[PUBLIC]` `POST /api/risk-analytics/risk-events/{id}/calculate-score/`
- `[PUBLIC]` `POST /api/risk-analytics/risk-events/score/`
- `[PUBLIC]` `GET /api/risk-analytics/risk-events/recent/`
- `[PUBLIC]` `GET|POST /api/risk-analytics/supplier-kpis/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/risk-analytics/supplier-kpis/{id}/`
- `[PUBLIC]` `GET /api/risk-analytics/supplier-kpis/summary/`
- `[PUBLIC]` `GET|POST /api/risk-analytics/anomalies/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/risk-analytics/anomalies/{id}/`
- `[PUBLIC]` `POST /api/risk-analytics/anomalies/detect/`
- `[PUBLIC]` `GET /api/risk-analytics/anomalies/critical/`
- `[PUBLIC]` `GET /api/risk-analytics/anomalies/by-supplier/{supplier_id}/`
- `[PUBLIC]` `GET|POST /api/risk-analytics/mitigations/`
- `[PUBLIC]` `GET|PUT|PATCH|DELETE /api/risk-analytics/mitigations/{id}/`

## Current Count

- Total live URL patterns: `69`
- App/business routes: inventory + orders + risk analytics + core feature endpoints
- Internal/admin routes: root info, module roots, health/docs/schema

