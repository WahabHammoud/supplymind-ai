from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema
import json
import sys
import os
import logging
import re
from datetime import datetime, timedelta
from django.utils import timezone

logger = logging.getLogger(__name__)

# Add AI services to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ai_services'))
from forecasting import SupplyChainForecaster
from risk_scoring import SupplyChainRiskScorer
from ai_services.anomaly_detection import SupplyChainAnomalyDetector
from ai_services.anomaly_utils import AnomalyUtils
from ai_services.data_sources_mongodb_only import SupplyChainDataSource
from .mongo import get_db, mongodb_healthy


def _safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def _parse_dt(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except Exception:
        return None


def _moving_avg(values, window):
    if not values:
        return 0.0
    window = max(1, min(window, len(values)))
    return sum(values[-window:]) / float(window)


def _build_baseline_forecast(historical_data, days_ahead=30):
    values = [max(0, int(_safe_float(d.get("demand"), 0))) for d in historical_data if d.get("demand") is not None]
    if not values:
        return []
    recent_avg = _moving_avg(values, 7)
    long_avg = _moving_avg(values, 30)
    base = (recent_avg * 0.7) + (long_avg * 0.3)
    today = datetime.utcnow().date()
    forecasts = []
    for i in range(days_ahead):
        predicted = max(0, int(round(base)))
        forecasts.append(
            {
                "date": (today + timedelta(days=i)).isoformat(),
                "predicted_demand": predicted,
                "confidence_interval": {
                    "lower": max(0, int(round(predicted * 0.85))),
                    "upper": int(round(predicted * 1.15)),
                },
            }
        )
    return forecasts


def _normalize_inventory_for_risk(items):
    normalized = []
    for item in items:
        qty = _safe_float(item.get("quantity_on_hand", item.get("quantity")), 0)
        min_stock = _safe_float(item.get("reorder_point", item.get("minimum_stock_level")), 0)
        normalized.append(
            {
                "id": item.get("id"),
                "name": item.get("name", item.get("product_name", "")),
                "quantity": max(0, int(qty)),
                "min_stock_level": max(0, int(min_stock)),
                "unit_price": _safe_float(item.get("unit_price", item.get("unit_cost")), 0),
                "category": item.get("category", "general"),
                "days_since_last_sale": max(0, int(_safe_float(item.get("days_since_last_sale"), 0))),
                "daily_demand": max(1, int(_safe_float(item.get("daily_demand"), 1))),
            }
        )
    return normalized


def _build_disruption_features(demand_data, logistics_data, risk_events, supplier_perf, inventory_level):
    demand_by_day = {}
    for rec in demand_data:
        day = rec.get("date")
        if not day:
            continue
        demand_by_day[day] = _safe_float(rec.get("demand"), 0)

    logistics_by_day = {}
    for rec in logistics_data:
        day = rec.get("date")
        if not day:
            continue
        logistics_by_day[day] = {
            "on_time_rate": _safe_float(rec.get("on_time_rate"), 0),
            "avg_delay": _safe_float(rec.get("avg_delay"), 0),
        }

    risk_by_day = {}
    for event in risk_events:
        created = _parse_dt(event.get("created_at") or event.get("detected_at"))
        if not created:
            continue
        key = created.date().isoformat()
        bucket = risk_by_day.setdefault(
            key,
            {"high_events": 0, "geo_events": 0, "weather_events": 0, "transport_events": 0},
        )
        severity = str(event.get("severity", "")).upper()
        category = str(event.get("category", event.get("risk_type", ""))).lower()
        if severity in {"HIGH", "CRITICAL"}:
            bucket["high_events"] += 1
        if category in {"geopolitical", "regulatory", "compliance"}:
            bucket["geo_events"] += 1
        if category in {"environmental", "weather"}:
            bucket["weather_events"] += 1
        if category in {"delivery", "logistics"}:
            bucket["transport_events"] += 1

    ordered_days = sorted(demand_by_day.keys())
    if len(ordered_days) < 3:
        return [], None

    historical = []
    recent_window = []
    for day in ordered_days:
        demand_val = demand_by_day[day]
        recent_window.append(demand_val)
        if len(recent_window) > 7:
            recent_window.pop(0)
        mean_val = (sum(recent_window) / len(recent_window)) if recent_window else 0
        volatility = 0.0 if mean_val == 0 else min(1.0, abs(demand_val - mean_val) / max(mean_val, 1.0))
        l = logistics_by_day.get(day, {})
        r = risk_by_day.get(day, {})
        avg_delay = _safe_float(l.get("avg_delay"), 0)
        on_time_rate = _safe_float(l.get("on_time_rate"), 0.85)

        weather_severity = min(1.0, _safe_float(r.get("weather_events"), 0) * 0.2)
        geopolitical_risk = min(1.0, _safe_float(r.get("geo_events"), 0) * 0.2)
        transportation_issues = min(1.0, (_safe_float(r.get("transport_events"), 0) * 0.2) + (avg_delay / 10.0))
        disruption_occurred = (
            _safe_float(r.get("high_events"), 0) > 0
            or on_time_rate < 0.70
            or avg_delay > 3.0
        )

        historical.append(
            {
                "supplier_performance": max(0.0, min(1.0, supplier_perf)),
                "inventory_levels": max(0.0, min(1.0, inventory_level)),
                "demand_volatility": max(0.0, min(1.0, volatility)),
                "weather_severity": weather_severity,
                "geopolitical_risk": geopolitical_risk,
                "transportation_issues": max(0.0, min(1.0, transportation_issues)),
                "disruption_occurred": bool(disruption_occurred),
            }
        )

    current = historical[-1] if historical else None
    return historical, current


def _extract_query_tokens(query):
    tokens = re.findall(r"[a-zA-Z0-9_]+", str(query).lower())
    stop = {
        "the",
        "and",
        "for",
        "with",
        "from",
        "this",
        "that",
        "what",
        "how",
        "are",
        "is",
        "was",
        "were",
        "have",
        "has",
        "about",
        "show",
        "tell",
        "please",
    }
    return [t for t in tokens if len(t) > 2 and t not in stop][:8]


def _find_context_rows(db, collection_name, tokens, fields, limit=5):
    if not tokens:
        return []
    clauses = []
    for token in tokens:
        safe = re.escape(token)
        for field in fields:
            clauses.append({field: {"$regex": safe, "$options": "i"}})
    query = {"$or": clauses} if clauses else {}
    return list(db[collection_name].find(query, {"_id": 0}).limit(limit))

@extend_schema(tags=['Core'])
@api_view(['GET'])
@permission_classes([AllowAny])
@csrf_exempt
def api_root(request):
    """Root endpoint for quick API discovery."""
    return JsonResponse({
        'name': 'SupplyMind AI API',
        'status': 'online',
        'base_url': '/',
        'endpoints': {
            'health': '/api/health/',
            'core': {
                'info': '/api/core/info/',
                'dashboard': '/api/core/dashboard/',
            },
            'ai': {
                'forecasts': '/api/ai/forecasts/',
                'risks': '/api/ai/risks/',
                'copilot': '/api/ai/copilot/',
                'anomalies': '/api/ai/anomalies/',
            },
            'docs': {
                'swagger': '/api/docs/swagger/',
                'redoc': '/api/docs/redoc/',
                'schema': '/api/docs/schema/',
            },
            'inventory': '/api/inventory/',
            'orders': '/api/orders/',
            'risk_analytics': '/api/risk-analytics/',
        }
    })

@extend_schema(tags=['Core'])
@api_view(['GET'])
@permission_classes([AllowAny])
@csrf_exempt
def health_check(request):
    """Health check endpoint"""
    return JsonResponse({
        'status': 'healthy',
        'message': 'SupplyMind AI Backend is running',
        'version': '1.0.0',
        'mongodb_connected': mongodb_healthy(),
    })

@extend_schema(tags=['Core'])
@api_view(['GET'])
@permission_classes([AllowAny])
@csrf_exempt
def api_info(request):
    """API information endpoint"""
    return JsonResponse({
        'name': 'SupplyMind AI API',
        'description': 'AI-powered supply chain management platform',
        'endpoints': {
            'health': '/api/health/',
            'core': ['/api/core/info/', '/api/core/dashboard/'],
            'ai': ['/api/ai/forecasts/', '/api/ai/risks/', '/api/ai/copilot/'],
            'docs': ['/api/docs/schema/', '/api/docs/swagger/', '/api/docs/redoc/'],
            'inventory': '/api/inventory/',
            'orders': '/api/orders/',
            'risk_analytics': '/api/risk-analytics/',
        }
    })

@extend_schema(tags=['Core'])
@api_view(['GET'])
@permission_classes([AllowAny])
@csrf_exempt
def dashboard_data(request):
    """Dashboard data from MongoDB with sensible defaults."""
    payload = {
        'kpi': {
            'total_inventory': 15420,
            'active_orders': 234,
            'suppliers': 45,
            'risk_score': 2.3
        },
        'alerts': [
            {'type': 'warning', 'message': 'Low stock on Item #1234'},
            {'type': 'info', 'message': 'New supplier onboarded'},
            {'type': 'critical', 'message': 'Shipment delay detected'}
        ],
        'chart_data': {
            'inventory_trend': [12000, 13500, 14200, 15420],
            'order_volume': [180, 195, 210, 234]
        }
    }

    db = get_db()
    if db is not None:
        existing = db.dashboard_data.find_one({}, {'_id': 0}, sort=[('created_at', -1)])
        if existing:
            return JsonResponse(existing)
        doc = {**payload, 'created_at': timezone.now().isoformat()}
        db.dashboard_data.insert_one(doc)

    return JsonResponse(payload)

@extend_schema(tags=['AI'])
@api_view(['GET'])
@permission_classes([AllowAny])
@csrf_exempt
def demand_forecasts(request):
    """Generate demand forecasts using MongoDB demand history."""
    try:
        data_source = SupplyChainDataSource()
        historical_data = data_source.get_demand_data(days=365)
        if len(historical_data) < 7:
            return JsonResponse(
                {
                    "error": "Insufficient demand history in MongoDB",
                    "message": "Need at least 7 days of sales order demand data",
                    "forecasts": [],
                },
                status=400,
            )

        recent_values = [max(0, int(_safe_float(d.get("demand"), 0))) for d in historical_data]
        current_data = {
            "current_demand": recent_values[-1],
            "demand_7_days_ago": recent_values[-8] if len(recent_values) > 7 else recent_values[0],
            "demand_30_days_ago": recent_values[-31] if len(recent_values) > 30 else recent_values[0],
            "rolling_mean_7": _moving_avg(recent_values, 7),
            "rolling_mean_30": _moving_avg(recent_values, 30),
        }

        forecaster = SupplyChainForecaster()
        use_fallback = len(historical_data) < 45
        if use_fallback:
            forecasts = _build_baseline_forecast(historical_data, days_ahead=30)
            training_results = {
                "test_accuracy": None,
                "feature_importance": {},
                "model_type": "baseline_moving_average",
            }
        else:
            training_results = forecaster.train(historical_data)
            forecasts = forecaster.forecast(current_data, days_ahead=30)

        result = {
            "forecasts": forecasts[:10],
            "model_accuracy": training_results.get("test_accuracy"),
            "feature_importance": training_results.get("feature_importance", {}),
            "model_type": training_results.get("model_type", "random_forest"),
            "data_points_used": len(historical_data),
            "mongodb_only": True,
        }

        db = get_db()
        if db is not None:
            db.forecast_runs.insert_one(
                {
                    "created_at": timezone.now().isoformat(),
                    "data_points_used": len(historical_data),
                    "result": result,
                    "mongodb_only": True,
                }
            )

        return JsonResponse(result)
    except ValueError as e:
        return JsonResponse(
            {
                "error": "MongoDB connection required",
                "message": str(e),
                "forecasts": [],
            },
            status=503,
        )
    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'forecasts': []
        }, status=500)

