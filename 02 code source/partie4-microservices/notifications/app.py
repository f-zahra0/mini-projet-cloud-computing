
from flask import Flask, request, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

DATABASE = "/data/notifications.db"


def init_db():
    os.makedirs("/data", exist_ok=True)

    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


@app.route("/notify", methods=["POST"])
def create_notification():
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "Message is required"}), 400

    message = data["message"]

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notifications (message, created_at) VALUES (?, ?)",
        (message, datetime.now().isoformat())
    )

    notification_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Notification saved successfully",
        "notification_id": notification_id,
        "content": message
    }), 201


@app.route("/notifications", methods=["GET"])
def get_notifications():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    notifications = conn.execute(
        "SELECT * FROM notifications ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return jsonify([dict(item) for item in notifications])


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

