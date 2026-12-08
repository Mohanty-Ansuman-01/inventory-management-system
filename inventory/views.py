import csv

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import F, Sum, DecimalField, ExpressionWrapper, Q
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.dateparse import parse_date
from openpyxl import Workbook
from openpyxl.styles import Font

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
@permission_required("inventory.add_product", raise_exception=True)
def product_create(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product added. Record a Stock In to add quantity.")
        return redirect("product_list")
    return render(request, "inventory/product_form.html", {"form": form, "title": "Add Product"})


@login_required
@permission_required("inventory.change_product", raise_exception=True)
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect("product_list")
    return render(request, "inventory/product_form.html", {"form": form, "title": "Edit Product"})


@login_required
@permission_required("inventory.delete_product", raise_exception=True)
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("product_list")
    return render(request, "inventory/product_confirm_delete.html", {"product": product})


@login_required
@permission_required("inventory.add_stocktransaction", raise_exception=True)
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


@login_required
def reports(request):
    products = Product.objects.select_related("category")
    rows = []
    total_value = 0
    for p in products:
        value = p.quantity * p.price
        total_value += value
        rows.append({"product": p, "value": value})
    return render(request, "inventory/reports.html", {"rows": rows, "total_value": total_value})


@login_required
def export_stock_excel(request):
    low_only = request.GET.get("low") == "1"
    products = Product.objects.select_related("category", "supplier")
    if low_only:
        products = products.filter(quantity__lte=F("reorder_level"))

    wb = Workbook()
    ws = wb.active
    ws.title = "Stock Report"
    ws.append(["Name", "SKU", "Category", "Supplier", "Price", "Quantity", "Reorder Level", "Stock Value"])
    for cell in ws[1]:
        cell.font = Font(bold=True)

    for p in products:
        ws.append([
            p.name,
            p.sku,
            p.category.name,
            p.supplier.name if p.supplier else "",
            float(p.price),
            p.quantity,
            p.reorder_level,
            float(p.price * p.quantity),
        ])

    filename = "low_stock_report.xlsx" if low_only else "stock_report.xlsx"
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    wb.save(response)
    return response


@login_required
def export_transactions_csv(request):
    transactions = StockTransaction.objects.select_related("product", "created_by")
    date_from = parse_date(request.GET.get("from", ""))
    date_to = parse_date(request.GET.get("to", ""))
    if date_from:
        transactions = transactions.filter(created_at__date__gte=date_from)
    if date_to:
        transactions = transactions.filter(created_at__date__lte=date_to)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="transactions.csv"'
    writer = csv.writer(response)
    writer.writerow(["Date", "Product", "SKU", "Type", "Quantity", "Note", "By"])
    for t in transactions:
        writer.writerow([
            t.created_at.strftime("%Y-%m-%d %H:%M"),
            t.product.name,
            t.product.sku,
            t.transaction_type,
            t.quantity,
            t.note,
            t.created_by.username if t.created_by else "",
        ])
    return response