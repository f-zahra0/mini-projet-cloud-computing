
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

    cursor.execute("SELECT COUNT(*) FROM products")

    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO products (name, price) VALUES (?, ?)",
            [
                ("Laptop", 1800),
                ("Smartphone", 900),
                ("Headphones", 150)
            ]
        )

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

