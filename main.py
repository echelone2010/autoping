import os
import requests
from flask import Flask, jsonify

app = Flask(__name__)

# --- КОНФИГУРАЦИЯ ---
# 1. Ваш внешний сайт для пинга (замените на нужный вам)
EXTERNAL_URL = "https://liana-private.onrender.com" 

# 2. Определение URL вашего собственного сервера
# Render автоматически устанавливает внешний URL в этой переменной.
# Если переменная не найдена (локальный запуск), используется локальный адрес.
# Для самопинга лучше использовать конечный эндпоинт, который просто возвращает статус
RENDER_HOST = os.environ.get("RENDER_EXTERNAL_URL", "http://127.0.0.1:5000")
SELF_URL = f"{RENDER_HOST}/internal_ping"

# Порт, на котором будет работать сервер
SERVER_PORT = int(os.environ.get("PORT", 5000))
# --------------------

@app.route("/internal_ping")
def internal_ping_endpoint():
    """Эндпоинт, который просто возвращает статус OK."""
    return jsonify({"status": "OK", "message": "Internal check successful"})

@app.route("/ping")
def perform_pings():
    """Главный эндпоинт, который пингует сам себя и внешний сайт."""
    results = {}
    
    # 1. ПИНГ САМОГО СЕБЯ (Self-Ping)
    try:
        # Примечание: Для Render необходимо разрешить самому себе обращаться по внешнему URL
        self_response = requests.get(SELF_URL, timeout=5)
        results['self_ping'] = {
            "url": SELF_URL,
            "status_code": self_response.status_code,
            "success": self_response.status_code == 200,
            "response_time_ms": int(self_response.elapsed.total_seconds() * 1000)
        }
    except requests.exceptions.RequestException as e:
        results['self_ping'] = {"url": SELF_URL, "success": False, "error": str(e)}

    # 2. ПИНГ ВНЕШНЕГО САЙТА (External Ping)
    try:
        external_response = requests.get(EXTERNAL_URL, timeout=5)
        results['external_ping'] = {
            "url": EXTERNAL_URL,
            "status_code": external_response.status_code,
            "success": external_response.status_code == 200,
            "response_time_ms": int(external_response.elapsed.total_seconds() * 1000)
        }
    except requests.exceptions.RequestException as e:
        results['external_ping'] = {"url": EXTERNAL_URL, "success": False, "error": str(e)}

    # Возвращаем все результаты
    return jsonify({
        "message": "Ping operations complete",
        "results": results
    })

if __name__ == "__main__":
    print(f"Server is running on port {SERVER_PORT}")
    print(f"Self-ping URL is set to {SELF_URL}")
    # Render требует, чтобы вы слушали порт, указанный в переменной окружения PORT, и хост '0.0.0.0'
    app.run(host="0.0.0.0", port=SERVER_PORT)
