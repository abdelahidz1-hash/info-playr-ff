import os
import time
import threading
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

PRIMARY_API_URL = "https://auraffxserverinfocheckerapi.onrender.com/api/player"
API_URL = "https://api.gameskinbo.com/ff-info/get"
API_KEYS = [
    os.environ.get("GAMESKINBO_API_KEY") or "w-hjBpwmPVzCOTB0APH3mWKWzIWPS-sXxMFo2oWBBsI",
    "CUZHhkVUP1ya1o7Pt1pdoXiBmmPFP_5RZkiPhMwf8ow",
    "Qolt7D_mm3mmO7Hjx0G1GW7u1eJWr6mX7AiOVmpJPbA",
    "gpUDkVQKaXHufkhhkFsayy1iF4wmDGbEmNP4DKfmnqE",
    "0VJY_mE0QGuBvlJwQiC8jgiYWDX4QNzbNPdAafoTnD4",
    "bgfziP0bjNea83--H5dYr5UvX0U806on55obuxs7J1c",
    "DmmeiaHPPiGxm-yGhxIMZN4T-HKw1-WuL6zIzLOfD4k",
    "eAjFh3MKfYG3eWwW9KBGp-wSVV3tHDwDKFKwnAbpa2k",
]

KEY_LIMIT = 50
RESET_SECONDS = 24 * 60 * 60  # 24 ساعة لإعادة امتلاء الرصيد

_lock = threading.Lock()
_key_usage = {k: {"count": 0, "reset_at": time.time() + RESET_SECONDS} for k in API_KEYS}


def _get_key_state(api_key):
    now = time.time()
    with _lock:
        state = _key_usage.setdefault(api_key, {"count": 0, "reset_at": now + RESET_SECONDS})
        if now >= state["reset_at"]:
            state["count"] = 0
            state["reset_at"] = now + RESET_SECONDS
        remaining = max(0, KEY_LIMIT - state["count"])
        retry_after = max(0, int(state["reset_at"] - now))
        return state["count"], remaining, retry_after


def _consume_key(api_key):
    now = time.time()
    with _lock:
        state = _key_usage.setdefault(api_key, {"count": 0, "reset_at": now + RESET_SECONDS})
        if now >= state["reset_at"]:
            state["count"] = 0
            state["reset_at"] = now + RESET_SECONDS
        if state["count"] >= KEY_LIMIT:
            return False
        state["count"] += 1
        return True


def _mark_key_exhausted(api_key):
    now = time.time()
    with _lock:
        state = _key_usage.setdefault(api_key, {"count": 0, "reset_at": now + RESET_SECONDS})
        state["count"] = KEY_LIMIT
        if state["reset_at"] <= now:
            state["reset_at"] = now + RESET_SECONDS


@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


@app.get("/")
def health():
    return jsonify({"status": "ok", "endpoint": "/player?uid=...&region=ME"})


@app.get("/player")
def get_player():
    uid = (request.args.get("uid") or "").strip()
    region = (request.args.get("region") or "BD").strip().upper()
    if not uid:
        return jsonify({"error": "uid is required"}), 400

    last_error = None
    exhausted_keys = []

    # المصدر الدائم الأول قبل مفاتيح gameskinbo
    try:
        pr = requests.get(
            PRIMARY_API_URL,
            params={"uid": uid, "region": region},
            timeout=15,
        )
        if 200 <= pr.status_code < 300:
            resp = app.response_class(
                response=pr.text,
                status=pr.status_code,
                mimetype="application/json",
            )
            resp.headers["Content-Type"] = "application/json; charset=utf-8"
            resp.headers["X-API-Source"] = "primary"
            return resp
        last_error = f"Primary HTTP {pr.status_code}"
    except requests.RequestException as e:
        last_error = str(e)

    for idx, api_key in enumerate(API_KEYS, start=1):
        count, remaining, retry_after = _get_key_state(api_key)
        if remaining <= 0:
            notice = {
                "key_index": idx,
                "status": "exhausted_refilling",
                "message": f"المفتاح رقم {idx} نفد ({KEY_LIMIT}/{KEY_LIMIT}) وهو قيد الامتلاء",
                "retry_after_seconds": retry_after,
            }
            exhausted_keys.append(notice)
            last_error = notice["message"]
            continue

        if not _consume_key(api_key):
            continue

        try:
            r = requests.get(
                API_URL,
                headers={"x-api-key": api_key},
                params={"uid": uid, "region": region},
                timeout=15,
            )
            if r.status_code == 429:
                _mark_key_exhausted(api_key)
                _, _, retry_after = _get_key_state(api_key)
                notice = {
                    "key_index": idx,
                    "status": "exhausted_refilling",
                    "message": f"المفتاح رقم {idx} نفد وهو قيد الامتلاء",
                    "retry_after_seconds": retry_after,
                }
                exhausted_keys.append(notice)
                last_error = notice["message"]
                continue

            if 200 <= r.status_code < 300:
                resp = app.response_class(
                    response=r.text,
                    status=r.status_code,
                    mimetype="application/json",
                )
                resp.headers["Content-Type"] = "application/json; charset=utf-8"
                if exhausted_keys:
                    resp.headers["X-Key-Notice"] = " | ".join(n["message"] for n in exhausted_keys)
                return resp

            last_error = f"HTTP {r.status_code}"
        except requests.RequestException as e:
            last_error = str(e)

    return jsonify({
        "error": last_error or "All API keys exhausted",
        "status": "exhausted_refilling",
        "keys": exhausted_keys,
    }), 502
