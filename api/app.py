from flask import Flask, jsonify
import psycopg2
import os
import time

app = Flask(__name__)

DB_HOST = os.environ.get("DB_HOST", "db")
DB_USER = os.environ.get("DB_USER", "demo_user")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "demo_pass")
DB_NAME = os.environ.get("DB_NAME", "demo_db")


def get_connection():
    return psycopg2.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASSWORD, dbname=DB_NAME
    )


def init_db():
    # Reintenta varias veces porque el contenedor "db" puede tardar
    # unos segundos en estar listo para aceptar conexiones.
    for _ in range(10):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS visits (
                    id SERIAL PRIMARY KEY,
                    visited_at TIMESTAMP DEFAULT NOW()
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
            return
        except psycopg2.OperationalError:
            time.sleep(2)


init_db()


@app.route("/api/visit")
def visit():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO visits DEFAULT VALUES;")
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM visits;")
    total = cur.fetchone()[0]
    cur.close()
    conn.close()
    return jsonify({
        "mensaje": "Conexion exitosa entre web -> api -> db",
        "total_visitas": total,
        "contenedor_api": "demo_api",
        "contenedor_db": "demo_db"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
