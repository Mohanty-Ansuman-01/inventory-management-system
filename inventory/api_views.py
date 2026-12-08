from django.db.models import F
from rest_framework import filters, mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import DjangoModelPermissions
from rest_framework.response import Response

from .models import Category, Supplier, Product, StockTransaction
from .serializers import (
    CategorySerializer,
    SupplierSerializer,
    ProductSerializer,
    StockTransactionSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class SupplierViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category", "supplier").order_by("id")
    serializer_class = ProductSerializer
    permission_classes = [DjangoModelPermissions]
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "sku"]

    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        products = self.get_queryset().filter(quantity__lte=F("reorder_level"))
        return Response(self.get_serializer(products, many=True).data)


class StockTransactionViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = StockTransaction.objects.select_related("product", "created_by").order_by("-created_at")
    serializer_class = StockTransactionSerializer
    permission_classes = [DjangoModelPermissions]