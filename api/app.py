from flask import Flask, jsonify
from sqlalchemy import text

from etl.db import get_engine


def create_app():
    app = Flask(__name__)
    engine = get_engine()  # reuse the same connection code as the ETL

    @app.get("/api/health")
    def health():
        """Simple check: is the API up and can it reach the database?"""
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return jsonify(status="ok")

    @app.get("/api/sales")
    def sales():
        """Return every sales row as a JSON list."""
        query = text("""
            SELECT order_id,
                   order_date::text   AS order_date,
                   product, category, region, quantity,
                   unit_price::float  AS unit_price,
                   total_amount::float AS total_amount
            FROM sales
            ORDER BY order_date
        """)
        with engine.connect() as conn:
            rows = conn.execute(query).mappings().all()
        return jsonify([dict(row) for row in rows])

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


