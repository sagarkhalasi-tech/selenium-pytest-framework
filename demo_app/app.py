"""Flask demo shop: HTML pages for UI tests and a small JSON API."""

from __future__ import annotations

import itertools
import re
import secrets
from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.wrappers import Response

from demo_app.data import CATEGORIES, PRODUCTS, SORT_FIELDS, TAX_RATE, USERS

F = TypeVar("F", bound=Callable[..., Any])

ALLOWED_UPLOADS = (".txt", ".csv", ".json")
MAX_UPLOAD_BYTES = 1024 * 1024


def find_product(product_id: int) -> dict[str, Any] | None:
    return next((p for p in PRODUCTS if p["id"] == product_id), None)


def query_products(
    category: str = "", search: str = "", sort: str = "name", order: str = "asc"
) -> list[dict[str, Any]]:
    """Filter and sort products. Shared by the HTML page and the API."""
    items = list(PRODUCTS)
    if category:
        items = [p for p in items if p["category"] == category]
    if search:
        items = [p for p in items if search.lower() in str(p["name"]).lower()]
    if sort not in SORT_FIELDS:
        sort = "name"
    if sort in ("name", "category"):
        # sort by the chosen text column, then by name so the order is always the same
        return sorted(
            items,
            key=lambda p: (str(p[sort]).lower(), str(p["name"]).lower()),
            reverse=(order == "desc"),
        )
    return sorted(items, key=lambda p: p[sort], reverse=(order == "desc"))