@extend_schema(tags=['AI'])
@api_view(['GET'])
@permission_classes([AllowAny])
@csrf_exempt
def risk_assessment(request):
    """Generate risk assessment fully from MongoDB data."""
    try:
        data_source = SupplyChainDataSource()
        risk_scorer = SupplyChainRiskScorer()

        suppliers = data_source.get_supplier_data()
        inventory_raw = data_source.get_inventory_data()
        inventory_data = _normalize_inventory_for_risk(inventory_raw)
        demand_data = data_source.get_demand_data(days=120)
        logistics_data = data_source.get_logistics_data(days=120)

        db = get_db()
        risk_events = []
        if db is not None:
            risk_events = list(db.risk_events.find({}, {"_id": 0}).sort("created_at", -1).limit(1000))

        supplier_risks = [risk_scorer.calculate_supplier_risk(supplier) for supplier in suppliers]
        inventory_risks = risk_scorer.calculate_inventory_risk(inventory_data)

        avg_supplier_perf = (
            sum(_safe_float(s.get("on_time_delivery_rate"), 0.9) for s in suppliers) / len(suppliers)
            if suppliers
            else 0.9
        )
        inventory_level = (
            sum(
                min(
                    1.0,
                    _safe_float(i.get("quantity_on_hand"), 0)
                    / max(_safe_float(i.get("reorder_point"), 1), 1.0),
                )
                for i in inventory_raw
            )
            / len(inventory_raw)
            if inventory_raw
            else 0.8
        )

        historical_data, current_conditions = _build_disruption_features(
            demand_data=demand_data,
            logistics_data=logistics_data,
            risk_events=risk_events,
            supplier_perf=avg_supplier_perf,
            inventory_level=inventory_level,
        )

        if len(historical_data) >= 10 and current_conditions:
            disruption_prediction = risk_scorer.predict_supply_chain_disruptions(
                historical_data, current_conditions
            )
        else:
            heuristic = (
                (1.0 - avg_supplier_perf) * 40.0
                + (1.0 - inventory_level) * 25.0
                + (len([e for e in risk_events if str(e.get("severity", "")).upper() in {"HIGH", "CRITICAL"}]) / 10.0)
            )
            heuristic = max(0.0, min(100.0, heuristic))
            disruption_prediction = {
                "disruption_probability": round(heuristic, 2),
                "risk_level": risk_scorer._get_risk_level(heuristic),
                "model_accuracy": None,
                "scenarios": [],
                "recommended_actions": risk_scorer._generate_recommendations(heuristic),
                "method": "heuristic",
            }

        result = {
            "risks": inventory_risks[:5],
            "supplier_risks": sorted(supplier_risks, key=lambda x: x.get("risk_score", 0), reverse=True)[:5],
            "disruption_prediction": disruption_prediction,
            "overall_risk_score": disruption_prediction.get("disruption_probability", 0),
            "data_points": {
                "suppliers": len(suppliers),
                "inventory_items": len(inventory_data),
                "demand_days": len(demand_data),
                "logistics_days": len(logistics_data),
                "risk_events": len(risk_events),
                "disruption_training_rows": len(historical_data),
            },
            "mongodb_only": True,
        }

        if db is not None:
            db.risk_assessments.insert_one(
                {
                    "created_at": timezone.now().isoformat(),
                    "result": result,
                    "mongodb_only": True,
                }
            )

        return JsonResponse(result)
    except ValueError as e:
        return JsonResponse(
            {
                "error": "MongoDB connection required",
                "message": str(e),
                "risks": [],
            },
            status=503,
        )
    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'risks': []
        }, status=500)

