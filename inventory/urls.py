from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("products/", views.product_list, name="product_list"),
    path("products/add/", views.product_create, name="product_create"),
    path("products/<int:pk>/edit/", views.product_update, name="product_update"),
    path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),
    path("stock/", views.stock_move, name="stock_move"),
    path("transactions/", views.transaction_list, name="transaction_list"),
    path("reports/", views.reports, name="reports"),
    path("reports/stock.xlsx", views.export_stock_excel, name="export_stock_excel"),
    path("reports/transactions.csv", views.export_transactions_csv, name="export_transactions_csv"),
]