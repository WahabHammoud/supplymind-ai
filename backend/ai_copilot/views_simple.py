"""
Simple AI Copilot Views - Ollama Integration
Replaces OpenAI with local Ollama AI
"""
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from api.mongo import get_db
from ai_services.ollama_service import OllamaService, ollama_service


class SimpleCopilotView(APIView):
    """AI Copilot using Ollama local AI"""
    
    permission_classes = [AllowAny]
    
    def __init__(self):
        super().__init__()
        self.ollama = OllamaService(model_name="llama3.2")
    
    def get(self, request):
        """Get copilot sessions from MongoDB"""
        try:
            db = get_db()
            if db is None:
                return Response({
                    'sessions': [],
                    'total': 0,
                    'message': 'Database temporarily unavailable'
                })
            
            # Get sessions from MongoDB
            sessions = list(db.copilot_sessions.find().sort('created_at', -1).limit(50))
            
            # Convert ObjectId to string and format dates
            for session in sessions:
                session['_id'] = str(session['_id'])
                if 'created_at' in session and hasattr(session['created_at'], 'isoformat'):
                    session['created_at'] = session['created_at'].isoformat()
            
            return Response({
                'sessions': sessions,
                'total': len(sessions)
            })
            
        except Exception as e:
            return Response({
                'error': 'Failed to fetch sessions',
                'message': str(e),
                'sessions': []
            }, status=500)
    
    def post(self, request):
        """Process copilot query with Ollama AI"""
        try:
            data = json.loads(request.body)
            query = data.get('query', '').strip()
            session_id = data.get('session_id')
            
            if not query:
                return Response({
                    'error': 'Query is required',
                    'response': 'Please provide a question or request.'
                }, status=400)
            
            # Build conversation context from previous messages
            context = ""
            
            db = get_db()
            if db is not None and session_id:
                # Get previous messages for context
                previous_messages = list(
                    db.copilot_messages.find({'session_id': session_id})
                    .sort('timestamp', -1)
                    .limit(5)
                )
                
                if previous_messages:
                    # Build context from recent conversation
                    context_parts = []
                    for msg in reversed(previous_messages):
                        role = msg.get('role', 'user')
                        content = msg.get('content', '')
                        if role == 'user':
                            context_parts.append(f"User: {content}")
                        else:
                            context_parts.append(f"Assistant: {content}")
                    
                    context = "Recent conversation:\n" + "\n".join(context_parts)
            
            # Generate response using Ollama
            print(f"DEBUG: Sending query to Ollama: {query[:100]}...")
            
            ai_result = self.ollama.generate_response(
                prompt=query,
                context=context
            )
            
            print(f"DEBUG: Ollama response status: {ai_result.get('status')}")
            
            if ai_result['status'] != 'success':
                # Return error but still allow conversation to continue
                error_msg = ai_result.get('response', 'AI service unavailable')
                return Response({
                    'response': f"I apologize, but I'm having trouble connecting to the AI service. Error: {error_msg}",
                    'sources': [],
                    'confidence': 0.0,
                    'session_id': session_id or 'default_session',
                    'timestamp': datetime.now().isoformat(),
                    'ai_status': 'error',
                    'ai_error': ai_result.get('error_type', 'unknown')
                })
            
            ai_response_text = ai_result['response']
            
            # Store in MongoDB
            if db is not None:
                # Get or create session
                if session_id:
                    session = db.copilot_sessions.find_one({'session_id': session_id})
                else:
                    session_id = str(uuid.uuid4())
                    session = {
                        'session_id': session_id,
                        'title': query[:50] + '...' if len(query) > 50 else query,
                        'created_at': datetime.now(),
                        'updated_at': datetime.now()
                    }
                    db.copilot_sessions.insert_one(session)
                
                # Add messages
                user_message = {
                    'session_id': session_id,
                    'role': 'user',
                    'content': query,
                    'timestamp': datetime.now(),
                    'created_at': datetime.now()
                }
                
                assistant_message = {
                    'session_id': session_id,
                    'role': 'assistant',
                    'content': ai_response_text,
                    'timestamp': datetime.now(),
                    'sources': [],
                    'confidence': 0.85,
                    'model': ai_result.get('model', 'llama2'),
                    'created_at': datetime.now()
                }
                
                db.copilot_messages.insert_one(user_message)
                db.copilot_messages.insert_one(assistant_message)
                
                # Update session
                db.copilot_sessions.update_one(
                    {'session_id': session_id},
                    {'$set': {'updated_at': datetime.now()}}
                )
            
            return Response({
                'response': ai_response_text,
                'sources': [],
                'confidence': 0.85,
                'session_id': session_id or 'default_session',
                'timestamp': datetime.now().isoformat(),
                'model': ai_result.get('model', 'llama2'),
                'ai_status': 'success',
                'generation_stats': {
                    'total_duration': ai_result.get('total_duration', 0),
                    'prompt_eval_count': ai_result.get('prompt_eval_count', 0),
                    'eval_count': ai_result.get('eval_count', 0)
                }
            })
            
        except Exception as e:
            print(f"DEBUG: Exception in copilot: {e}")
            import traceback
            traceback.print_exc()
            return Response({
                'error': 'Failed to process request',
                'message': str(e),
                'response': 'I apologize, but I encountered an error processing your request.'
            }, status=500)


