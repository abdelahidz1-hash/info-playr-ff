import os
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

API_URL = "https://api.gameskinbo.com/ff-info/get"
DEFAULT_API_KEY = "Qolt7D_mm3mmO7Hjx0G1GW7u1eJWr6mX7AiOVmpJPbA"


@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


@app.get("/")
def health():
    return jsonify({"status": "ok", "endpoint": "/player?uid=...&region=ME"})


@app.get("/player")
def get_player():
    api_key = os.environ.get("GAMESKINBO_API_KEY") or DEFAULT_API_KEY

    uid = (request.args.get("uid") or "").strip()
    region = (request.args.get("region") or "BD").strip().upper()
    if not uid:
        return jsonify({"error": "uid is required"}), 400

    try:
        r = requests.get(
            API_URL,
            headers={"x-api-key": api_key},
            params={"uid": uid, "region": region},
            timeout=15,
        )
        return (
            r.text,
            r.status_code,
            {"Content-Type": "application/json; charset=utf-8"},
        )
    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 502
