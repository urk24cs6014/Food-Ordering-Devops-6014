
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "orders.db"


def get_db():
    return sqlite3.connect(DATABASE)


def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            items TEXT NOT NULL,
            total REAL NOT NULL,
            status TEXT DEFAULT 'Placed'
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return jsonify({"message": "Order Service is running"})


@app.route("/orders", methods=["POST"])
def place_order():
    data = request.get_json()

    user_id = data.get("user_id")
    items = data.get("items")
    total = data.get("total")

    if not user_id or not items or total is None:
        return jsonify({"error": "Order details are required"}), 400

    if not isinstance(total, (int, float)) or total <= 0:
        return jsonify({"error": "Invalid order total"}), 400

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO orders (user_id, items, total) VALUES (?, ?, ?)",
        (user_id, str(items), total)
    )
    order_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({
        "message": "Order placed successfully",
        "order_id": order_id,
        "status": "Placed"
    }), 201


@app.route("/orders/<int:user_id>")
def get_orders(user_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT id, items, total, status FROM orders WHERE user_id = ?",
        (user_id,)
    ).fetchall()
    conn.close()

    orders = [
        {
            "order_id": row[0],
            "items": row[1],
            "total": row[2],
            "status": row[3]
        }
        for row in rows
    ]

    return jsonify(orders)


@app.route("/order/status/<int:order_id>", methods=["PUT"])
def update_status(order_id):
    data = request.get_json()
    status = data.get("status")

    if status not in ["Placed", "Confirmed", "Preparing", "Out for Delivery", "Delivered", "Cancelled"]:
        return jsonify({"error": "Invalid order status"}), 400

    conn = get_db()
    cursor = conn.execute(
        "UPDATE orders SET status = ? WHERE id = ?",
        (status, order_id)
    )
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Order not found"}), 404

    return jsonify({"message": "Order status updated", "status": status})


if __name__ == "__main__":
    create_table()
    app.run(port=5005, debug=True)
