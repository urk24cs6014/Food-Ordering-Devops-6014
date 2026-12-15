
from flask import Flask, jsonify

app = Flask(__name__)

menu = [
    {"id": 1, "restaurant_id": 1, "name": "Chicken Biryani", "price": 180},
    {"id": 2, "restaurant_id": 1, "name": "Paneer Biryani", "price": 150},
    {"id": 3, "restaurant_id": 2, "name": "Veg Burger", "price": 100},
    {"id": 4, "restaurant_id": 2, "name": "Cheese Pizza", "price": 220},
    {"id": 5, "restaurant_id": 3, "name": "Green Salad", "price": 120}
]


@app.route("/")
def home():
    return jsonify({"message": "Menu Service is running"})


@app.route("/menu")
def get_menu():
    return jsonify(menu)


@app.route("/menu/<int:restaurant_id>")
def get_restaurant_menu(restaurant_id):
    items = [
        item for item in menu
        if item["restaurant_id"] == restaurant_id
    ]
    return jsonify(items)


if __name__ == "__main__":
    app.run(port=5003, debug=True)
