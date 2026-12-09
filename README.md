# Inventory & Stock Management System

**Live demo:** https://inventory-management-system-1-du5g.onrender.com (free hosting, so the first load may take about a minute)

A Django web application for managing products, suppliers, and stock movements, with role-based access, Excel/CSV reports, and a token-authenticated REST API.

## Features

- Product, category, and supplier management (add, edit, delete, search, filter)
- Stock In / Stock Out with validation: stock can never go negative
- Every stock change is recorded as a transaction, giving a full audit history
- Atomic database transactions so quantity and history always stay consistent
- Dashboard with total products, stock value, low-stock alerts, and recent activity
- Role-based access: **Admin** (full access) and **Staff** (can add/edit products and record stock, cannot delete)
- Excel (.xlsx) stock reports and CSV transaction export with date filters
- REST API with token authentication, search, and a low-stock endpoint
- Automated tests for stock logic, permissions, and the API

## Tech Stack

Python, Django, Django REST Framework, SQLite, Bootstrap 5, openpyxl

## Setup

```bash
git clone https://github.com/Mohanty-Ansuman-01/inventory-management-system.git
cd inventory-management-system
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_roles
python manage.py createsuperuser
python manage.py runserver
```

On Mac/Linux, activate the environment with `source venv/bin/activate`.

Open http://127.0.0.1:8000/ and log in. To create Staff users, add them in the admin panel (`/admin/`) and assign the **Staff** group.

## API

Get a token:

```bash
curl -X POST http://127.0.0.1:8000/api/token/ -H "Content-Type: application/json" -d "{\"username\":\"YOUR_USER\",\"password\":\"YOUR_PASSWORD\"}"
```

Use it:

```bash
curl http://127.0.0.1:8000/api/products/ -H "Authorization: Token YOUR_TOKEN"
```

| Endpoint | Methods | Description |
|---|---|---|
| `/api/products/` | GET, POST, PUT, PATCH, DELETE | Manage products (`?search=` supported) |
| `/api/products/low_stock/` | GET | Products at or below reorder level |
| `/api/transactions/` | GET, POST | Stock history and new stock movements |
| `/api/categories/` | GET | List categories |
| `/api/suppliers/` | GET | List suppliers |

Product quantity is read-only in the API. Stock changes only through transactions, which enforce the same validation as the web app.

## Tests

```bash
python manage.py test
```

## Author

Ansuman Mohanty: [GitHub](https://github.com/Mohanty-Ansuman-01)
