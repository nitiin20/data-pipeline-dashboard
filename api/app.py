from flask import Flask, jsonify
from sqlalchemy import text

from etl.db import get_engine


def create_app():
    app = Flask(__name__, static_folder="../frontend", static_url_path="")
    engine = get_engine()

    def run_query(sql):
        """Run a SQL query and return the rows as a list of dictionaries."""
        with engine.connect() as conn:
            rows = conn.execute(text(sql)).mappings().all()
        return [dict(row) for row in rows]

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/api/health")
    def health():
        run_query("SELECT 1")
        return jsonify(status="ok")

    @app.get("/api/sales")
    def sales():
        return jsonify(run_query("""
            SELECT order_id, order_date::text AS order_date,
                   product, category, region, quantity,
                   unit_price::float AS unit_price,
                   total_amount::float AS total_amount
            FROM sales ORDER BY order_date
        """))

    @app.get("/api/summary")
    def summary():
        """Headline numbers (KPIs) for the top of the dashboard."""
        return jsonify(run_query("""
            SELECT COUNT(*) AS total_orders,
                   SUM(quantity) AS total_units,
                   SUM(total_amount)::float AS total_revenue,
                   ROUND(AVG(total_amount), 2)::float AS avg_order_value
            FROM sales
        """)[0])

    @app.get("/api/revenue/by-region")
    def revenue_by_region():
        return jsonify(run_query("""
            SELECT region, SUM(total_amount)::float AS revenue
            FROM sales GROUP BY region ORDER BY revenue DESC
        """))

    @app.get("/api/revenue/by-category")
    def revenue_by_category():
        return jsonify(run_query("""
            SELECT category, SUM(total_amount)::float AS revenue
            FROM sales GROUP BY category ORDER BY revenue DESC
        """))

    @app.get("/api/revenue/monthly")
    def revenue_monthly():
        return jsonify(run_query("""
            SELECT TO_CHAR(order_date, 'YYYY-MM') AS month,
                   SUM(total_amount)::float AS revenue
            FROM sales GROUP BY month ORDER BY month
        """))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)