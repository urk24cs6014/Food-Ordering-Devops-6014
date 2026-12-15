
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

SERVICES = {
    "users": "http://127.0.0.1:5001",
    "restaurants": "http://127.0.0.1:5002",
    "menu": "http://127.0.0.1:5003",
    "cart": "http://127.0.0.1:5004",
    "orders": "http://127.0.0.1:5005",
    "payments": "http://127.0.0.1:5006",
    "deliveries": "http://127.0.0.1:5007"
}

def forward(service, path, method="GET"):
    try:
        response = requests.request(
            method,
            SERVICES[service] + path,
            json=request.get_json(silent=True)
        )
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException:
        return jsonify({"error": "Service unavailable"}), 503

@app.route("/")
def home():
    return jsonify({"message": "Food Ordering API Gateway is running"})

@app.route("/users/register", methods=["POST"])
def register():
    return forward("users", "/register", "POST")

@app.route("/users/login", methods=["POST"])
def login():
    return forward("users", "/login", "POST")

@app.route("/restaurants")
def restaurants():
    return forward("restaurants", "/restaurants")

@app.route("/menu")
def menu():
    return forward("menu", "/menu")

@app.route("/menu/<int:restaurant_id>")
def restaurant_menu(restaurant_id):
    return forward("menu", f"/menu/{restaurant_id}")

@app.route("/cart/add", methods=["POST"])
def add_cart():
    return forward("cart", "/cart/add", "POST")

@app.route("/cart/<int:user_id>")
def get_cart(user_id):
    return forward("cart", f"/cart/{user_id}")

@app.route("/cart/update", methods=["PUT"])
def update_cart():
    return forward("cart", "/cart/update", "PUT")

@app.route("/cart/remove", methods=["DELETE"])
def remove_cart():
    return forward("cart", "/cart/remove", "DELETE")

@app.route("/cart/clear/<int:user_id>", methods=["DELETE"])
def clear_cart(user_id):
    return forward("cart", f"/cart/clear/{user_id}", "DELETE")

@app.route("/orders", methods=["POST"])
def create_order():
    return forward("orders", "/orders", "POST")

@app.route("/orders/<int:user_id>")
def get_orders(user_id):
    return forward("orders", f"/orders/{user_id}")

@app.route("/order/status/<int:order_id>", methods=["PUT"])
def update_order_status(order_id):
    return forward("orders", f"/order/status/{order_id}", "PUT")

@app.route("/payments", methods=["POST"])
def create_payment():
    return forward("payments", "/payments", "POST")

@app.route("/payments/<int:order_id>")
def get_payment(order_id):
    return forward("payments", f"/payments/{order_id}")

@app.route("/deliveries", methods=["POST"])
def create_delivery():
    return forward("deliveries", "/deliveries", "POST")

@app.route("/deliveries/<int:order_id>")
def get_delivery(order_id):
    return forward("deliveries", f"/deliveries/{order_id}")

@app.route("/deliveries/<int:order_id>/status", methods=["PUT"])
def update_delivery_status(order_id):
    return forward("deliveries", f"/deliveries/{order_id}/status", "PUT")

if __name__ == "__main__":
    app.run(port=5000, debug=True)
