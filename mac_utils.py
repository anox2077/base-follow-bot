"""macOS yardımcı fonksiyonları - ekran görüntüsü, tıklama, scroll.

BlueStacks penceresi üzerinde çalışır.
ADB yerine macOS native araçlarını kullanır:
- screencapture: ekran görüntüsü
- cliclick via subprocess: tıklama ve scroll
- osascript: pencere bilgisi
"""

import subprocess
import time
from config import SCREENSHOT_PATH, BLUESTACKS_WINDOW_NAME, SCROLL_AMOUNT


def run_applescript(script):
    """AppleScript çalıştır."""
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True, text=True, timeout=10
    )
    return result.stdout.strip()


def get_bluestacks_window():
    """BlueStacks pencere konumunu ve boyutunu al.

    Returns:
        (x, y, width, height) veya None
    """
    script = f'''
    tell application "System Events"
        tell process "{BLUESTACKS_WINDOW_NAME}"
            set win to first window
            set winPos to position of win
            set winSize to size of win
            set x to item 1 of winPos
            set y to item 2 of winPos
            set w to item 1 of winSize
            set h to item 2 of winSize
            return (x as text) & "," & (y as text) & "," & (w as text) & "," & (h as text)
        end tell
    end tell
    '''
    try:
        output = run_applescript(script)
        parts = output.split(",")
        if len(parts) == 4:
            return tuple(int(float(p.strip())) for p in parts)
    except Exception as e:
        print(f"[HATA] BlueStacks penceresi bulunamadı: {e}")
    return None


def take_screenshot():
    """BlueStacks penceresinin ekran görüntüsünü al."""
    import cv2

    win = get_bluestacks_window()
    if not win:
        raise RuntimeError("BlueStacks penceresi bulunamadı!")

    x, y, w, h = win
    full_path = "/tmp/bluestack_full.png"

    # Tam ekranı yakala
    subprocess.run(["screencapture", "-x", full_path], timeout=10)

    # OpenCV ile pencere bölgesini kes
    full_img = cv2.imread(full_path)
    if full_img is None:
        raise RuntimeError("Ekran görüntüsü alınamadı!")

    fh, fw = full_img.shape[:2]

    # Retina ölçek faktörünü hesapla
    # Ekran gerçek çözünürlüğünü al
    screen_info = subprocess.run(
        ["system_profiler", "SPDisplaysDataType"],
        capture_output=True, text=True, timeout=10
    ).stdout

    # Retina ölçeğini tahmin et: görüntü boyutu / pencere boyutu
    # screencapture Retina'da 2x çözünürlükte yakalar
    import re
    # Basit yaklaşım: fotoğrafı analiz et
    # system_profiler'dan gerçek çözünürlüğü bul
    retina_scale = round(fw / 1440) if fw > 2000 else 1  # Yaygın Mac çözünürlükleri
    if retina_scale < 1:
        retina_scale = 2  # Varsayılan Retina

    # Pencere koordinatlarını piksel koordinatlarına çevir
    px = int(x * retina_scale)
    py = int(y * retina_scale)
    pw = int(w * retina_scale)
    ph = int(h * retina_scale)

    # Sınırları kontrol et
    px = max(0, min(px, fw - 1))
    py = max(0, min(py, fh - 1))
    pw = min(pw, fw - px)
    ph = min(ph, fh - py)

    cropped = full_img[py:py+ph, px:px+pw]
    cv2.imwrite(SCREENSHOT_PATH, cropped)

    return SCREENSHOT_PATH, (x, y, w, h)


def bring_to_front():
    """BlueStacks penceresini öne getir."""
    script = f'''
    tell application "{BLUESTACKS_WINDOW_NAME}"
        activate
    end tell
    '''
    try:
        run_applescript(script)
        time.sleep(0.5)
    except Exception:
        script2 = f'''
        tell application "System Events"
            set frontmost of process "{BLUESTACKS_WINDOW_NAME}" to true
        end tell
        '''
        run_applescript(script2)
        time.sleep(0.5)


def click_at(screen_x, screen_y):
    """Ekranda belirtilen koordinata tıkla (cliclick)."""
    subprocess.run(["cliclick", f"c:{screen_x},{screen_y}"], timeout=5)


def scroll_down_at(screen_x, screen_y, amount=SCROLL_AMOUNT):
    """BlueStacks'te aşağı kaydır (adım adım drag/swipe)."""
    drag_distance = 400
    start_y = screen_y + drag_distance // 2
    end_y = screen_y - drag_distance // 2
    steps = 20
    step_size = (start_y - end_y) // steps

    subprocess.run(["cliclick", f"dd:{screen_x},{start_y}"], timeout=5)
    time.sleep(0.05)
    for i in range(steps):
        current_y = start_y - (step_size * (i + 1))
        subprocess.run(["cliclick", f"m:{screen_x},{current_y}"], timeout=5)
        time.sleep(0.03)
    subprocess.run(["cliclick", f"du:{screen_x},{end_y}"], timeout=5)
