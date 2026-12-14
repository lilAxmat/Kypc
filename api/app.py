"""REST API."""
import hmac, logging, os
from pathlib import Path
from flask import Flask, jsonify, request
from data.repository import ExpenseRepository
from services.expenses import ExpenseService
from services.rates import RateClient, RateUnavailable

def create_app(db_path=None, rates=None, auth=None):
    logging.basicConfig(level=logging.INFO)
    user, password = auth or (os.getenv("APP_USER", "admin"), os.getenv("APP_PASSWORD"))
    if not password:
        raise RuntimeError("Задайте переменную окружения APP_PASSWORD")
    app = Flask(__name__)
    app.json.ensure_ascii = False
    repo = ExpenseRepository(db_path or os.getenv("DB_PATH", "expenses.db"))
    service = ExpenseService(repo, rates or RateClient())

    def error(message, code):
        logging.warning("%s %s -> %s: %s", request.method, request.path, code, message)
        return jsonify(error=str(message)), code

    @app.before_request
    def check_auth():
        a = request.authorization
        if not (a and a.type == "basic"
                and hmac.compare_digest((a.username or "").encode(), user.encode())
                and hmac.compare_digest((a.password or "").encode(), password.encode())):
            logging.warning("Отказ в доступе: %s %s", request.method, request.path)
            return "Требуется вход", 401, {"WWW-Authenticate": 'Basic realm="expenses"'}

    app.register_error_handler(ValueError, lambda e: error(e, 400))
    app.register_error_handler(RateUnavailable, lambda e: error(e, 503))

    @app.post("/api/expenses")
    def create():
        return jsonify(service.create(request.get_json(silent=True))), 201
    @app.get("/api/expenses")
    def index():
        return jsonify(repo.all())
    @app.delete("/api/expenses/<int:i>")
    def delete(i):
        return ("", 204) if repo.delete(i) else error("расход не найден", 404)
    @app.get("/api/report")
    def report():
        return jsonify(repo.totals())
    app.get("/")(lambda: (Path(__file__).parent / "page.html").read_text(encoding="utf-8"))
    return app

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler("app.log", encoding="utf-8")])
    create_app().run(port=int(os.getenv("PORT", 5000)))
