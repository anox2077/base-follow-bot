"""Base Follow Bot - Web API Server

Flask backend. Tarayıcıda açılan modern UI ile çalışır.
Çalıştır: python3 server.py
"""

import threading
import json
import os
import gc
import webbrowser
from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory

from bot import run_bot, test_mode, check_bluestacks

app = Flask(__name__, static_folder="web", static_url_path="")

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")

# Durum
state = {
    "running": False,
    "status": "idle",       # idle, running, stopping, testing
    "followed": 0,
    "quota": 0,
    "logs": [],
    "connected": False,
    "window": None,
}
stop_event = threading.Event()
bot_thread = None


def log_cb(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    entry = f"[{ts}] {msg}"
    state["logs"].append(entry)
    # Son 200 log tut
    if len(state["logs"]) > 200:
        state["logs"] = state["logs"][-200:]


def progress_cb(cur, total):
    state["followed"] = cur
    state["quota"] = total


# ── Sayfalar ──

@app.route("/")
def index():
    return send_from_directory("web", "index.html")


# ── API ──

@app.route("/api/status")
def api_status():
    return jsonify({
        "running": state["running"],
        "status": state["status"],
        "followed": state["followed"],
        "quota": state["quota"],
        "connected": state["connected"],
        "window": state["window"],
    })


@app.route("/api/logs")
def api_logs():
    since = request.args.get("since", 0, type=int)
    return jsonify({"logs": state["logs"][since:]})


@app.route("/api/settings", methods=["GET"])
def api_get_settings():
    return jsonify(load_settings())


@app.route("/api/settings", methods=["POST"])
def api_save_settings():
    data = request.json
    save_settings(data)
    return jsonify({"ok": True})


@app.route("/api/start", methods=["POST"])
def api_start():
    global bot_thread
    if state["running"]:
        return jsonify({"error": "Bot zaten calisiyor"}), 400

    stop_event.clear()
    state["running"] = True
    state["status"] = "running"
    state["logs"] = []

    s = load_settings()
    data = request.json or {}
    quota = data.get("quota", s["quota"])
    state["quota"] = quota
    state["followed"] = 0

    def _run():
        try:
            run_bot(
                quota=quota,
                min_delay=s["min_delay"],
                max_delay=s["max_delay"],
                scroll_delay=s["scroll_delay"],
                stop_event=stop_event,
                log_cb=log_cb,
                progress_cb=progress_cb,
            )
        except Exception as e:
            log_cb(f"[HATA] {e}")
        finally:
            state["running"] = False
            state["status"] = "idle"
            gc.collect()

    bot_thread = threading.Thread(target=_run, daemon=True)
    bot_thread.start()
    return jsonify({"ok": True})


@app.route("/api/stop", methods=["POST"])
def api_stop():
    if not state["running"]:
        return jsonify({"error": "Bot calismıyor"}), 400
    stop_event.set()
    state["status"] = "stopping"
    log_cb("Durdurma sinyali gonderildi...")
    return jsonify({"ok": True})


@app.route("/api/test", methods=["POST"])
def api_test():
    if state["running"]:
        return jsonify({"error": "Bot zaten calisiyor"}), 400

    state["running"] = True
    state["status"] = "testing"
    state["logs"] = []

    def _test():
        try:
            count = test_mode(log_cb=log_cb)
            log_cb(f"Test tamamlandi: {count} buton bulundu.")
        except Exception as e:
            log_cb(f"[HATA] {e}")
        finally:
            state["running"] = False
            state["status"] = "idle"
            gc.collect()

    threading.Thread(target=_test, daemon=True).start()
    return jsonify({"ok": True})


@app.route("/api/check")
def api_check():
    ok, win = check_bluestacks()
    state["connected"] = ok
    state["window"] = f"{win[2]}x{win[3]}" if win else None
    return jsonify({"connected": ok, "window": state["window"]})


# ── Ayarlar ──

def load_settings():
    defaults = {"quota": 50, "min_delay": 3.0, "max_delay": 8.0, "scroll_delay": 2.0}
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                defaults.update(json.load(f))
        except:
            pass
    return defaults


def save_settings(data):
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except:
        pass


if __name__ == "__main__":
    print("\n  Base Follow Bot")
    print("  http://localhost:5555\n")
    import sys
    if "--no-browser" not in sys.argv:
        webbrowser.open("http://localhost:5555")
    app.run(host="127.0.0.1", port=5555, debug=False)