@extend_schema(tags=['AI'])
@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def copilot_chat(request):
    """DB-driven copilot chat endpoint using MongoDB operational data."""
    try:
        data = json.loads(request.body)
        user_query = data.get('query', '')
        
        if not user_query:
            return JsonResponse({
                'error': 'Query is required'
            }, status=400)

        db = get_db()
        if db is None:
            return JsonResponse(
                {
                    "error": "MongoDB connection required",
                    "response": "MongoDB n'est pas configure, impossible de repondre avec des donnees reelles.",
                },
                status=503,
            )

        tokens = _extract_query_tokens(user_query)
        query_lower = str(user_query).lower()

        inventory_count = db.inventory_items.count_documents({})
        suppliers_count = db.suppliers.count_documents({})
        po_pending = db.purchase_orders.count_documents({"status": {"$in": ["pending", "draft", "submitted"]}})
        so_open = db.sales_orders.count_documents({"status": {"$in": ["pending", "confirmed", "shipped"]}})
        open_risks = db.risk_events.count_documents({"status": {"$in": ["OPEN", "INVESTIGATING", "MITIGATING"]}})

        low_stock = []
        for item in db.inventory_items.find({}, {"_id": 0}).limit(200):
            qty = int(_safe_float(item.get("quantity", item.get("quantity_on_hand")), 0))
            threshold = int(_safe_float(item.get("reorder_point", item.get("minimum_stock_level")), 0))
            if qty <= threshold:
                low_stock.append(
                    {
                        "product_name": item.get("product_name") or item.get("name") or item.get("sku"),
                        "quantity": qty,
                        "reorder_point": threshold,
                    }
                )
        low_stock = sorted(low_stock, key=lambda x: x["quantity"])[:5]

        context_used = []
        response_parts = []
        response_parts.append(
            (
                "Snapshot actuel: "
                f"{inventory_count} items inventaire, {suppliers_count} fournisseurs, "
                f"{po_pending} purchase orders en attente, {so_open} sales orders ouverts, "
                f"{open_risks} risques actifs."
            )
        )

        if any(k in query_lower for k in ["stock", "inventory", "inventaire", "sku", "warehouse"]):
            context_used.append({"source": "inventory_items", "rows": low_stock})
            if low_stock:
                top = "; ".join(
                    f"{row['product_name']} (qty={row['quantity']}, reorder={row['reorder_point']})"
                    for row in low_stock[:3]
                )
                response_parts.append(f"Top low-stock: {top}.")
            else:
                response_parts.append("Aucun low-stock detecte selon les seuils de reorder point.")

        if any(k in query_lower for k in ["order", "purchase", "sales", "commande"]):
            recent_po = list(db.purchase_orders.find({}, {"_id": 0, "order_number": 1, "status": 1, "total_amount": 1}).sort("created_at", -1).limit(3))
            recent_so = list(db.sales_orders.find({}, {"_id": 0, "order_number": 1, "status": 1, "total_amount": 1}).sort("created_at", -1).limit(3))
            context_used.append({"source": "purchase_orders", "rows": recent_po})
            context_used.append({"source": "sales_orders", "rows": recent_so})
            if recent_po:
                response_parts.append(
                    "PO recentes: "
                    + "; ".join(f"{d.get('order_number', 'N/A')} [{d.get('status', 'N/A')}]" for d in recent_po)
                    + "."
                )
            if recent_so:
                response_parts.append(
                    "SO recentes: "
                    + "; ".join(f"{d.get('order_number', 'N/A')} [{d.get('status', 'N/A')}]" for d in recent_so)
                    + "."
                )

        if any(k in query_lower for k in ["risk", "risque", "anomaly", "anomal"]):
            recent_risks = list(
                db.risk_events.find({}, {"_id": 0, "title": 1, "severity": 1, "status": 1, "risk_score": 1})
                .sort("created_at", -1)
                .limit(5)
            )
            context_used.append({"source": "risk_events", "rows": recent_risks})
            if recent_risks:
                response_parts.append(
                    "Risques recents: "
                    + "; ".join(
                        f"{r.get('title', 'N/A')} ({r.get('severity', 'N/A')}, score={_safe_float(r.get('risk_score'), 0):.2f})"
                        for r in recent_risks[:3]
                    )
                    + "."
                )

        if any(k in query_lower for k in ["supplier", "fournisseur", "vendor"]):
            supplier_hits = _find_context_rows(
                db=db,
                collection_name="suppliers",
                tokens=tokens,
                fields=["name", "country", "category"],
                limit=5,
            )
            context_used.append({"source": "suppliers", "rows": supplier_hits})
            if supplier_hits:
                response_parts.append(
                    "Fournisseurs trouves: "
                    + "; ".join(f"{s.get('name', 'N/A')} ({s.get('country', 'N/A')})" for s in supplier_hits[:3])
                    + "."
                )

        if any(k in query_lower for k in ["forecast", "demand", "prevision"]):
            last_7_days = (timezone.now() - timezone.timedelta(days=7)).isoformat()
            recent_demand_docs = list(
                db.sales_orders.find(
                    {"created_at": {"$gte": last_7_days}},
                    {"_id": 0, "total": 1, "total_amount": 1, "created_at": 1},
                )
            )
            demand_total = sum(_safe_float(d.get("total_amount", d.get("total")), 0) for d in recent_demand_docs)
            context_used.append({"source": "sales_orders_recent_7d", "rows": recent_demand_docs[:5]})
            response_parts.append(
                f"Demande 7 derniers jours (proxy total sales orders): {demand_total:.2f}."
            )

        if len(context_used) <= 1 and tokens:
            generic_hits = []
            generic_hits.extend(_find_context_rows(db, "products", tokens, ["name", "sku", "description"], limit=2))
            generic_hits.extend(_find_context_rows(db, "inventory_items", tokens, ["product_name", "product_sku", "location"], limit=2))
            if generic_hits:
                context_used.append({"source": "generic_search", "rows": generic_hits})
                response_parts.append(
                    "Correspondances trouvees: "
                    + "; ".join(
                        (row.get("product_name") or row.get("name") or row.get("sku") or "N/A")
                        for row in generic_hits[:4]
                    )
                    + "."
                )

        confidence = min(0.95, 0.5 + (0.1 * len(context_used)))
        response = {
            "response": " ".join(response_parts),
            "context_used": context_used,
            "timestamp": timezone.now().isoformat(),
            "confidence": round(confidence, 2),
            "mongodb_only": True,
        }

        db = get_db()
        if db is not None:
            db.copilot_chats.insert_one({
                'created_at': timezone.now().isoformat(),
                'query': user_query,
                'response': response,
                'mongodb_only': True,
            })

        return JsonResponse(response)
    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'response': 'I apologize, but I encountered an error processing your request.'
        }, status=500)

