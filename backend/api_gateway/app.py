from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os

# ---------------- CONFIG / CONSTANTS ----------------
ACCOUNT_BASE = os.environ.get("ACCOUNT_SERVICE_URL", "http://account-service:5001")
ACCOUNT_URL = f"{ACCOUNT_BASE}/accounts"
AUTH_URL = f"{ACCOUNT_BASE}/auth"
TXN_URL = os.environ.get("TRANSACTION_SERVICE_URL", "http://transaction-service:5002/transactions")

# ---------------- UTILS ----------------
def ok_resp(msg, data=None):
    payload = {"msg": msg}
    if data is not None:
        payload.update(data)
    return payload

# ---------------- APP FACTORY ----------------
def create_app():
    app = Flask(__name__)
    CORS(app, resources={r"/*": {"origins": "*"}})

    # Health check
    @app.route("/")
    def index():
        return jsonify(ok_resp("API Gateway running", {
            "account_service": ACCOUNT_URL,
            "auth_service": AUTH_URL,
            "transaction_service": TXN_URL
        }))

    # ---------------- AUTH PROXY ----------------
    @app.route("/auth", methods=["GET", "POST", "PATCH", "DELETE"])
    def auth_proxy_root():
        try:
            resp = requests.request(
                method=request.method,
                url=AUTH_URL,
                headers={key: value for key, value in request.headers if key != "Host"},
                params=request.args,
                json=request.get_json(silent=True),
                timeout=5
            )
            return (resp.content, resp.status_code, resp.headers.items())
        except requests.RequestException as e:
            return jsonify({"error": f"Auth Service unavailable: {str(e)}"}), 503

    @app.route("/auth/<path:path>", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
    def auth_proxy(path):
        url = f"{AUTH_URL}/{path}"
        try:
            resp = requests.request(
                method=request.method,
                url=url,
                headers={key: value for key, value in request.headers if key != "Host"},
                params=request.args,
                json=request.get_json(silent=True),
                timeout=5
            )
            return (resp.content, resp.status_code, resp.headers.items())
        except requests.RequestException as e:
            return jsonify({"error": f"Auth Service unavailable: {str(e)}"}), 503

    # ---------------- ACCOUNTS PROXY ----------------
    @app.route("/accounts", methods=["GET", "POST", "PATCH", "DELETE"])
    def accounts_proxy_root():
        try:
            resp = requests.request(
                method=request.method,
                url=ACCOUNT_URL,
                headers={key: value for key, value in request.headers if key != "Host"},
                params=request.args,
                json=request.get_json(silent=True),
                timeout=5
            )
            return (resp.content, resp.status_code, resp.headers.items())
        except requests.RequestException as e:
            return jsonify({"error": f"Account Service unavailable: {str(e)}"}), 503

    @app.route("/accounts/<path:path>", methods=["GET", "POST", "PATCH", "DELETE"])
    def accounts_proxy(path):
        try:
            resp = requests.request(
                method=request.method,
                url=f"{ACCOUNT_URL}/{path}",
                headers={key: value for key, value in request.headers if key != "Host"},
                params=request.args,
                json=request.get_json(silent=True),
                timeout=5
            )
            return (resp.content, resp.status_code, resp.headers.items())
        except requests.RequestException as e:
            return jsonify({"error": f"Account Service unavailable: {str(e)}"}), 503

    # ---------------- TRANSACTIONS PROXY ----------------
    @app.route("/transactions", methods=["GET", "POST", "PATCH", "DELETE"])
    def txn_proxy_root():
        try:
            resp = requests.request(
                method=request.method,
                url=TXN_URL,
                headers={key: value for key, value in request.headers if key != "Host"},
                params=request.args,
                json=request.get_json(silent=True),
                timeout=5
            )
            return (resp.content, resp.status_code, resp.headers.items())
        except requests.RequestException as e:
            return jsonify({"error": f"Transaction Service unavailable: {str(e)}"}), 503

    @app.route("/transactions/<path:path>", methods=["GET", "POST", "PATCH", "DELETE"])
    def txn_proxy(path):
        try:
            resp = requests.request(
                method=request.method,
                url=f"{TXN_URL}/{path}",
                headers={key: value for key, value in request.headers if key != "Host"},
                params=request.args,
                json=request.get_json(silent=True),
                timeout=5
            )
            return (resp.content, resp.status_code, resp.headers.items())
        except requests.RequestException as e:
            return jsonify({"error": f"Transaction Service unavailable: {str(e)}"}), 503

    return app

# ---------------- MAIN ENTRY ----------------
if __name__ == "__main__":
    app = create_app()
    app.run(port=5000, host="0.0.0.0")
