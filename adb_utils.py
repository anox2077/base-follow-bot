"""ADB yardımcı fonksiyonları - ekran görüntüsü, tıklama, scroll"""

import subprocess
import time
from config import ADB_PATH, SCREENSHOT_PATH, SCROLL_X, SCROLL_START_Y, SCROLL_END_Y, SCROLL_DURATION_MS


def run_adb(args):
    """ADB komutu çalıştır ve çıktıyı döndür."""
    cmd = [ADB_PATH] + args
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    if result.returncode != 0:
        raise RuntimeError(f"ADB hatası: {result.stderr.strip()}")
    return result.stdout.strip()


def check_device():
    """Bağlı cihaz/emülatör var mı kontrol et."""
    output = run_adb(["devices"])
    lines = [l for l in output.strip().split("\n")[1:] if l.strip() and "device" in l]
    if not lines:
        return False, "Bağlı cihaz bulunamadı. Emülatörü başlat veya telefonu bağla."
    device_id = lines[0].split("\t")[0]
    return True, device_id


def take_screenshot():
    """Ekran görüntüsü al ve yerel dosyaya kaydet."""
    run_adb(["shell", "screencap", "-p", "/sdcard/screen.png"])
    run_adb(["pull", "/sdcard/screen.png", SCREENSHOT_PATH])
    run_adb(["shell", "rm", "/sdcard/screen.png"])
    return SCREENSHOT_PATH


def tap(x, y):
    """Ekranda belirtilen koordinata tıkla."""
    run_adb(["shell", "input", "tap", str(int(x)), str(int(y))])


def scroll_down():
    """Ekranı aşağı kaydır."""
    run_adb([
        "shell", "input", "swipe",
        str(SCROLL_X), str(SCROLL_START_Y),
        str(SCROLL_X), str(SCROLL_END_Y),
        str(SCROLL_DURATION_MS)
    ])


def get_screen_size():
    """Ekran çözünürlüğünü al."""
    output = run_adb(["shell", "wm", "size"])
    # "Physical size: 1080x2400" formatında döner
    size_str = output.split(":")[-1].strip()
    w, h = size_str.split("x")
    return int(w), int(h)
