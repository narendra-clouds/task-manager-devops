import os

import psycopg
from flask import Flask, jsonify, render_template, request
from psycopg.rows import dict_row

app = Flask(__name__)
table_ready = False


def query(sql, params=()):
    """Connect to PostgreSQL, run one SQL command, return the rows."""
    global table_ready
    with psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "tasks"),
        user=os.getenv("DB_USER", "tasks"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
        row_factory=dict_row,
    ) as conn:
        if not table_ready:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS tasks ("
                "id SERIAL PRIMARY KEY, title TEXT NOT NULL, "
                "done BOOLEAN NOT NULL DEFAULT FALSE)"
            )
        cur = conn.execute(sql, params)
        rows = cur.fetchall() if cur.description else []
    table_ready = True
    return rows


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/ready")
def ready():
    try:
        query("SELECT 1")
    except psycopg.Error:
        return jsonify(status="database not reachable"), 503
    return jsonify(status="ready")


@app.get("/api/tasks")
def list_tasks():
    return jsonify(query("SELECT * FROM tasks ORDER BY id DESC"))


@app.post("/api/tasks")
def add_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify(error="title is required"), 400
    rows = query("INSERT INTO tasks (title) VALUES (%s) RETURNING *", (title[:200],))
    return jsonify(rows[0]), 201


@app.patch("/api/tasks/<int:task_id>")
def toggle_task(task_id):
    rows = query("UPDATE tasks SET done = NOT done WHERE id = %s RETURNING *", (task_id,))
    return (jsonify(rows[0]), 200) if rows else (jsonify(error="not found"), 404)


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    rows = query("DELETE FROM tasks WHERE id = %s RETURNING id", (task_id,))
    return ("", 204) if rows else (jsonify(error="not found"), 404)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
