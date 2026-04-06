"""Base App Follow Bot - Ana script

BlueStacks üzerinde çalışan Base App'te otomatik takip botu.
macOS native araçlarını kullanır (screencapture + cliclick).

Kullanım (CLI):
    python3 bot.py          # Varsayılan kotayla (50)
    python3 bot.py 10       # 10 kişi takip et
    python3 bot.py --test   # Sadece tespit testi yap (tıklama yapmaz)

GUI:
    python3 gui.py
"""

import sys
import time
import random
import threading
from datetime import datetime

from config import DAILY_QUOTA, MIN_DELAY, MAX_DELAY, SCROLL_DELAY, LOG_FILE
from platform_utils import (
    take_screenshot, bring_to_front, click_at, scroll_down_at,
    get_bluestacks_window, convert_to_screen_coords,
)
from detector import find_follow_buttons, debug_detection


def log(message, callback=None):
    """Konsola ve log dosyasına yaz. GUI callback varsa ona da gönder."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")
    if callback:
        callback(line)


def wait_random(min_delay, max_delay, stop_event=None, log_cb=None):
    """Rastgele bekleme (insan davranışı simülasyonu)."""
    delay = random.uniform(min_delay, max_delay)
    log(f"  {delay:.1f} sn bekleniyor...", log_cb)
    # Beklemeyi küçük parçalara böl (stop sinyali kontrol etmek için)
    elapsed = 0
    while elapsed < delay:
        if stop_event and stop_event.is_set():
            return False
        time.sleep(min(0.3, delay - elapsed))
        elapsed += 0.3
    return True


def check_bluestacks():
    """BlueStacks bağlantı durumunu kontrol et."""
    win = get_bluestacks_window()
    return win is not None, win


def test_mode(log_cb=None, progress_cb=None):
    """Sadece tespit testi - tıklama yapmaz."""
    log("=== TEST MODU ===", log_cb)

    connected, win = check_bluestacks()
    if not connected:
        log("[HATA] BlueStacks penceresi bulunamadi!", log_cb)
        return 0

    log(f"BlueStacks penceresi: x={win[0]}, y={win[1]}, w={win[2]}, h={win[3]}", log_cb)
    bring_to_front()
    time.sleep(1)

    screenshot_path, window_rect = take_screenshot()
    log(f"Ekran goruntusu alindi: {screenshot_path}", log_cb)

    buttons = find_follow_buttons(screenshot_path)
    log(f"Tespit edilen Follow butonu sayisi: {len(buttons)}", log_cb)

    for i, (x, y) in enumerate(buttons):
        sx, sy = convert_to_screen_coords(x, y, window_rect)
        log(f"  Buton {i+1}: goruntu=({x},{y}) -> ekran=({sx},{sy})", log_cb)

    debug_path = debug_detection(screenshot_path)
    if debug_path:
        log(f"Debug gorsel: {debug_path}", log_cb)

    return len(buttons)


def run_bot(quota=DAILY_QUOTA, min_delay=MIN_DELAY, max_delay=MAX_DELAY,
            scroll_delay=SCROLL_DELAY, stop_event=None, log_cb=None, progress_cb=None):
    """Botu çalıştır.

    Args:
        quota: Takip edilecek kişi sayısı
        min_delay/max_delay: Tıklamalar arası bekleme aralığı
        scroll_delay: Scroll sonrası bekleme
        stop_event: threading.Event - durdurma sinyali
        log_cb: Log mesajları callback'i
        progress_cb: İlerleme callback'i (followed_count, quota)
    """
    log("=" * 40, log_cb)
    log("Base App Follow Bot baslatildi", log_cb)
    log(f"Gunluk kota: {quota}", log_cb)
    log("=" * 40, log_cb)

    connected, win = check_bluestacks()
    if not connected:
        log("[HATA] BlueStacks penceresi bulunamadi!", log_cb)
        return 0

    log(f"BlueStacks bulundu: {win[2]}x{win[3]} @ ({win[0]},{win[1]})", log_cb)
    bring_to_front()
    time.sleep(1)

    followed_count = 0
    empty_screens = 0
    max_empty_screens = 5

    if progress_cb:
        progress_cb(followed_count, quota)

    while followed_count < quota:
        # Durdurma kontrolü
        if stop_event and stop_event.is_set():
            log("Bot kullanici tarafindan durduruldu.", log_cb)
            break

        log(f"\n--- Takip edilen: {followed_count}/{quota} ---", log_cb)

        try:
            screenshot_path, window_rect = take_screenshot()
        except Exception as e:
            log(f"[HATA] Ekran goruntusu alinamadi: {e}", log_cb)
            time.sleep(3)
            continue

        buttons = find_follow_buttons(screenshot_path)
        log(f"Ekranda {len(buttons)} Follow butonu bulundu", log_cb)

        if not buttons:
            empty_screens += 1
            log(f"Buton bulunamadi ({empty_screens}/{max_empty_screens})", log_cb)

            if empty_screens >= max_empty_screens:
                log("Liste sona ulasmis olabilir. Bot durduruluyor.", log_cb)
                break

            win_x, win_y, win_w, win_h = window_rect
            scroll_down_at(win_x + win_w // 2, win_y + win_h // 2)
            time.sleep(scroll_delay)
            continue

        empty_screens = 0

        for img_x, img_y in buttons:
            if followed_count >= quota:
                break
            if stop_event and stop_event.is_set():
                break

            screen_x, screen_y = convert_to_screen_coords(img_x, img_y, window_rect)
            log(f"Follow tiklanıyor: ekran ({screen_x}, {screen_y})", log_cb)

            bring_to_front()
            time.sleep(0.3)
            click_at(screen_x, screen_y)
            followed_count += 1
            log(f"Takip edildi! ({followed_count}/{quota})", log_cb)

            if progress_cb:
                progress_cb(followed_count, quota)

            if followed_count < quota:
                if not wait_random(min_delay, max_delay, stop_event, log_cb):
                    break

        # Scroll
        if followed_count < quota and not (stop_event and stop_event.is_set()):
            log("Asagi kaydiriliyor...", log_cb)
            win_x, win_y, win_w, win_h = window_rect
            scroll_down_at(win_x + win_w // 2, win_y + win_h // 2)
            time.sleep(scroll_delay)

    log("\n" + "=" * 40, log_cb)
    log(f"Bot tamamlandi! Toplam {followed_count} kisi takip edildi.", log_cb)
    log("=" * 40, log_cb)

    if progress_cb:
        progress_cb(followed_count, quota)

    return followed_count


if __name__ == "__main__":
    if "--test" in sys.argv:
        test_mode()
    else:
        quota = DAILY_QUOTA
        for arg in sys.argv[1:]:
            try:
                quota = int(arg)
                break
            except ValueError:
                continue
        run_bot(quota)
