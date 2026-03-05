from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Avg, Count, Sum, F
from django.db.models.functions import TruncDate, TruncHour
import json
from datetime import timedelta
from .models import (
    AnalyticsKPI, AnalyticsMetric, AIServiceStatus,
    AIPerformanceStats, AIActivityLog, RealTimeMetric
)
from ai_services.ollama_service import OllamaService


@require_http_methods(["GET"])
def analytics_dashboard_data(request):
    """API endpoint for analytics dashboard data"""
    try:
        # Get KPIs by category
        kpis = AnalyticsKPI.objects.all()
        kpi_data = {
            'inventory': [],
            'orders': [],
            'risk': [],
            'financial': []
        }

        for kpi in kpis:
            kpi_dict = {
                'id': kpi.id,
                'name': kpi.name,
                'value': kpi.value,
                'unit': kpi.unit,
                'description': kpi.description,
                'target_value': kpi.target_value,
                'status': kpi.status,
                'last_updated': kpi.last_updated.isoformat()
            }
            if kpi.category in kpi_data:
                kpi_data[kpi.category].append(kpi_dict)

        # Get recent metrics for charts (last 30 days)
        thirty_days_ago = timezone.now() - timedelta(days=30)
        metrics = AnalyticsMetric.objects.filter(
            timestamp__gte=thirty_days_ago
        ).order_by('timestamp')

        chart_data = {}
        for metric in metrics:
            if metric.category not in chart_data:
                chart_data[metric.category] = []
            chart_data[metric.category].append({
                'name': metric.name,
                'value': metric.value,
                'timestamp': metric.timestamp.isoformat(),
                'period': metric.period
            })

        # Calculate summary statistics
        summary = {
            'total_kpis': kpis.count(),
            'healthy_kpis': kpis.filter(status='good').count(),
            'warning_kpis': kpis.filter(status='warning').count(),
            'critical_kpis': kpis.filter(status='critical').count(),
            'last_updated': timezone.now().isoformat()
        }

        return JsonResponse({
            'success': True,
            'data': {
                'kpis': kpi_data,
                'charts': chart_data,
                'summary': summary
            }
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def ai_dashboard_data(request):
    """API endpoint for AI dashboard data"""
    try:
        # Get AI service statuses
        services = AIServiceStatus.objects.all()
        services_data = []
        overall_status = 'healthy'

        for service in services:
            service_dict = {
                'name': service.service_name,
                'display_name': service.get_service_name_display(),
                'status': service.status,
                'last_check': service.last_check.isoformat(),
                'response_time': service.response_time,
                'version': service.version,
                'uptime_percentage': service.uptime_percentage,
                'is_healthy': service.is_healthy,
                'status_color': service.status_color
            }
            services_data.append(service_dict)

            # Determine overall status
            if service.status == 'down':
                overall_status = 'down'
            elif service.status == 'degraded' and overall_status == 'healthy':
                overall_status = 'degraded'

        # Get performance stats (last 24 hours)
        yesterday = timezone.now() - timedelta(hours=24)
        perf_stats = AIPerformanceStats.objects.filter(
            date__gte=yesterday.date()
        ).aggregate(
            total_queries=Sum('total_queries'),
            successful_queries=Sum('successful_queries'),
            avg_response_time=Avg('average_response_time')
        )

        # Calculate success rate
        total_queries = perf_stats['total_queries'] or 0
        successful_queries = perf_stats['successful_queries'] or 0
        success_rate = (successful_queries / total_queries * 100) if total_queries > 0 else 0

        # Get recent activity (last 50 activities)
        recent_activity = AIActivityLog.objects.all()[:50]
        activity_data = []
        for activity in recent_activity:
            activity_data.append({
                'id': activity.id,
                'service_name': activity.service_name,
                'activity_type': activity.activity_type,
                'message': activity.message,
                'timestamp': activity.timestamp.isoformat(),
                'response_time': activity.response_time,
                'success': activity.success
            })

        # Get Ollama specific data
        ollama_service = OllamaService()
        ollama_status = {
            'status': 'unknown',
            'model': 'llama3.2',
            'model_available': False,
            'available_models': []
        }

        try:
            health = ollama_service.health_check()
            ollama_status.update(health)

            if ollama_status['status'] == 'healthy':
                models = ollama_service.list_models()
                ollama_status['available_models'] = models.get('models', [])
                ollama_status['model_available'] = True
        except:
            pass

        stats = {
            'totalQueries': total_queries,
            'successRate': round(success_rate, 1),
            'avgResponseTime': perf_stats['avg_response_time'] or 0,
            'activeSessions': AIActivityLog.objects.filter(
                timestamp__gte=timezone.now() - timedelta(hours=1)
            ).values('session_id').distinct().count()
        }

        return JsonResponse({
            'success': True,
            'data': {
                'overallStatus': overall_status,
                'services': services_data,
                'stats': stats,
                'recentActivity': activity_data,
                'ollamaStatus': ollama_status,
                'lastUpdated': timezone.now().isoformat()
            }
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["POST"])
@csrf_exempt
def update_ai_service_status(request):
    """Update AI service status (called by monitoring system)"""
    try:
        data = json.loads(request.body)

        service, created = AIServiceStatus.objects.get_or_create(
            service_name=data['service_name']
        )

        service.status = data.get('status', 'unknown')
        service.response_time = data.get('response_time')
        service.error_message = data.get('error_message', '')
        service.version = data.get('version', '')
        service.metadata = data.get('metadata', {})
        service.save()

        return JsonResponse({'success': True})

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["POST"])
@csrf_exempt
def log_ai_activity(request):
    """Log AI activity (called by AI services)"""
    try:
        data = json.loads(request.body)

        activity = AIActivityLog.objects.create(
            service_name=data['service_name'],
            activity_type=data['activity_type'],
            message=data['message'],
            user_id=data.get('user_id', ''),
            session_id=data.get('session_id', ''),
            response_time=data.get('response_time'),
            success=data.get('success', True),
            metadata=data.get('metadata', {})
        )

        # Update performance stats
        now = timezone.now()
        stats, created = AIPerformanceStats.objects.get_or_create(
            service_name=data['service_name'],
            date=now.date(),
            hour=now.hour
        )

        stats.total_queries += 1
        if data.get('success', True):
            stats.successful_queries += 1
        else:
            stats.failed_queries += 1

        if data.get('response_time'):
            # Update average response time
            current_avg = stats.average_response_time
            total_queries = stats.total_queries
            new_response_time = data['response_time']

            stats.average_response_time = ((current_avg * (total_queries - 1)) + new_response_time) / total_queries
            stats.peak_response_time = max(stats.peak_response_time, new_response_time)

        stats.save()

        return JsonResponse({'success': True, 'activity_id': activity.id})

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def real_time_metrics(request):
    """Get real-time metrics for live dashboard updates"""
    try:
        metrics = RealTimeMetric.objects.all()
        metrics_data = []

        for metric in metrics:
            metrics_data.append({
                'name': metric.name,
                'value': metric.value,
                'unit': metric.unit,
                'category': metric.category,
                'last_updated': metric.last_updated.isoformat(),
                'is_stale': metric.is_stale
            })

        return JsonResponse({
            'success': True,
            'data': metrics_data,
            'timestamp': timezone.now().isoformat()
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
