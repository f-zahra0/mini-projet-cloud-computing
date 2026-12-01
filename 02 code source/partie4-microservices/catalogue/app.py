
from flask import Flask, jsonify
import sqlite3
import os

app = Flask(__name__)

DATABASE = "/data/catalogue.db"


def init_db():
    os.makedirs("/data", exist_ok=True)

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)

    products = [
        (1, "Savon naturel", 15),
        (2, "Huile essentielle", 25),
        (3, "Crème cosmétique naturelle", 35)
    ]

    for product_id, name, price in products:
        cursor.execute("""
            INSERT INTO products (id, name, price)
            VALUES (?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                price = excluded.price
        """, (product_id, name, price))

    conn.commit()
    conn.close()


@app.route("/products", methods=["GET"])
def get_products():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    products = conn.execute(
        "SELECT * FROM products"
    ).fetchall()

    conn.close()

    return jsonify([dict(product) for product in products])


@app.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    product = conn.execute(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    conn.close()

    if product is None:
        return jsonify({"error": "Product not found"}), 404

    return jsonify(dict(product))


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
