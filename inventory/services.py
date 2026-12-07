from django.db import transaction
from .models import Product, StockTransaction


class InventoryError(Exception):
    """Base class for inventory errors."""


class InvalidQuantityError(InventoryError):
    pass


class InsufficientStockError(InventoryError):
    pass


@transaction.atomic
def record_stock_transaction(product_id, transaction_type, quantity, user=None, note=""):
    if quantity <= 0:
        raise InvalidQuantityError("Quantity must be greater than zero.")

    if transaction_type not in (StockTransaction.IN, StockTransaction.OUT):
        raise InventoryError("Transaction type must be IN or OUT.")

    # Lock the row so two simultaneous requests can't corrupt the stock count
    product = Product.objects.select_for_update().get(pk=product_id)

    if transaction_type == StockTransaction.OUT:
        if quantity > product.quantity:
            raise InsufficientStockError(
                f"Only {product.quantity} units of {product.name} available."
            )
        product.quantity -= quantity
    else:
        product.quantity += quantity

    product.save()

    return StockTransaction.objects.create(
        product=product,
        transaction_type=transaction_type,
        quantity=quantity,
        note=note,
        created_by=user,
    )