from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AnalyticsViewSet,
    AnomalyDetectionViewSet,
    RiskEventViewSet,
    RiskMitigationViewSet,
    SupplierKPIViewSet,
)

router = DefaultRouter()
router.register(r"risk-events", RiskEventViewSet, basename="riskevent")
router.register(r"supplier-kpis", SupplierKPIViewSet, basename="supplierkpi")
router.register(r"anomalies", AnomalyDetectionViewSet, basename="anomaly")
router.register(r"mitigations", RiskMitigationViewSet, basename="riskmitigation")

urlpatterns = [
    path("", include(router.urls)),
    path("analytics/query/", AnalyticsViewSet.as_view({"post": "query"}), name="analytics-query"),
    path("analytics/dashboard/", AnalyticsViewSet.as_view({"get": "dashboard"}), name="analytics-dashboard"),
    path("risk-events/<str:pk>/score/", RiskEventViewSet.as_view({"post": "calculate_score"}), name="risk-event-score"),
    path("anomalies/detect/", AnomalyDetectionViewSet.as_view({"post": "detect"}), name="anomaly-detect"),
    path(
        "anomalies/by-supplier/<str:supplier_id>/",
        AnomalyDetectionViewSet.as_view({"get": "by_supplier"}),
        name="anomaly-by-supplier",
    ),
]
