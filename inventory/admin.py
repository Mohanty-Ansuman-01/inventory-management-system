from django.contrib import admin
from .models import Category, Supplier, Product, StockTransaction


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ["name", "phone", "email"]
    search_fields = ["name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "sku", "category", "price", "quantity", "reorder_level"]
    search_fields = ["name", "sku"]
    list_filter = ["category", "supplier"]


@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ["product", "transaction_type", "quantity", "created_by", "created_at"]
    list_filter = ["transaction_type"]