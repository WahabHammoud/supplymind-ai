from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import PurchaseOrderViewSet, SalesOrderViewSet

router = SimpleRouter()
router.register(r"purchase-orders", PurchaseOrderViewSet, basename="purchaseorder")
router.register(r"sales-orders", SalesOrderViewSet, basename="salesorder")

app_name = "orders"

urlpatterns = [
    path("", include(router.urls)),
]
