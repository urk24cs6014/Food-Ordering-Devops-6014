from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from pathlib import Path
from datetime import datetime

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("food_ordering.db")

RESTAURANTS = [
    {"id": 1, "name": "Spice Garden", "cuisine": "South Indian"},
    {"id": 2, "name": "Urban Bites", "cuisine": "Fast Food"},
    {"id": 3, "name": "Green Bowl", "cuisine": "Healthy Food"},
]

MENU = [
    {"id": 1, "restaurant_id": 1, "name": "Masala Dosa", "price": 80},
    {"id": 2, "restaurant_id": 1, "name": "Idli (2 pcs)", "price": 45},
    {"id": 3, "restaurant_id": 1, "name": "Veg Meals", "price": 120},
    {"id": 4, "restaurant_id": 2, "name": "Veg Burger", "price": 110},
    {"id": 5, "restaurant_id": 2, "name": "French Fries", "price": 70},
    {"id": 6, "restaurant_id": 2, "name": "Margherita Pizza", "price": 180},
    {"id": 7, "restaurant_id": 3, "name": "Paneer Salad Bowl", "price": 150},
    {"id": 8, "restaurant_id": 3, "name": "Fruit Smoothie", "price": 90},
]

def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                address TEXT NOT NULL,
                items TEXT NOT NULL,
                total REAL NOT NULL,
                payment_method TEXT NOT NULL,
                payment_status TEXT NOT NULL,
                order_status TEXT NOT NULL,
                delivery_status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def cart_items():
    cart = session.get("cart", {})
    result = []
    for item_id, quantity in cart.items():
        item = next((x for x in MENU if x["id"] == int(item_id)), None)
        if item and quantity > 0:
            result.append({**item, "quantity": quantity, "subtotal": item["price"] * quantity})
    return result

def cart_total():
    return sum(item["subtotal"] for item in cart_items())

@app.route("/")
def home():
    return render_template("index.html", restaurants=RESTAURANTS)

@app.route("/restaurant/<int:restaurant_id>")
def restaurant_menu(restaurant_id):
    restaurant = next((r for r in RESTAURANTS if r["id"] == restaurant_id), None)
    if not restaurant:
        flash("Restaurant not found.")
        return redirect(url_for("home"))
    items = [m for m in MENU if m["restaurant_id"] == restaurant_id]
    return render_template("menu.html", restaurant=restaurant, items=items)

@app.route("/add-to-cart/<int:item_id>", methods=["POST"])
def add_to_cart(item_id):
    if not any(m["id"] == item_id for m in MENU):
        flash("Food item not found.")
        return redirect(url_for("home"))
    cart = session.get("cart", {})
    key = str(item_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    flash("Item added to your cart.")
    return redirect(request.referrer or url_for("home"))

@app.route("/cart")
def view_cart():
    return render_template("cart.html", items=cart_items(), total=cart_total())

@app.route("/update-cart/<int:item_id>", methods=["POST"])
def update_cart(item_id):
    quantity = request.form.get("quantity", type=int, default=1)
    cart = session.get("cart", {})
    key = str(item_id)
    if quantity <= 0:
        cart.pop(key, None)
    elif key in cart:
        cart[key] = min(quantity, 20)
    session["cart"] = cart
    return redirect(url_for("view_cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items = cart_items()
    if not items:
        flash("Your cart is empty.")
        return redirect(url_for("home"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        address = request.form.get("address", "").strip()
        payment_method = request.form.get("payment_method", "Cash on Delivery")
        if not name or not address:
            flash("Please enter your name and delivery address.")
            return render_template("checkout.html", items=items, total=cart_total())
        if payment_method not in ("Demo UPI", "Cash on Delivery"):
            payment_method = "Cash on Delivery"
        payment_status = "Demo payment successful" if payment_method == "Demo UPI" else "Pay on delivery"
        summary = "; ".join(f'{x["name"]} x{x["quantity"]}' for x in items)
        with get_db() as db:
            cursor = db.execute("""
                INSERT INTO orders
                (customer_name, address, items, total, payment_method, payment_status,
                 order_status, delivery_status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (name, address, summary, cart_total(), payment_method, payment_status,
                  "Order placed", "Preparing", datetime.now().strftime("%d-%m-%Y %I:%M %p")))
            order_id = cursor.lastrowid
        session["cart"] = {}
        return redirect(url_for("order_confirmation", order_id=order_id))
    return render_template("checkout.html", items=items, total=cart_total())

@app.route("/order/<int:order_id>")
def order_confirmation(order_id):
    with get_db() as db:
        order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if not order:
        flash("Order not found.")
        return redirect(url_for("home"))
    return render_template("order.html", order=order)

@app.route("/orders")
def orders():
    with get_db() as db:
        all_orders = db.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    return render_template("orders.html", orders=all_orders)

@app.route("/demo-update-order/<int:order_id>", methods=["POST"])
def demo_update_order(order_id):
    # Demonstration-only control for showing order and delivery progress.
    with get_db() as db:
        order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        if order:
            steps = [
                ("Order placed", "Preparing"),
                ("Preparing", "Picked up"),
                ("Out for delivery", "Out for delivery"),
                ("Delivered", "Delivered"),
            ]
            current = order["delivery_status"]
            next_step = next((s for s in steps if s[0] == current), None)
            if current == "Preparing":
                db.execute("UPDATE orders SET order_status=?, delivery_status=? WHERE id=?",
                           ("Preparing", "Picked up", order_id))
            elif current == "Picked up":
                db.execute("UPDATE orders SET order_status=?, delivery_status=? WHERE id=?",
                           ("Out for delivery", "Out for delivery", order_id))
            elif current == "Out for delivery":
                db.execute("UPDATE orders SET order_status=?, delivery_status=? WHERE id=?",
                           ("Delivered", "Delivered", order_id))
    return redirect(url_for("order_confirmation", order_id=order_id))

@app.route("/clear-cart", methods=["POST"])
def clear_cart():
    session["cart"] = {}
    return redirect(url_for("view_cart"))

@app.context_processor
def inject_cart_count():
    return {"cart_count": sum(session.get("cart", {}).values())}

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
