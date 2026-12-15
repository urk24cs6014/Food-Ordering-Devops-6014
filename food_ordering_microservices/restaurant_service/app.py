
from flask import Flask, jsonify

app = Flask(__name__)

restaurants = [
    {"id": 1, "name": "Spice Garden", "location": "Coimbatore"},
    {"id": 2, "name": "Urban Bites", "location": "Chennai"},
    {"id": 3, "name": "Green Bowl", "location": "Bangalore"}
]


@app.route("/")
def home():
    return jsonify({"message": "Restaurant Service is running"})


@app.route("/restaurants")
def get_restaurants():
    return jsonify(restaurants)


@app.route("/restaurants/<int:restaurant_id>")
def get_restaurant(restaurant_id):
    for restaurant in restaurants:
        if restaurant["id"] == restaurant_id:
            return jsonify(restaurant)

    return jsonify({"error": "Restaurant not found"}), 404


if __name__ == "__main__":
    app.run(port=5002, debug=True)