@extend_schema(tags=['AI Services'])
@api_view(['GET'])
@permission_classes([AllowAny])
@csrf_exempt
def anomaly_detection(request):
    """Comprehensive anomaly detection across all supply chain domains - MongoDB only"""
    try:
        detector = SupplyChainAnomalyDetector()
        data_source = SupplyChainDataSource()
        
        # Get real-time data from MongoDB only
        demand_data = data_source.get_demand_data(days=90)
        inventory_data = data_source.get_inventory_data()
        supplier_data = data_source.get_supplier_data()
        price_data = data_source.get_price_data(days=60)
        logistics_data = data_source.get_logistics_data(days=30)
        
        # Validate data quality (allow partial data)
        data_validation_results = {}
        data_validation_results['demand'] = data_source.validate_data_quality(demand_data, 'demand')
        data_validation_results['inventory'] = data_source.validate_data_quality(inventory_data, 'inventory')
        data_validation_results['supplier'] = data_source.validate_data_quality(supplier_data, 'supplier')
        data_validation_results['price'] = data_source.validate_data_quality(price_data, 'price')
        data_validation_results['logistics'] = data_source.validate_data_quality(logistics_data, 'logistics')
        
        # Check if we have at least one valid data source
        valid_sources = [source for source, is_valid in data_validation_results.items() if is_valid]
        
        if not valid_sources:
            logger.error("No valid data sources available")
            return JsonResponse({
                'error': 'Data quality validation failed',
                'message': 'No valid data sources available. Check MongoDB data integrity.',
                'anomalies': [],
                'summary': None,
                'statistics': {}
            }, status=400)
        
        logger.info(f"Proceeding with valid data sources: {valid_sources}")
        
        # Detect anomalies only for valid data sources
        demand_anomalies = detector.detect_demand_anomalies(demand_data) if data_validation_results['demand'] else []
        inventory_anomalies = detector.detect_inventory_anomalies(inventory_data) if data_validation_results['inventory'] else []
        supplier_anomalies = detector.detect_supplier_anomalies(supplier_data, supplier_data) if data_validation_results['supplier'] else []
        price_anomalies = detector.detect_price_anomalies(price_data) if data_validation_results['price'] else []
        logistics_anomalies = detector.detect_logistics_anomalies(logistics_data) if data_validation_results['logistics'] else []
        
        # Combine all anomalies
        all_anomalies = (demand_anomalies + inventory_anomalies + 
                         supplier_anomalies + price_anomalies + logistics_anomalies)
        
        # Normalize and prioritize anomalies
        normalized_anomalies = AnomalyUtils.normalize_anomaly_data(all_anomalies)
        prioritized_anomalies = AnomalyUtils.prioritize_anomalies(normalized_anomalies)
        
        # Generate summary
        summary = detector.generate_anomaly_summary(all_anomalies)
        utils_summary = AnomalyUtils.generate_anomaly_summary(normalized_anomalies)
        
        # Convert any remaining numpy types for JSON serialization
        result = AnomalyUtils.convert_numpy_types({
            'anomalies': prioritized_anomalies[:200],  # Return broader set for UI filtering
            'summary': {
                'detection_summary': summary,
                'insights': utils_summary,
                'statistics': AnomalyUtils.calculate_anomaly_statistics(normalized_anomalies)
            },
            'detection_types': {
                'demand_anomalies': len(demand_anomalies),
                'inventory_anomalies': len(inventory_anomalies),
                'supplier_anomalies': len(supplier_anomalies),
                'price_anomalies': len(price_anomalies),
                'logistics_anomalies': len(logistics_anomalies)
            },
            'data_sources': {
                'demand_records': len(demand_data),
                'inventory_items': len(inventory_data),
                'suppliers': len(supplier_data),
                'price_records': len(price_data),
                'logistics_records': len(logistics_data)
            },
            'mongodb_stats': data_source.get_collection_stats()
        })
        
        # Store detection results in MongoDB
        db = get_db()
        if db is not None:
            db.anomaly_detections.insert_one({
                'created_at': timezone.now().isoformat(),
                'total_anomalies': len(all_anomalies),
                'result': result,
                'data_source_counts': {
                    'demand': len(demand_data),
                    'inventory': len(inventory_data),
                    'suppliers': len(supplier_data),
                    'prices': len(price_data),
                    'logistics': len(logistics_data)
                },
                'mongodb_only': True
            })
        
        return JsonResponse(result)
        
    except ValueError as e:
        # Handle MongoDB connection errors
        logger.error(f"MongoDB connection error: {str(e)}")
        return JsonResponse({
            'error': 'MongoDB connection required',
            'message': 'Please configure MongoDB connection in .env file (MONGO_URI and MONGO_DB_NAME)',
            'anomalies': [],
            'summary': None,
            'statistics': {}
        }, status=503)
    except Exception as e:
        logger.error(f"Error in anomaly detection: {str(e)}")
        return JsonResponse({
            'error': 'Anomaly detection failed',
            'message': str(e),
            'anomalies': [],
            'summary': None,
            'statistics': {}
        }, status=500)

