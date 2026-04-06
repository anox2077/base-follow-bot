"""Platform soyutlama katmanı.

macOS'ta: screencapture + cliclick (mac_utils)
Windows'ta: ADB (adb_utils)

Bot bu modülü import eder, platform farkını bilmez.
"""

from config import IS_WINDOWS, IS_MAC, SCREENSHOT_PATH, SCROLL_AMOUNT

if IS_WINDOWS:
    # ── Windows: ADB üzerinden ──
    from adb_utils import (
        check_device,
        take_screenshot as _adb_screenshot,
        tap,
        scroll_down as _adb_scroll,
        get_screen_size,
    )

    def get_bluestacks_window():
        """BlueStacks bağlantısını kontrol et (ADB device)."""
        ok, info = check_device()
        if ok:
            try:
                w, h = get_screen_size()
                return (0, 0, w, h)
            except Exception:
                return (0, 0, 1080, 2400)
        return None

    def take_screenshot():
        """ADB ile screenshot al."""
        path = _adb_screenshot()
        # ADB'de window_rect = tam ekran
        try:
            w, h = get_screen_size()
            return path, (0, 0, w, h)
        except Exception:
            return path, (0, 0, 1080, 2400)

    def bring_to_front():
        """Windows'ta gerek yok - ADB doğrudan cihaza erişir."""
        pass

    def click_at(screen_x, screen_y):
        """ADB ile tıkla."""
        tap(screen_x, screen_y)

    def scroll_down_at(screen_x, screen_y, amount=SCROLL_AMOUNT):
        """ADB ile scroll."""
        _adb_scroll()

    def convert_to_screen_coords(img_x, img_y, window_rect):
        """ADB'de koordinat dönüşümü - doğrudan geçir."""
        return img_x, img_y

else:
    # ── macOS: native araçlar ──
    from mac_utils import (
        get_bluestacks_window,
        take_screenshot,
        bring_to_front,
        click_at,
        scroll_down_at,
    )

    def convert_to_screen_coords(img_x, img_y, window_rect):
        """Retina ekran koordinat dönüşümü."""
        import cv2
        from config import SCREENSHOT_PATH as sp

        win_x, win_y, win_w, win_h = window_rect
        img = cv2.imread(sp)
        if img is None:
            return win_x + img_x, win_y + img_y

        img_h, img_w = img.shape[:2]
        scale_x = win_w / img_w
        scale_y = win_h / img_h
        screen_x = win_x + int(img_x * scale_x)
        screen_y = win_y + int(img_y * scale_y)
        return screen_x, screen_y
