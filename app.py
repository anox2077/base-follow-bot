"""Base Follow Bot - Masaüstü Uygulaması

pywebview ile native macOS penceresi + Flask backend.
Çift tıkla açılır, tarayıcı gerekmez.

Çalıştır: python3 app.py
"""

import threading
import webview
from server import app as flask_app


def start_server():
    flask_app.run(host="127.0.0.1", port=5555, debug=False, use_reloader=False)


if __name__ == "__main__":
    # Flask server'ı arka planda başlat
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()

    # Native pencere aç
    webview.create_window(
        "Base Follow Bot",
        "http://127.0.0.1:5555",
        width=540,
        height=750,
        min_size=(460, 650),
    )
    webview.start()