class SimpleCopilotExportView(APIView):
    """Simple Export using MongoDB only"""
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Export copilot session from MongoDB"""
        try:
            data = json.loads(request.body)
            session_id = data.get('session_id')
            
            if not session_id:
                return Response({
                    'error': 'Session ID is required',
                    'message': 'Please provide a session ID to export.'
                }, status=400)
            
            db = get_db()
            if db is None:
                return Response({
                    'error': 'Database unavailable',
                    'message': 'Cannot export conversations at this time.'
                }, status=503)
            
            # Get session and messages
            session = db.copilot_sessions.find_one({'session_id': session_id})
            if not session:
                return Response({
                    'error': 'Session not found',
                    'message': 'The specified session does not exist.'
                }, status=404)
            
            messages = list(db.copilot_messages.find({'session_id': session_id}).sort('timestamp', 1))
            
            # Format for export
            export_data = {
                'session': {
                    'session_id': session_id,
                    'title': session.get('title', 'Untitled Chat'),
                    'created_at': session.get('created_at').isoformat() if session.get('created_at') else None,
                    'updated_at': session.get('updated_at').isoformat() if session.get('updated_at') else None,
                },
                'messages': [],
                'export_metadata': {
                    'exported_at': datetime.now().isoformat(),
                    'total_messages': len(messages),
                    'export_format': 'json'
                }
            }
            
            for msg in messages:
                msg_data = {
                    'id': str(msg.get('_id', '')),
                    'role': msg.get('role', ''),
                    'content': msg.get('content', ''),
                    'timestamp': msg.get('timestamp').isoformat() if msg.get('timestamp') else None,
                    'sources': msg.get('sources', []),
                    'confidence': msg.get('confidence', 0.0)
                }
                export_data['messages'].append(msg_data)
            
            return Response(export_data)
            
        except Exception as e:
            return Response({
                'error': 'Export failed',
                'message': str(e)
            }, status=500)

class SimpleCopilotHealthView(APIView):
    """Health check for copilot service with Ollama"""
    
    permission_classes = [AllowAny]
    
    def __init__(self):
        super().__init__()
        self.ollama = OllamaService()
    
    def get(self, request):
        """Check copilot service health"""
        try:
            # Test Ollama health
            ollama_health = self.ollama.health_check()
            
            # Test database connection
            db = get_db()
            db_healthy = db is not None
            
            # Determine overall status
            if ollama_health.get('status') == 'healthy' and db_healthy:
                overall_status = 'healthy'
            elif ollama_health.get('status') == 'offline':
                overall_status = 'degraded'
            else:
                overall_status = 'degraded'
            
            return Response({
                'status': overall_status,
                'services': {
                    'database': 'online' if db_healthy else 'offline',
                    'ai_copilot': 'online' if ollama_health.get('status') == 'healthy' else 'offline',
                    'ollama': ollama_health,
                    'session_management': 'online' if db_healthy else 'offline',
                    'export': 'online' if db_healthy else 'offline'
                },
                'timestamp': datetime.now().isoformat(),
                'version': '2.1.0-ollama',
                'ai_service': 'ollama',
                'model': 'llama2'
            })
            
        except Exception as e:
            return Response({
                'status': 'error',
                'message': str(e),
                'timestamp': datetime.now().isoformat()
            }, status=500)


class OllamaStatusView(APIView):
    """Detailed Ollama status and model management"""
    
    permission_classes = [AllowAny]
    
    def __init__(self):
        super().__init__()
        self.ollama = OllamaService()  # Uses llama3.2 by default
    
    def get(self, request):
        """Get Ollama status and available models"""
        try:
            # Get health status
            health = self.ollama.health_check()
            
            # Get available models
            models_info = self.ollama.list_models()
            
            return Response({
                'status': health.get('status', 'unknown'),
                'service': 'ollama',
                'base_url': health.get('base_url', 'http://localhost:11434'),
                'model': health.get('model', 'llama2'),
                'model_available': health.get('model_available', False),
                'available_models': models_info.get('models', []) if models_info.get('status') == 'success' else [],
                'timestamp': datetime.now().isoformat()
            })
            
        except Exception as e:
            return Response({
                'status': 'error',
                'message': str(e),
                'timestamp': datetime.now().isoformat()
            }, status=500)
    
    def post(self, request):
        """Pull a model or perform Ollama operations"""
        try:
            data = json.loads(request.body)
            action = data.get('action', 'status')
            model_name = data.get('model', 'llama2')
            
            if action == 'pull':
                result = self.ollama.pull_model(model_name)
                return Response(result)
            elif action == 'health':
                health = self.ollama.health_check()
                return Response(health)
            else:
                return Response({
                    'status': 'error',
                    'message': f'Unknown action: {action}'
                }, status=400)
                
        except Exception as e:
            return Response({
                'status': 'error',
                'message': str(e)
            }, status=500)


class AnalyticsDashboardView(APIView):
    """Simple analytics dashboard data endpoint"""

    permission_classes = [AllowAny]

    def get(self, request):
        """Return analytics dashboard data"""
        try:
            # Mock analytics data - in production this would come from database
            analytics_data = {
                'total_inventory': 12543,
                'total_orders': 892,
                'total_suppliers': 47,
                'total_revenue': 1250000,
                'pending_orders': 23,
                'low_stock_items': 8,
                'recent_anomalies': 3,
                'risk_score': 7.5,
                'last_updated': timezone.now().isoformat()
            }

            return Response({
                'success': True,
                'data': analytics_data
            })

        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=500)


class AIDashboardView(APIView):
    """AI dashboard data endpoint"""

    permission_classes = [AllowAny]

    def get(self, request):
        """Return AI dashboard data"""
        try:
            # Get AI service statuses
            ollama_service = OllamaService()
            ollama_status = ollama_service.health_check()

            # Mock AI service data - in production this would come from database
            ai_services = [
                {
                    'name': 'AI Copilot',
                    'status': 'online',
                    'latency': 150,
                    'description': 'Natural language processing and chat assistance'
                },
                {
                    'name': 'Ollama Service',
                    'status': 'online' if ollama_status.get('status') == 'healthy' else 'offline',
                    'latency': 200,
                    'description': f'Local AI model: {ollama_status.get("model", "llama3.2")}'
                },
                {
                    'name': 'Session Management',
                    'status': 'online',
                    'latency': 50,
                    'description': 'Chat session storage and management'
                },
                {
                    'name': 'Export Service',
                    'status': 'online',
                    'latency': 100,
                    'description': 'Conversation export to JSON'
                }
            ]

            # Determine overall status
            overall_status = 'healthy'
            for service in ai_services:
                if service['status'] == 'offline':
                    overall_status = 'down'
                    break
                elif service['status'] == 'degraded':
                    overall_status = 'degraded'

            # Mock performance stats
            performance_stats = {
                'totalQueries': 1234,
                'avgResponseTime': 1250,
                'successRate': 88.9,
                'activeSessions': 5
            }

            # Mock recent activity
            recent_activity = [
                {
                    'type': 'success',
                    'message': 'AI Copilot responded to inventory query',
                    'timestamp': (timezone.now() - timedelta(minutes=10)).strftime('%Y-%m-%d %H:%M:%S')
                },
                {
                    'type': 'info',
                    'message': 'New chat session created',
                    'timestamp': (timezone.now() - timedelta(minutes=15)).strftime('%Y-%m-%d %H:%M:%S')
                },
                {
                    'type': 'success',
                    'message': 'Conversation exported successfully',
                    'timestamp': (timezone.now() - timedelta(minutes=20)).strftime('%Y-%m-%d %H:%M:%S')
                }
            ]

            return Response({
                'success': True,
                'data': {
                    'overallStatus': overall_status,
                    'services': ai_services,
                    'stats': performance_stats,
                    'recentActivity': recent_activity,
                    'ollamaStatus': ollama_status,
                    'lastUpdated': timezone.now().isoformat()
                }
            })

        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=500)


class ChartDataView(APIView):
    """Chart data endpoint for analytics visualizations"""

    permission_classes = [AllowAny]

    def get(self, request):
        """Return time-series chart data for inventory trends and order volume"""
        try:
            period = request.GET.get('period', '7d')

            # Import chart data manager
            from ai_services.chart_data_manager import chart_data_manager

            # Initialize collections if needed
            chart_data_manager.initialize_collections()

            # Get real data from MongoDB
            chart_data = chart_data_manager.get_chart_data(period)

            return Response({
                'success': True,
                'data': chart_data
            })

        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=500)


class AIInsightsView(APIView):
    """AI insights and recommendations endpoint"""

    permission_classes = [AllowAny]

    def get(self, request):
        """Return AI-generated insights and recommendations"""
        try:
            # Import chart data manager
            from ai_services.chart_data_manager import chart_data_manager

            # Initialize collections if needed
            chart_data_manager.initialize_collections()

            # Get AI insights
            insights = chart_data_manager.get_ai_insights()

            # Generate real-time AI analysis based on current data
            current_data = chart_data_manager.get_chart_data('7d')

            # AI-powered analysis
            ai_analysis = self._generate_ai_analysis(current_data)

            return Response({
                'success': True,
                'data': {
                    'insights': insights,
                    'ai_analysis': ai_analysis,
                    'lastUpdated': timezone.now().isoformat()
                }
            })

        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=500)

    def _generate_ai_analysis(self, chart_data):
        """Generate AI-powered analysis of current supply chain data"""
        inventory_trend = chart_data['inventoryTrends']
        order_trend = chart_data['orderVolume']
        revenue_trend = chart_data['revenueTrends']

        analysis = {
            'inventory_health': self._analyze_inventory_health(inventory_trend),
            'demand_patterns': self._analyze_demand_patterns(order_trend),
            'revenue_performance': self._analyze_revenue_performance(revenue_trend),
            'recommendations': self._generate_recommendations(inventory_trend, order_trend, revenue_trend),
            'risks': self._identify_risks(inventory_trend, order_trend, revenue_trend)
        }

        return analysis

    def _analyze_inventory_health(self, inventory_data):
        """Analyze inventory health using AI"""
        current = inventory_data['current']
        average = inventory_data['average']
        change = inventory_data['change']

        if current > average * 1.2:
            status = 'overstocked'
            message = f"Inventory is {abs(change)}% above average. Consider reducing stock levels."
        elif current < average * 0.8:
            status = 'understocked'
            message = f"Inventory is {abs(change)}% below average. Risk of stockouts."
        else:
            status = 'optimal'
            message = "Inventory levels are within optimal range."

        return {
            'status': status,
            'message': message,
            'current_level': current,
            'average_level': average,
            'trend': 'increasing' if change > 0 else 'decreasing'
        }

    def _analyze_demand_patterns(self, order_data):
        """Analyze demand patterns using AI"""
        current = order_data['current']
        average = order_data['average']
        change = order_data['change']

        if change > 15:
            pattern = 'increasing'
            message = f"Demand is up {change}%. Prepare for higher order volume."
        elif change < -15:
            pattern = 'decreasing'
            message = f"Demand is down {abs(change)}%. Consider adjusting inventory."
        else:
            pattern = 'stable'
            message = "Demand patterns are stable and predictable."

        return {
            'pattern': pattern,
            'message': message,
            'current_orders': current,
            'average_orders': average,
            'weekly_total': order_data['total']
        }

    def _analyze_revenue_performance(self, revenue_data):
        """Analyze revenue performance using AI"""
        current = revenue_data['current']
        average = revenue_data['average']
        change = revenue_data['change']

        if change > 10:
            performance = 'excellent'
            message = f"Revenue performance is excellent with {change}% growth."
        elif change > 0:
            performance = 'good'
            message = f"Revenue is growing at {change}%. Good performance."
        elif change > -10:
            performance = 'stable'
            message = f"Revenue is stable with {change}% change."
        else:
            performance = 'concerning'
            message = f"Revenue is declining by {abs(change)}%. Needs attention."

        return {
            'performance': performance,
            'message': message,
            'current_revenue': current,
            'average_revenue': average,
            'total_revenue': revenue_data['total']
        }

    def _generate_recommendations(self, inventory, orders, revenue):
        """Generate AI-powered recommendations"""
        recommendations = []

        # Inventory recommendations
        if inventory['change'] > 20:
            recommendations.append({
                'type': 'inventory',
                'priority': 'high',
                'title': 'Optimize Inventory Levels',
                'description': 'Consider implementing just-in-time inventory practices to reduce carrying costs.'
            })

        # Demand recommendations
        if orders['change'] > 25:
            recommendations.append({
                'type': 'demand',
                'priority': 'high',
                'title': 'Scale Operations',
                'description': 'High demand growth detected. Consider expanding production capacity.'
            })

        # Revenue recommendations
        if revenue['change'] < -5:
            recommendations.append({
                'type': 'pricing',
                'priority': 'medium',
                'title': 'Review Pricing Strategy',
                'description': 'Revenue decline detected. Consider dynamic pricing or promotional campaigns.'
            })

        # General AI recommendations
        recommendations.append({
            'type': 'ai_optimization',
            'priority': 'medium',
            'title': 'AI-Powered Forecasting',
            'description': 'Enable AI forecasting to predict demand patterns and optimize inventory.'
        })

        return recommendations[:3]  # Limit to top 3 recommendations

    def _identify_risks(self, inventory, orders, revenue):
        """Identify potential risks using AI analysis"""
        risks = []

        if inventory['current'] < inventory['average'] * 0.7:
            risks.append({
                'type': 'stockout',
                'severity': 'high',
                'title': 'Stockout Risk',
                'description': 'Current inventory levels are critically low. Risk of lost sales.'
            })

        if orders['change'] < -20:
            risks.append({
                'type': 'demand_drop',
                'severity': 'medium',
                'title': 'Demand Decline',
                'description': 'Significant drop in order demand detected. Monitor market conditions.'
            })

        if revenue['change'] < -15:
            risks.append({
                'type': 'revenue_decline',
                'severity': 'high',
                'title': 'Revenue Decline',
                'description': 'Revenue is declining significantly. Immediate action required.'
            })

        return risks


class AnalyticsDashboardView(APIView):
    """Analytics dashboard KPI data endpoint"""

    permission_classes = [AllowAny]

    def get(self, request):
        """Return KPI data for analytics dashboard"""
        try:
            period = request.GET.get('period', '7d')

            # Import chart data manager
            from ai_services.chart_data_manager import chart_data_manager

            # Initialize collections if needed
            chart_data_manager.initialize_collections()

            # Get chart data to calculate KPIs
            chart_data = chart_data_manager.get_chart_data(period)

            # Calculate KPI values from chart data
            inventory_current = chart_data['inventoryTrends']['current']
            orders_current = chart_data['orderVolume']['current']
            revenue_current = chart_data['revenueTrends']['current']

            # Calculate some derived KPIs
            # Use realistic multipliers for demonstration
            total_inventory = inventory_current
            total_orders = orders_current
            total_suppliers = max(10, int(total_orders / 50))  # Rough estimate
            total_revenue = revenue_current

            # Mock some additional KPIs that would come from other sources
            pending_orders = max(1, int(total_orders * 0.05))  # 5% pending
            low_stock_items = max(1, int(total_inventory * 0.02))  # 2% low stock
            recent_anomalies = max(0, int(total_orders * 0.03))  # 3% anomalies

            # Calculate risk score based on various factors
            risk_score = self._calculate_risk_score(chart_data)

            return Response({
                'success': True,
                'data': {
                    'total_inventory': total_inventory,
                    'total_orders': total_orders,
                    'total_suppliers': total_suppliers,
                    'total_revenue': total_revenue,
                    'pending_orders': pending_orders,
                    'low_stock_items': low_stock_items,
                    'recent_anomalies': recent_anomalies,
                    'risk_score': risk_score,
                    'period': period,
                    'lastUpdated': timezone.now().isoformat()
                }
            })

        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=500)

    def _calculate_risk_score(self, chart_data):
        """Calculate risk score based on various metrics"""
        inventory_trend = chart_data['inventoryTrends']
        order_trend = chart_data['orderVolume']
        revenue_trend = chart_data['revenueTrends']

        # Base risk score from 0-10
        base_risk = 5.0

        # Adjust based on trends
        if inventory_trend['change'] > 30 or inventory_trend['change'] < -30:
            base_risk += 2.0  # High volatility
        elif inventory_trend['change'] > 15 or inventory_trend['change'] < -15:
            base_risk += 1.0  # Moderate volatility

        if order_trend['change'] < -20:
            base_risk += 1.5  # Demand drop
        elif order_trend['change'] > 30:
            base_risk += 0.5  # Demand spike (can be good or risky)

        if revenue_trend['change'] < -15:
            base_risk += 2.0  # Revenue decline
        elif revenue_trend['change'] < -5:
            base_risk += 1.0  # Revenue dip

        # Ensure risk score is between 0 and 10
        return round(max(0, min(10, base_risk)), 1)


class DashboardView(APIView):
    """Main dashboard statistics endpoint"""

    permission_classes = [AllowAny]

    def get(self, request):
        """Return dashboard statistics from MongoDB"""
        try:
            # Import dashboard data manager
            from ai_services.dashboard_data_manager import DashboardDataManager
            from api.mongo import get_db

            db = get_db()
            dashboard_manager = DashboardDataManager(db)

            # Initialize collections if needed
            dashboard_manager.initialize_collections()

            # Get dashboard stats
            stats = dashboard_manager.get_dashboard_stats()

            return Response({
                'success': True,
                'data': stats
            })

        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=500)
