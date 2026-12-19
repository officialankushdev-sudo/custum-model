#!/usr/bin/env python3
"""Web app: paste product links, get seller leads.  Run:  python app.py  ->  http://127.0.0.1:5000"""
import os

from flask import Flask, Response, jsonify, render_template, request

from leadfinder import find_lead
from leadfinder.export import leads_to_csv

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/lookup")
def lookup():
    data = request.get_json(force=True) or {}
    url = (data.get("url") or "").strip() or None
    seller = (data.get("seller_name") or "").strip() or None
    if not url and not seller:
        return jsonify({"error": "Paste a product link or type a seller name."}), 400
    if url and not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        lead = find_lead(url, seller_name=seller, deep=not data.get("quick"), log=app.logger.info)
    except Exception as exc:  # noqa: BLE001
        app.logger.exception("lookup failed")
        return jsonify({"error": f"Lookup failed: {exc}"}), 500
    return jsonify(lead)


@app.post("/api/csv")
def csv_export():
    leads = (request.get_json(force=True) or {}).get("leads", [])
    return Response(
        leads_to_csv(leads),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=seller_leads.csv"},
    )


if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "5000")), debug=False)
