from django.contrib import admin, messages
from .models import Category, Supplier, Product, StockTransaction
from .services import record_stock_transaction, InventoryError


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
    readonly_fields = ["quantity"]


@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ["product", "transaction_type", "quantity", "created_by", "created_at"]
    list_filter = ["transaction_type"]

    def save_model(self, request, obj, form, change):
        if change:
            self.message_user(request, "Transactions cannot be edited.", messages.ERROR)
            return
        try:
            record_stock_transaction(
                obj.product_id, obj.transaction_type, obj.quantity,
                user=request.user, note=obj.note,
            )
        except InventoryError as e:
            self.message_user(request, str(e), messages.ERROR)

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False