
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "payments.db"


def get_db():
    return sqlite3.connect(DATABASE)


def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return jsonify({"message": "Payment Service is running"})


@app.route("/payments", methods=["POST"])
def make_payment():
    data = request.get_json()

    order_id = data.get("order_id")
    amount = data.get("amount")
    method = data.get("payment_method")

    if not order_id or amount is None or not method:
        return jsonify({"error": "All payment details are required"}), 400

    if not isinstance(amount, (int, float)) or amount <= 0:
        return jsonify({"error": "Invalid payment amount"}), 400

    if method not in ["Demo UPI", "Cash on Delivery"]:
        return jsonify({"error": "Invalid payment method"}), 400

    status = "Success" if method == "Demo UPI" else "Pending"

    conn = get_db()
    cursor = conn.execute("""
        INSERT INTO payments (order_id, amount, payment_method, status)
        VALUES (?, ?, ?, ?)
    """, (order_id, amount, method, status))

    payment_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({
        "message": "Payment recorded successfully",
        "payment_id": payment_id,
        "order_id": order_id,
        "status": status
    }), 201


@app.route("/payments/<int:order_id>")
def get_payment(order_id):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM payments WHERE order_id = ?",
        (order_id,)
    ).fetchone()
    conn.close()

    if not row:
        return jsonify({"error": "Payment not found"}), 404

    return jsonify({
        "payment_id": row[0],
        "order_id": row[1],
        "amount": row[2],
        "payment_method": row[3],
        "status": row[4]
    })


if __name__ == "__main__":
    create_table()
    app.run(port=5006, debug=True)
