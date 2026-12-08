from rest_framework.routers import DefaultRouter

from .api_views import (
    CategoryViewSet,
    SupplierViewSet,
    ProductViewSet,
    StockTransactionViewSet,
)

router = DefaultRouter()
router.register("products", ProductViewSet, basename="api-product")
router.register("categories", CategoryViewSet, basename="api-category")
router.register("suppliers", SupplierViewSet, basename="api-supplier")
router.register("transactions", StockTransactionViewSet, basename="api-transaction")

urlpatterns = router.urls