"""Follow butonu tespit modülü - OpenCV template matching"""

import cv2
import numpy as np
from config import MATCH_THRESHOLD, FOLLOW_BUTTON_TEMPLATE, FOLLOWING_BUTTON_TEMPLATE


def load_template(path):
    """Template görselini yükle."""
    template = cv2.imread(path)
    if template is None:
        raise FileNotFoundError(f"Template bulunamadı: {path}")
    return template


def find_buttons(screenshot_path, template_path, threshold=MATCH_THRESHOLD):
    """Ekran görüntüsünde template'e uyan butonları bul.

    Returns:
        List of (x, y, w, h) - her butonun ekran görüntüsü içindeki
        merkez koordinatları ve boyutları
    """
    screen = cv2.imread(screenshot_path)
    template = load_template(template_path)

    if screen is None:
        raise FileNotFoundError(f"Ekran görüntüsü yüklenemedi: {screenshot_path}")

    # Farklı ölçeklerde dene (Retina ekran farkları için)
    th, tw = template.shape[:2]
    sh, sw = screen.shape[:2]

    best_buttons = []
    best_scale = 1.0

    for scale in [1.0, 0.5, 2.0, 0.75, 1.5]:
        scaled_t = cv2.resize(template, (int(tw * scale), int(th * scale)))
        sth, stw = scaled_t.shape[:2]

        # Template ekrandan büyükse atla
        if sth > sh or stw > sw:
            continue

        result = cv2.matchTemplate(screen, scaled_t, cv2.TM_CCOEFF_NORMED)
        locations = np.where(result >= threshold)

        buttons = []
        for pt_y, pt_x in zip(*locations):
            center_x = pt_x + stw // 2
            center_y = pt_y + sth // 2
            buttons.append((center_x, center_y))

        buttons = merge_nearby(buttons, min_distance=30)

        if len(buttons) > len(best_buttons):
            best_buttons = buttons
            best_scale = scale

    # Y koordinatına göre sırala (yukarıdan aşağıya)
    best_buttons.sort(key=lambda b: b[1])

    return best_buttons


def merge_nearby(points, min_distance=30):
    """Birbirine çok yakın noktaları birleştir."""
    if not points:
        return []

    merged = [points[0]]
    for px, py in points[1:]:
        too_close = False
        for mx, my in merged:
            if abs(px - mx) < min_distance and abs(py - my) < min_distance:
                too_close = True
                break
        if not too_close:
            merged.append((px, py))

    return merged


def find_follow_buttons(screenshot_path):
    """Follow butonlarını bul (Following olanları hariç tut).

    Returns:
        follow_buttons: Tıklanacak Follow butonlarının koordinatları [(x, y), ...]
    """
    # Follow butonlarını bul
    try:
        follow_buttons = find_buttons(screenshot_path, FOLLOW_BUTTON_TEMPLATE)
    except FileNotFoundError:
        print("[HATA] Follow button template bulunamadı!")
        return []

    # Following butonlarını bul (bunları hariç tutacağız)
    try:
        following_buttons = find_buttons(screenshot_path, FOLLOWING_BUTTON_TEMPLATE)
    except FileNotFoundError:
        # Following template yoksa sorun değil
        following_buttons = []

    # Following butonlarına yakın olan Follow tespitlerini çıkar
    filtered = []
    for fx, fy in follow_buttons:
        is_following = False
        for gx, gy in following_buttons:
            if abs(fx - gx) < 50 and abs(fy - gy) < 20:
                is_following = True
                break
        if not is_following:
            filtered.append((fx, fy))

    return filtered


def debug_detection(screenshot_path):
    """Tespit edilen butonları ekran görüntüsü üzerinde işaretle (debug için)."""
    screen = cv2.imread(screenshot_path)
    if screen is None:
        return

    follow_buttons = find_follow_buttons(screenshot_path)

    for x, y in follow_buttons:
        cv2.circle(screen, (x, y), 15, (0, 255, 0), 3)
        cv2.putText(screen, "FOLLOW", (x - 30, y - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    debug_path = "/tmp/debug_detection.png"
    cv2.imwrite(debug_path, screen)
    print(f"Debug görsel kaydedildi: {debug_path}")
    return debug_path
