"""
GuardSight AI — Web Dashboard v2.0
====================================
A polished, real-time dashboard with:
  - Live alert feed with snapshot thumbnails
  - Analytics charts (alert type breakdown, hourly trends)
  - Risk level badge colouring
  - Search / filter by alert type
  - Paginated alert table
  - REST API endpoint for JSON data
  - Auto-refresh every 10 seconds
"""

from flask import Flask, render_template, jsonify, request, send_from_directory
import sqlite3
import os
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter

app = Flask(__name__)

DB_PATH = os.environ.get("GUARDSIGHT_DB", "guardsight.db")
SNAPSHOT_DIR = "static/snapshots"

# ──────────────────────────────────────────────────────────────────────────────
# DB HELPERS
# ──────────────────────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def fetch_alerts(limit=200, alert_type=None, risk=None):
    conn = get_db()
    query = "SELECT * FROM alerts"
    params = []
    clauses = []

    if alert_type and alert_type != "all":
        clauses.append("alert_type = ?")
        params.append(alert_type)
    if risk and risk != "all":
        clauses.append("risk_level = ?")
        params.append(risk)

    if clauses:
        query += " WHERE " + " AND ".join(clauses)

    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def fetch_stats():
    conn = get_db()

    total = conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]

    by_type = conn.execute(
        "SELECT alert_type, COUNT(*) as cnt FROM alerts GROUP BY alert_type"
    ).fetchall()

    by_risk = conn.execute(
        "SELECT risk_level, COUNT(*) as cnt FROM alerts GROUP BY risk_level"
    ).fetchall()

    # Last 24 h hourly counts
    since = (datetime.now() - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
    hourly_raw = conn.execute(
        "SELECT strftime('%H', timestamp) as hr, COUNT(*) as cnt "
        "FROM alerts WHERE timestamp >= ? GROUP BY hr ORDER BY hr",
        (since,),
    ).fetchall()

    # Recent
    recent = conn.execute(
        "SELECT * FROM alerts ORDER BY id DESC LIMIT 5"
    ).fetchall()

    conn.close()

    return {
        "total": total,
        "by_type": {r["alert_type"]: r["cnt"] for r in by_type},
        "by_risk": {r["risk_level"]: r["cnt"] for r in by_risk},
        "hourly": {r["hr"]: r["cnt"] for r in hourly_raw},
        "recent": [dict(r) for r in recent],
    }


# ──────────────────────────────────────────────────────────────────────────────
# ROUTES
# ──────────────────────────────────────────────────────────────────────────────

@app.route("/")
def dashboard():
    alert_type = request.args.get("type", "all")
    risk       = request.args.get("risk", "all")
    page       = int(request.args.get("page", 1))
    per_page   = 20

    try:
        stats  = fetch_stats()
        alerts = fetch_alerts(limit=500, alert_type=alert_type, risk=risk)
    except Exception as e:
        stats  = {"total": 0, "by_type": {}, "by_risk": {}, "hourly": {}, "recent": []}
        alerts = []
        print(f"DB error: {e}")

    # Paginate
    total_pages = max(1, (len(alerts) + per_page - 1) // per_page)
    page        = max(1, min(page, total_pages))
    paged       = alerts[(page - 1) * per_page : page * per_page]

    return render_template(
        "dashboard.html",
        alerts=paged,
        stats=stats,
        current_page=page,
        total_pages=total_pages,
        filter_type=alert_type,
        filter_risk=risk,
        now=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )


@app.route("/api/alerts")
def api_alerts():
    alert_type = request.args.get("type", "all")
    risk       = request.args.get("risk", "all")
    alerts     = fetch_alerts(limit=200, alert_type=alert_type, risk=risk)
    return jsonify({"status": "ok", "count": len(alerts), "alerts": alerts})


@app.route("/api/stats")
def api_stats():
    try:
        stats = fetch_stats()
        return jsonify({"status": "ok", **stats})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/snapshots/<path:filename>")
def serve_snapshot(filename):
    return send_from_directory(SNAPSHOT_DIR, filename)


# ──────────────────────────────────────────────────────────────────────────────
# RUN
# ──────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
