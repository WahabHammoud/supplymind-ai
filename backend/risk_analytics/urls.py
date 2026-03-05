from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import (
    AnalyticsViewSet,
    AnomalyDetectionViewSet,
    RiskEventViewSet,
    RiskMitigationViewSet,
    SupplierKPIViewSet,
    NotificationViewSet,
)

router = SimpleRouter()
router.register(r"risk-events", RiskEventViewSet, basename="riskevent")
router.register(r"supplier-kpis", SupplierKPIViewSet, basename="supplierkpi")
router.register(r"anomalies", AnomalyDetectionViewSet, basename="anomaly")
router.register(r"notifications", NotificationViewSet, basename="notification")

urlpatterns = [
    path("", include(router.urls)),
    path("analytics/query/", AnalyticsViewSet.as_view({"post": "query"}), name="analytics-query"),
    path("analytics/dashboard/", AnalyticsViewSet.as_view({"get": "dashboard"}), name="analytics-dashboard"),
]
