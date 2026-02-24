from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PurchaseOrderViewSet, SalesOrderViewSet

router = DefaultRouter()
router.register(r"purchase-orders", PurchaseOrderViewSet, basename="purchaseorder")
router.register(r"sales-orders", SalesOrderViewSet, basename="salesorder")

app_name = "orders"

urlpatterns = [
    path("", include(router.urls)),
]
