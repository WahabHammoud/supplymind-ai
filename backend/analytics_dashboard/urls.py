from django.urls import path
from . import views

app_name = 'analytics_dashboard'

urlpatterns = [
    # Analytics dashboard data
    path('analytics/data/', views.analytics_dashboard_data, name='analytics_data'),

    # AI dashboard data
    path('ai-dashboard/data/', views.ai_dashboard_data, name='ai_dashboard_data'),

    # Real-time metrics
    path('real-time/metrics/', views.real_time_metrics, name='real_time_metrics'),

    # Service monitoring (internal APIs)
    path('ai-service/status/update/', views.update_ai_service_status, name='update_ai_service_status'),
    path('ai-activity/log/', views.log_ai_activity, name='log_ai_activity'),
]
