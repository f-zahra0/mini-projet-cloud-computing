
from flask import Flask, request, jsonify
import sqlite3
import os
import requests

app = Flask(__name__)

DATABASE = "/data/commandes.db"

CATALOGUE_URL = os.environ.get(
    "CATALOGUE_URL",
    "http://catalogue:5000"
)

NOTIFICATIONS_URL = os.environ.get(
    "NOTIFICATIONS_URL",
    "http://notifications:5000"
)


def init_db():
    os.makedirs("/data", exist_ok=True)

    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json()

    if not data or "product_id" not in data or "quantity" not in data:
        return jsonify({"error": "product_id and quantity are required"}), 400

    product_id = data["product_id"]
    quantity = data["quantity"]

    if not isinstance(product_id, int) or not isinstance(quantity, int) or quantity <= 0:
        return jsonify({"error": "Invalid product_id or quantity"}), 400

    try:
        response = requests.get(
            f"{CATALOGUE_URL}/products/{product_id}",
            timeout=5
        )

        if response.status_code == 404:
            return jsonify({"error": "Product not found"}), 404

        response.raise_for_status()
        product = response.json()

    except requests.RequestException:
        return jsonify({"error": "Catalogue service unavailable"}), 503

    total = product["price"] * quantity

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO orders (product_id, quantity, total) VALUES (?, ?, ?)",
        (product_id, quantity, total)
    )

    order_id = cursor.lastrowid

    conn.commit()
    conn.close()

    notification_data = {
        "message": f"Order {order_id} created successfully"
    }

    try:
        requests.post(
            f"{NOTIFICATIONS_URL}/notify",
            json=notification_data,
            timeout=5
        )
    except requests.RequestException:
        pass

    return jsonify({
        "message": "Order created successfully",
        "order_id": order_id,
        "product": product["name"],
        "quantity": quantity,
        "total": total
    }), 201


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