@extend_schema(tags=['AI'])
@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def detect_custom_anomalies(request):
    """Detect anomalies in custom provided data"""
    try:
        data = json.loads(request.body)
        
        # Initialize anomaly detector
        detector = SupplyChainAnomalyDetector()
        
        anomalies = []
        
        # Detect demand anomalies if provided
        if 'demand_data' in data:
            demand_anomalies = detector.detect_demand_anomalies(data['demand_data'])
            anomalies.extend(demand_anomalies)
        
        # Detect inventory anomalies if provided
        if 'inventory_data' in data:
            inventory_anomalies = detector.detect_inventory_anomalies(data['inventory_data'])
            anomalies.extend(inventory_anomalies)
        
        # Detect supplier anomalies if provided
        if 'supplier_data' in data:
            supplier_data = data['supplier_data']
            performance_data = data.get('supplier_performance_data', supplier_data)
            supplier_anomalies = detector.detect_supplier_anomalies(supplier_data, performance_data)
            anomalies.extend(supplier_anomalies)
        
        # Detect price anomalies if provided
        if 'price_data' in data:
            price_anomalies = detector.detect_price_anomalies(data['price_data'])
            anomalies.extend(price_anomalies)
        
        # Detect logistics anomalies if provided
        if 'logistics_data' in data:
            logistics_anomalies = detector.detect_logistics_anomalies(data['logistics_data'])
            anomalies.extend(logistics_anomalies)
        
        # Normalize and prioritize
        normalized_anomalies = AnomalyUtils.normalize_anomaly_data(anomalies)
        prioritized_anomalies = AnomalyUtils.prioritize_anomalies(normalized_anomalies)
        
        # Apply filters if provided
        filters = data.get('filters', {})
        if 'min_severity' in filters:
            prioritized_anomalies = AnomalyUtils.filter_anomalies_by_severity(
                prioritized_anomalies, filters['min_severity']
            )
        
        if 'start_date' in filters or 'end_date' in filters:
            prioritized_anomalies = AnomalyUtils.filter_anomalies_by_date(
                prioritized_anomalies, filters.get('start_date'), filters.get('end_date')
            )
        
        # Convert any remaining numpy types for JSON serialization
        result = AnomalyUtils.convert_numpy_types({
            'anomalies': prioritized_anomalies,
            'summary': AnomalyUtils.generate_anomaly_summary(normalized_anomalies),
            'statistics': AnomalyUtils.calculate_anomaly_statistics(normalized_anomalies),
            'total_detected': len(anomalies),
            'filtered_count': len(prioritized_anomalies)
        })

        db = get_db()
        if db is not None:
            db.custom_anomaly_detections.insert_one({
                'created_at': timezone.now().isoformat(),
                'request_data': data,
                'result': result
            })

        return JsonResponse(result)
    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'anomalies': []
        }, status=500)

