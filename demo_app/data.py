"""Static demo data: users and products."""

from __future__ import annotations

from typing import Any

TAX_RATE = 0.08

USERS: dict[str, dict[str, Any]] = {
    "standard_user": {"password": "secret123", "name": "Standard User", "locked": False},
    "admin": {"password": "admin123", "name": "Admin User", "locked": False},
    "locked_user": {"password": "secret123", "name": "Locked User", "locked": True},
}

PRODUCTS: list[dict[str, Any]] = [
    {"id": 1, "name": "Laptop Pro 14", "category": "Electronics", "price": 1299.00, "stock": 8},
    {"id": 2, "name": "Wireless Mouse", "category": "Electronics", "price": 24.50, "stock": 120},
    {"id": 3, "name": "Mechanical Keyboard", "category": "Electronics", "price": 89.99, "stock": 45},
    {"id": 4, "name": "Python Testing Book", "category": "Books", "price": 39.00, "stock": 60},
    {"id": 5, "name": "Clean Code", "category": "Books", "price": 33.25, "stock": 25},
    {"id": 6, "name": "Selenium Cookbook", "category": "Books", "price": 45.00, "stock": 15},
    {"id": 7, "name": "Running Shoes", "category": "Clothing", "price": 79.90, "stock": 30},
    {"id": 8, "name": "Rain Jacket", "category": "Clothing", "price": 59.00, "stock": 18},
    {"id": 9, "name": "Coffee Mug", "category": "Home", "price": 9.99, "stock": 200},
    {"id": 10, "name": "Desk Lamp", "category": "Home", "price": 29.95, "stock": 40},
]

CATEGORIES: list[str] = sorted({str(p["category"]) for p in PRODUCTS})
SORT_FIELDS = ("name", "category", "price", "stock")
