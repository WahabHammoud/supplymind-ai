from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema
import json
import sys
import os
from django.utils import timezone

# Add AI services to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ai_services'))
from forecasting import SupplyChainForecaster, generate_mock_historical_data
from risk_scoring import SupplyChainRiskScorer, generate_mock_supplier_data
from ai_services.ai_copilot import SupplyChainAICopilot, initialize_knowledge_base
from .mongo import get_db, mongodb_healthy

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
    """Generate demand forecasts using AI"""
    try:
        # Initialize forecaster
        forecaster = SupplyChainForecaster()
        
        # Generate mock historical data
        historical_data = generate_mock_historical_data(days=365)
        
        # Train model
        training_results = forecaster.train(historical_data)
        
        # Generate forecasts
        current_data = {
            'current_demand': historical_data[-1]['demand'],
            'demand_7_days_ago': historical_data[-8]['demand'] if len(historical_data) > 7 else 0,
            'demand_30_days_ago': historical_data[-31]['demand'] if len(historical_data) > 30 else 0,
            'rolling_mean_7': sum(d['demand'] for d in historical_data[-7:]) / 7,
            'rolling_mean_30': sum(d['demand'] for d in historical_data[-30:]) / 30,
        }
        
        forecasts = forecaster.forecast(current_data, days_ahead=30)
        
        result = {
            'forecasts': forecasts[:10],  # Return first 10 days
            'model_accuracy': training_results['test_accuracy'],
            'feature_importance': training_results['feature_importance']
        }

        db = get_db()
        if db is not None:
            db.forecast_runs.insert_one({
                'created_at': timezone.now().isoformat(),
                'result': result,
            })

        return JsonResponse(result)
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
    """Generate risk assessment using AI"""
    try:
        # Initialize risk scorer
        risk_scorer = SupplyChainRiskScorer()
        
        # Generate mock supplier data
        suppliers = generate_mock_supplier_data()
        
        # Generate mock inventory data
        inventory_data = [
            {
                'id': f'item_{i}',
                'name': f'Product {i}',
                'quantity': 100 - i * 10,
                'min_stock_level': 20,
                'unit_price': 50 + i * 5,
                'category': 'electronics' if i % 2 == 0 else 'machinery',
                'days_since_last_sale': i * 15,
                'daily_demand': 5 + i
            }
            for i in range(10)
        ]
        
        # Calculate supplier risks
        supplier_risks = [risk_scorer.calculate_supplier_risk(supplier) for supplier in suppliers]
        
        # Calculate inventory risks
        inventory_risks = risk_scorer.calculate_inventory_risk(inventory_data)
        
        # Predict supply chain disruptions
        historical_data = [
            {
                'supplier_performance': 0.8 + i * 0.02,
                'inventory_levels': 0.7 + i * 0.01,
                'demand_volatility': 0.3 + i * 0.05,
                'weather_severity': 0.2,
                'geopolitical_risk': 0.1,
                'transportation_issues': 0.15,
                'disruption_occurred': i % 5 == 0
            }
            for i in range(50)
        ]
        
        current_conditions = {
            'supplier_performance': 0.85,
            'inventory_levels': 0.75,
            'demand_volatility': 0.4,
            'weather_severity': 0.3,
            'geopolitical_risk': 0.15,
            'transportation_issues': 0.2
        }
        
        disruption_prediction = risk_scorer.predict_supply_chain_disruptions(
            historical_data, current_conditions
        )
        
        result = {
            'risks': inventory_risks[:5],  # Return top 5
            'disruption_prediction': disruption_prediction,
            'overall_risk_score': disruption_prediction.get('disruption_probability', 0)
        }

        db = get_db()
        if db is not None:
            db.risk_assessments.insert_one({
                'created_at': timezone.now().isoformat(),
                'result': result,
            })

        return JsonResponse(result)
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
    """AI Copilot chat endpoint"""
    try:
        data = json.loads(request.body)
        user_query = data.get('query', '')
        
        if not user_query:
            return JsonResponse({
                'error': 'Query is required'
            }, status=400)
        
        # Initialize AI Copilot
        copilot = SupplyChainAICopilot()
        
        # Load knowledge base
        knowledge_base = initialize_knowledge_base()
        copilot.load_knowledge_base(knowledge_base)
        
        # Generate response
        response = copilot.generate_response(user_query)
        
        db = get_db()
        if db is not None:
            db.copilot_chats.insert_one({
                'created_at': timezone.now().isoformat(),
                'query': user_query,
                'response': response,
            })

        return JsonResponse(response)
    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'response': 'I apologize, but I encountered an error processing your request.'
        }, status=500)
