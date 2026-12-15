
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

def connect_db():
    return sqlite3.connect("deliveries.db")

def create_table():
    conn = connect_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS deliveries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            customer_name TEXT,
            address TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return jsonify({"message": "Delivery Service is running"})

@app.route("/deliveries", methods=["POST"])
def create_delivery():
    data = request.json

    conn = connect_db()
    conn.execute(
        "INSERT INTO deliveries (order_id, customer_name, address, status) VALUES (?, ?, ?, ?)",
        (data["order_id"], data["customer_name"], data["address"], "Preparing")
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Delivery created successfully"})

@app.route("/deliveries/<int:order_id>")
def get_delivery(order_id):
    conn = connect_db()
    conn.row_factory = sqlite3.Row
    delivery = conn.execute(
        "SELECT * FROM deliveries WHERE order_id = ?", (order_id,)
    ).fetchone()
    conn.close()

    if delivery:
        return jsonify(dict(delivery))
    return jsonify({"error": "Delivery not found"}), 404

@app.route("/deliveries/<int:order_id>/status", methods=["PUT"])
def update_status(order_id):
    data = request.json
    allowed = ["Preparing", "Picked Up", "Out for Delivery", "Delivered"]

    if data["status"] not in allowed:
        return jsonify({"error": "Invalid delivery status"}), 400

    conn = connect_db()
    cursor = conn.execute(
        "UPDATE deliveries SET status = ? WHERE order_id = ?",
        (data["status"], order_id)
    )
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Delivery not found"}), 404

    return jsonify({"message": "Delivery status updated successfully"})

if __name__ == "__main__":
    create_table()
    app.run(port=5007, debug=True)