@extend_schema(tags=['AI'])
@api_view(['GET'])
@permission_classes([AllowAny])
@csrf_exempt
def anomaly_statistics(request):
    """Get anomaly detection statistics and trends"""
    try:
        db = get_db()
        statistics = {
            'recent_detections': [],
            'trend_data': {},
            'summary_stats': {}
        }
        
        if db is not None:
            window_start = timezone.now() - timezone.timedelta(days=30)
            docs = list(
                db.anomaly_detections.find(
                    {},
                    {
                        "_id": 0,
                        "created_at": 1,
                        "total_anomalies": 1,
                        "result.total_anomalies": 1,
                        "result.anomalies": 1,
                    },
                )
            )

            recent_detections = []
            daily_rollup = {}
            for doc in docs:
                created_at = doc.get("created_at")
                if not created_at:
                    continue
                try:
                    created_dt = timezone.datetime.fromisoformat(str(created_at).replace("Z", "+00:00"))
                except Exception:
                    continue

                if created_dt.tzinfo is None:
                    created_dt = timezone.make_aware(created_dt, timezone.utc)
                if created_dt < window_start:
                    continue

                total_anomalies = (
                    doc.get("total_anomalies")
                    or (doc.get("result") or {}).get("total_anomalies")
                    or len((doc.get("result") or {}).get("anomalies") or [])
                )
                recent_detections.append(
                    {
                        "created_at": created_dt.isoformat(),
                        "total_anomalies": int(total_anomalies or 0),
                    }
                )

                day_key = created_dt.date().isoformat()
                bucket = daily_rollup.setdefault(day_key, {"_id": day_key, "total_anomalies": 0, "detection_count": 0})
                bucket["total_anomalies"] += int(total_anomalies or 0)
                bucket["detection_count"] += 1

            recent_detections = sorted(recent_detections, key=lambda x: x["created_at"], reverse=True)[:10]
            statistics["recent_detections"] = recent_detections

            trend_data = [daily_rollup[k] for k in sorted(daily_rollup.keys())]
            statistics['trend_data'] = {
                'daily_counts': trend_data,
                'total_detections': len(trend_data),
                'total_anomalies': sum(item['total_anomalies'] for item in trend_data)
            }
            
            # Calculate summary statistics
            if trend_data:
                anomaly_counts = [item['total_anomalies'] for item in trend_data]
                statistics['summary_stats'] = {
                    'avg_anomalies_per_day': sum(anomaly_counts) / len(anomaly_counts),
                    'max_anomalies_per_day': max(anomaly_counts),
                    'min_anomalies_per_day': min(anomaly_counts),
                    'total_days_with_detections': len(trend_data)
                }
        
        return JsonResponse(statistics)
    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'statistics': {}
        }, status=500)
