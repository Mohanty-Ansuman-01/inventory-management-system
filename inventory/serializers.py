from rest_framework import serializers

from .models import Category, Supplier, Product, StockTransaction
from .services import record_stock_transaction, InventoryError


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description"]


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ["id", "name", "phone", "email", "address"]


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True, allow_null=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            "id", "name", "sku", "category", "category_name",
            "supplier", "supplier_name", "price", "quantity",
            "reorder_level", "is_low_stock",
        ]
        read_only_fields = ["quantity"]  # stock changes only through transactions


class StockTransactionSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    created_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = StockTransaction
        fields = [
            "id", "product", "product_name", "transaction_type",
            "quantity", "note", "created_by", "created_at",
        ]
        read_only_fields = ["created_at"]

    def create(self, validated_data):
        request = self.context["request"]
        try:
            return record_stock_transaction(
                validated_data["product"].id,
                validated_data["transaction_type"],
                validated_data["quantity"],
                user=request.user,
                note=validated_data.get("note", ""),
            )
        except InventoryError as e:
            raise serializers.ValidationError({"detail": str(e)})