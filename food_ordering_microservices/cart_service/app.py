
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "cart.db"


def get_db():
    return sqlite3.connect(DATABASE)


def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            UNIQUE(user_id, item_id)
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return jsonify({"message": "Cart Service is running"})


@app.route("/cart/add", methods=["POST"])
def add_to_cart():
    data = request.get_json()

    user_id = data.get("user_id")
    item_id = data.get("item_id")
    item_name = data.get("item_name")
    price = data.get("price")
    quantity = data.get("quantity", 1)

    if not all([user_id, item_id, item_name]) or price is None:
        return jsonify({"error": "All item details are required"}), 400

    if price < 0 or not isinstance(quantity, int) or quantity < 1:
        return jsonify({"error": "Invalid price or quantity"}), 400

    conn = get_db()
    conn.execute("""
        INSERT INTO cart (user_id, item_id, item_name, price, quantity)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(user_id, item_id)
        DO UPDATE SET quantity = quantity + excluded.quantity
    """, (user_id, item_id, item_name, price, quantity))
    conn.commit()
    conn.close()

    return jsonify({"message": "Item added to cart"}), 201


@app.route("/cart/<int:user_id>")
def view_cart(user_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT item_id, item_name, price, quantity FROM cart WHERE user_id = ?",
        (user_id,)
    ).fetchall()
    conn.close()

    items = [
        {
            "item_id": row[0],
            "item_name": row[1],
            "price": row[2],
            "quantity": row[3],
            "subtotal": row[2] * row[3]
        }
        for row in rows
    ]

    total = sum(item["subtotal"] for item in items)

    return jsonify({"items": items, "total": total})


@app.route("/cart/update", methods=["PUT"])
def update_cart():
    data = request.get_json()

    conn = get_db()
    cursor = conn.execute("""
        UPDATE cart SET quantity = ?
        WHERE user_id = ? AND item_id = ?
    """, (data["quantity"], data["user_id"], data["item_id"]))
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Cart item not found"}), 404

    return jsonify({"message": "Quantity updated"})


@app.route("/cart/remove", methods=["DELETE"])
def remove_item():
    data = request.get_json()

    conn = get_db()
    cursor = conn.execute(
        "DELETE FROM cart WHERE user_id = ? AND item_id = ?",
        (data["user_id"], data["item_id"])
    )
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Cart item not found"}), 404

    return jsonify({"message": "Item removed"})


@app.route("/cart/clear/<int:user_id>", methods=["DELETE"])
def clear_cart(user_id):
    conn = get_db()
    conn.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Cart cleared"})


if __name__ == "__main__":
    create_table()
    app.run(port=5004, debug=True)