def calc_totals(lines: list[tuple[dict[str, Any], int]]) -> dict[str, float]:
    subtotal = round(sum(float(p["price"]) * qty for p, qty in lines), 2)
    tax = round(subtotal * TAX_RATE, 2)
    return {"subtotal": subtotal, "tax": tax, "total": round(subtotal + tax, 2)}


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "demo-secret-key-not-for-production"
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES * 2
    orders: dict[int, dict[str, Any]] = {}
    tokens: dict[str, str] = {}
    order_ids = itertools.count(1001)

    def login_required(view: F) -> F:
        @wraps(view)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if "user" not in session:
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    def cart_lines() -> list[tuple[dict[str, Any], int]]:
        lines = []
        for pid, qty in session.get("cart", {}).items():
            product = find_product(int(pid))
            if product:
                lines.append((product, int(qty)))
        return lines

    @app.context_processor
    def inject_globals() -> dict[str, Any]:
        cart = session.get("cart", {})
        return {
            "current_user": session.get("user"),
            "cart_count": sum(int(q) for q in cart.values()),
        }

    # ------------------------------------------------------------------ pages
    @app.get("/")
    def index() -> Response:
        return redirect(url_for("dashboard" if "user" in session else "login"))

    @app.route("/login", methods=["GET", "POST"])
    def login() -> Any:
        error = ""
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            user = USERS.get(username)
            if not username:
                error = "Username is required"
            elif not password:
                error = "Password is required"
            elif user and user["locked"] and user["password"] == password:
                error = "Sorry, this user has been locked out"
            elif not user or user["password"] != password:
                error = "Invalid username or password"
            else:
                session["user"] = username
                session["cart"] = {}
                return redirect(url_for("dashboard"))
        return render_template("login.html", error=error)

    @app.get("/logout")
    def logout() -> Response:
        session.clear()
        return redirect(url_for("login"))

    @app.get("/dashboard")
    @login_required
    def dashboard() -> str:
        user = USERS[session["user"]]
        stats = {
            "products": len(PRODUCTS),
            "categories": len(CATEGORIES),
            "orders": len([o for o in orders.values() if o["user"] == session["user"]]),
        }
        return render_template("dashboard.html", display_name=user["name"], stats=stats)

    @app.get("/products")
    @login_required
    def products() -> str:
        category = request.args.get("category", "")
        search = request.args.get("q", "").strip()
        sort = request.args.get("sort", "name")
        order = request.args.get("order", "asc")
        items = query_products(category, search, sort, order)
        return render_template(
            "products.html",
            items=items,
            categories=CATEGORIES,
            category=category,
            search=search,
            sort=sort,
            order=order,
        )

    @app.post("/cart/add/<int:product_id>")
    @login_required
    def cart_add(product_id: int) -> Response:
        product = find_product(product_id)
        if product:
            cart = dict(session.get("cart", {}))
            cart[str(product_id)] = min(int(cart.get(str(product_id), 0)) + 1, int(product["stock"]))
            session["cart"] = cart
            flash(f"{product['name']} added to cart", "success")
        return redirect(request.referrer or url_for("products"))

    @app.get("/cart")
    @login_required
    def cart() -> str:
        lines = cart_lines()
        return render_template("cart.html", lines=lines, totals=calc_totals(lines))

    @app.post("/cart/update/<int:product_id>")
    @login_required
    def cart_update(product_id: int) -> Response:
        cart = dict(session.get("cart", {}))
        try:
            qty = int(request.form.get("quantity", "1"))
        except ValueError:
            qty = 1
        if qty <= 0:
            cart.pop(str(product_id), None)
        elif str(product_id) in cart:
            product = find_product(product_id)
            cart[str(product_id)] = min(qty, int(product["stock"])) if product else qty
        session["cart"] = cart
        return redirect(url_for("cart"))

    @app.post("/cart/remove/<int:product_id>")
    @login_required
    def cart_remove(product_id: int) -> Response:
        cart = dict(session.get("cart", {}))
        cart.pop(str(product_id), None)
        session["cart"] = cart
        flash("Item removed from cart", "info")
        return redirect(url_for("cart"))

    @app.route("/checkout", methods=["GET", "POST"])
    @login_required
    def checkout() -> Any:
        lines = cart_lines()
        if not lines:
            flash("Your cart is empty", "info")
            return redirect(url_for("cart"))
        totals = calc_totals(lines)
        errors: dict[str, str] = {}
        form = {k: request.form.get(k, "").strip() for k in ("full_name", "address", "country", "card_number")}
        if request.method == "POST":
            if not form["full_name"]:
                errors["full_name"] = "Full name is required"
            if not form["address"]:
                errors["address"] = "Address is required"
            if not re.fullmatch(r"\d{16}", form["card_number"].replace(" ", "")):
                errors["card_number"] = "Card number must have 16 digits"
            if not errors:
                order_id = next(order_ids)
                orders[order_id] = {
                    "id": order_id,
                    "user": session["user"],
                    "items": [{"product_id": p["id"], "quantity": q} for p, q in lines],
                    **totals,
                }
                session["cart"] = {}
                return redirect(url_for("order_confirmation", order_id=order_id))
        return render_template(
            "checkout.html",
            lines=lines,
            totals=totals,
            errors=errors,
            form=form,
            countries=["India", "United States", "Germany", "Japan"],
        )

    @app.get("/order/<int:order_id>")
    @login_required
    def order_confirmation(order_id: int) -> Any:
        order = orders.get(order_id)
        if not order or order["user"] != session["user"]:
            return render_template("order.html", order=None), 404
        return render_template("order.html", order=order)

    @app.route("/upload", methods=["GET", "POST"])
    @login_required
    def upload() -> str:
        result, error = None, ""
        if request.method == "POST":
            file = request.files.get("file")
            if file is None or not file.filename:
                error = "Please choose a file"
            elif not file.filename.lower().endswith(ALLOWED_UPLOADS):
                error = "File type not allowed. Use .txt, .csv or .json"
            else:
                content = file.read()
                result = {
                    "name": file.filename,
                    "size": len(content),
                    "lines": len(content.decode("utf-8", "replace").splitlines()),
                }
        return render_template("upload.html", result=result, error=error)

    @app.get("/alerts")
    @login_required
    def alerts() -> str:
        return render_template("alerts.html")

    @app.get("/frames")
    @login_required
    def frames() -> str:
        return render_template("frames.html")

    @app.get("/frames/inner")
    def frames_inner() -> str:
        return render_template("frame_inner.html")

    @app.get("/dynamic")
    @login_required
    def dynamic() -> str:
        return render_template("dynamic.html")

    @app.get("/windows")
    @login_required
    def windows() -> str:
        return render_template("windows.html")

    @app.get("/about")
    def about() -> str:
        return render_template("about.html")

    # -------------------------------------------------------------------- API
    def api_user() -> str | None:
        header = request.headers.get("Authorization", "")
        if header.startswith("Bearer "):
            return tokens.get(header.removeprefix("Bearer ").strip())
        return None

    def unauthorized() -> tuple[Response, int]:
        return jsonify({"error": "Missing or invalid token"}), 401

    @app.post("/api/test/reset")
    def api_test_reset() -> Response:
        """Test helper: forget all orders and tokens so every test starts clean."""
        orders.clear()
        tokens.clear()
        return jsonify({"status": "reset"})

    @app.get("/api/health")
    def api_health() -> Response:
        return jsonify({"status": "ok", "version": "1.0.0"})

    @app.get("/api/products")
    def api_products() -> Response:
        items = query_products(
            request.args.get("category", ""),
            request.args.get("q", ""),
            request.args.get("sort", "name"),
            request.args.get("order", "asc"),
        )
        return jsonify({"count": len(items), "items": items})

    @app.get("/api/products/<int:product_id>")
    def api_product(product_id: int) -> Any:
        product = find_product(product_id)
        if not product:
            return jsonify({"error": "Product not found"}), 404
        return jsonify(product)

    @app.post("/api/login")
    def api_login() -> Any:
        body = request.get_json(silent=True) or {}
        username, password = body.get("username"), body.get("password")
        if not username or not password:
            return jsonify({"error": "username and password are required"}), 400
        user = USERS.get(username)
        if not user or user["password"] != password:
            return jsonify({"error": "Invalid username or password"}), 401
        if user["locked"]:
            return jsonify({"error": "User is locked out"}), 423
        token = secrets.token_hex(16)
        tokens[token] = username
        return jsonify({"token": token, "name": user["name"]})

    @app.get("/api/me")
    def api_me() -> Any:
        username = api_user()
        if not username:
            return unauthorized()
        return jsonify({"username": username, "name": USERS[username]["name"]})

    @app.post("/api/orders")
    def api_create_order() -> Any:
        username = api_user()
        if not username:
            return unauthorized()
        body = request.get_json(silent=True) or {}
        raw_items = body.get("items")
        if not isinstance(raw_items, list) or not raw_items:
            return jsonify({"error": "items must be a non-empty list"}), 400
        lines: list[tuple[dict[str, Any], int]] = []
        for raw in raw_items:
            qty = raw.get("quantity") if isinstance(raw, dict) else None
            if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
                return jsonify({"error": "quantity must be a positive integer"}), 400
            product = find_product(raw.get("product_id", -1))
            if not product:
                return jsonify({"error": f"Product {raw.get('product_id')} not found"}), 404
            lines.append((product, qty))
        order_id = next(order_ids)
        order = {
            "id": order_id,
            "user": username,
            "items": [{"product_id": p["id"], "quantity": q} for p, q in lines],
            **calc_totals(lines),
        }
        orders[order_id] = order
        return jsonify(order), 201

    @app.get("/api/orders/<int:order_id>")
    def api_get_order(order_id: int) -> Any:
        username = api_user()
        if not username:
            return unauthorized()
        order = orders.get(order_id)
        if not order or order["user"] != username:
            return jsonify({"error": "Order not found"}), 404
        return jsonify(order)

    return app
