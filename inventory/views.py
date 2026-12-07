from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum, DecimalField, ExpressionWrapper, Q
from django.shortcuts import render, redirect, get_object_or_404

from .forms import ProductForm, StockMovementForm
from .models import Category, Product, StockTransaction
from .services import record_stock_transaction, InventoryError


@login_required
def dashboard(request):
    products = Product.objects.all()
    total_value = products.aggregate(
        total=Sum(
            ExpressionWrapper(
                F("quantity") * F("price"),
                output_field=DecimalField(max_digits=14, decimal_places=2),
            )
        )
    )["total"] or 0

    context = {
        "total_products": products.count(),
        "total_value": total_value,
        "low_stock_products": products.filter(quantity__lte=F("reorder_level")),
        "recent_transactions": StockTransaction.objects.select_related(
            "product", "created_by"
        )[:10],
    }
    return render(request, "inventory/dashboard.html", context)


@login_required
def product_list(request):
    products = Product.objects.select_related("category", "supplier")

    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")

    if query:
        products = products.filter(Q(name__icontains=query) | Q(sku__icontains=query))
    if category_id:
        products = products.filter(category_id=category_id)

    context = {
        "products": products,
        "categories": Category.objects.all(),
        "query": query,
        "selected_category": category_id,
    }
    return render(request, "inventory/product_list.html", context)


@login_required
def product_create(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product added. Record a Stock In to add quantity.")
        return redirect("product_list")
    return render(request, "inventory/product_form.html", {"form": form, "title": "Add Product"})


@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect("product_list")
    return render(request, "inventory/product_form.html", {"form": form, "title": "Edit Product"})


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("product_list")
    return render(request, "inventory/product_confirm_delete.html", {"product": product})


@login_required
def stock_move(request):
    form = StockMovementForm(request.POST or None, initial={"product": request.GET.get("product")})
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            record_stock_transaction(
                data["product"].id,
                data["transaction_type"],
                data["quantity"],
                user=request.user,
                note=data["note"],
            )
            messages.success(request, "Stock updated successfully.")
            return redirect("transaction_list")
        except InventoryError as e:
            messages.error(request, str(e))
    return render(request, "inventory/stock_move.html", {"form": form})


@login_required
def transaction_list(request):
    transactions = StockTransaction.objects.select_related("product", "created_by")[:100]
    return render(request, "inventory/transaction_list.html", {"transactions": transactions})