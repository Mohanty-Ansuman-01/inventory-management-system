from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum, DecimalField, ExpressionWrapper, Q
from django.shortcuts import render

from .models import Category, Product, StockTransaction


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