from io import StringIO
from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Category, Product, StockTransaction
from .services import (
    InsufficientStockError,
    InvalidQuantityError,
    record_stock_transaction,
)


class BaseTestCase(TestCase):
    def setUp(self):
        call_command("setup_roles", stdout=StringIO())
        self.category = Category.objects.create(name="Electronics")
        self.product = Product.objects.create(
            name="Mouse",
            sku="T-001",
            category=self.category,
            price=Decimal("499.00"),
            quantity=10,
            reorder_level=5,
        )
        self.admin = User.objects.create_user("admin1", password="pass12345")
        self.admin.groups.add(Group.objects.get(name="Admin"))
        self.staff = User.objects.create_user("staff1", password="pass12345")
        self.staff.groups.add(Group.objects.get(name="Staff"))


class StockServiceTests(BaseTestCase):
    def test_stock_in_increases_quantity(self):
        record_stock_transaction(self.product.id, "IN", 5)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 15)

    def test_stock_out_decreases_quantity(self):
        record_stock_transaction(self.product.id, "OUT", 4)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 6)

    def test_stock_out_more_than_available_is_blocked(self):
        with self.assertRaises(InsufficientStockError):
            record_stock_transaction(self.product.id, "OUT", 1000)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)
        self.assertEqual(StockTransaction.objects.count(), 0)

    def test_zero_quantity_is_rejected(self):
        with self.assertRaises(InvalidQuantityError):
            record_stock_transaction(self.product.id, "IN", 0)

    def test_low_stock_flag(self):
        self.assertFalse(self.product.is_low_stock)
        record_stock_transaction(self.product.id, "OUT", 6)
        self.product.refresh_from_db()
        self.assertTrue(self.product.is_low_stock)


class WebPermissionTests(BaseTestCase):
    def test_login_required(self):
        response = self.client.get(reverse("product_list"))
        self.assertEqual(response.status_code, 302)

    def test_staff_cannot_delete_product(self):
        self.client.login(username="staff1", password="pass12345")
        response = self.client.post(reverse("product_delete", args=[self.product.id]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Product.objects.filter(id=self.product.id).exists())

    def test_admin_can_delete_product(self):
        self.client.login(username="admin1", password="pass12345")
        response = self.client.post(reverse("product_delete", args=[self.product.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Product.objects.filter(id=self.product.id).exists())


class ApiTests(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.api = APIClient()

    def test_api_requires_authentication(self):
        response = self.api.get("/api/products/")
        self.assertEqual(response.status_code, 401)

    def test_api_blocks_oversized_stock_out(self):
        self.api.force_authenticate(user=self.staff)
        response = self.api.post(
            "/api/transactions/",
            {"product": self.product.id, "transaction_type": "OUT", "quantity": 1000},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    def test_api_staff_cannot_delete_product(self):
        self.api.force_authenticate(user=self.staff)
        response = self.api.delete(f"/api/products/{self.product.id}/")
        self.assertEqual(response.status_code, 403)

    def test_api_cannot_set_quantity_directly(self):
        self.api.force_authenticate(user=self.admin)
        self.api.patch(
            f"/api/products/{self.product.id}/", {"quantity": 999}, format="json"
        )
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)