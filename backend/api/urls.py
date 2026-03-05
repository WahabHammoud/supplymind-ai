"""
URL configuration for api project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from . import views
from . import import_views
from . import automation_views
# Import AI Copilot views
from ai_copilot.views_simple import (
    SimpleCopilotView, SimpleCopilotHealthView,
    OllamaStatusView, AnalyticsDashboardView, AIDashboardView, ChartDataView, AIInsightsView,
    DashboardView
)
# from ai_copilot.views import SimpleCopilotExportView

urlpatterns = [
    path('api/', views.api_root, name='api_root'),
    path('api/health/', views.health_check, name='health_check'),

    # Core platform endpoints
    path('api/core/', include([
        path('info/', views.api_info, name='api_info'),
        path('dashboard/', views.dashboard_data, name='dashboard_data'),
    ])),

    # AI-powered endpoints
    path('api/ai/', include([
        path('forecasts/', views.demand_forecasts, name='demand_forecasts'),
        path('risks/', views.risk_assessment, name='risk_assessment'),
        path('copilot/sessions/', SimpleCopilotView.as_view(), name='copilot_sessions'),
        # path('copilot/export/', SimpleCopilotExportView.as_view(), name='copilot_export'),
        path('copilot/health/', SimpleCopilotHealthView.as_view(), name='copilot_health'),
        path('copilot/chat/', SimpleCopilotView.as_view(), name='copilot_chat_enhanced'),
        path('copilot/ollama-status/', OllamaStatusView.as_view(), name='ollama_status'),
        path('analytics/dashboard/', AnalyticsDashboardView.as_view(), name='analytics_dashboard'),
        path('analytics/charts/', ChartDataView.as_view(), name='chart_data'),
        path('ai/insights/', AIInsightsView.as_view(), name='ai_insights'),
        path('ai-dashboard/data/', AIDashboardView.as_view(), name='ai_dashboard_data'),
        path('dashboard/', DashboardView.as_view(), name='main_dashboard'),
        # path('copilot/', views.copilot_chat, name='copilot_chat'),  # Temporarily disabled
        path('anomalies/', views.anomaly_detection, name='anomaly_detection'),
        path('anomalies/detect/', views.detect_custom_anomalies, name='detect_custom_anomalies'),
        path('anomalies/statistics/', views.anomaly_statistics, name='anomaly_statistics'),
    ])),

    # Import endpoints
    path('api/import/excel/', import_views.import_excel_file, name='import_excel_file'),
    path('api/import/status/', import_views.import_status, name='import_status'),

    # Automation endpoints
    path('api/automation/import-excel/', automation_views.automated_excel_import, name='automated_excel_import'),
    path('api/automation/status/<str:task_id>/', automation_views.get_automation_status, name='get_automation_status'),
    path('api/automation/tasks/', automation_views.list_automation_tasks, name='list_automation_tasks'),

    # API documentation
    path('api/docs/', include([
        path('schema/', SpectacularAPIView.as_view(), name='schema'),
        path('swagger/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
        path('redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    ])),

    # Domain modules
    path('api/inventory/', include('inventory.urls')),
    path('api/orders/', include('orders.urls')),
    path('api/risk-analytics/', include('risk_analytics.urls')),
]
