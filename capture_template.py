"""Template oluşturma aracı.

Emülatörden ekran görüntüsü alır ve Follow/Following butonlarını
kesip template olarak kaydeder.

Kullanım:
1. Emülatörde Base App'i aç, followers listesine git
2. Bu scripti çalıştır
3. Ekran görüntüsü açılır, Follow butonunu fare ile seç
4. Template otomatik kaydedilir
"""

import cv2
import sys
from adb_utils import check_device, take_screenshot


# Seçim değişkenleri
roi_start = None
roi_end = None
selecting = False
img = None
img_copy = None


def mouse_callback(event, x, y, flags, param):
    global roi_start, roi_end, selecting, img, img_copy

    if event == cv2.EVENT_LBUTTONDOWN:
        roi_start = (x, y)
        selecting = True

    elif event == cv2.EVENT_MOUSEMOVE and selecting:
        img_copy = img.copy()
        cv2.rectangle(img_copy, roi_start, (x, y), (0, 255, 0), 2)
        cv2.imshow("Ekran Goruntusu - Butonu sec", img_copy)

    elif event == cv2.EVENT_LBUTTONUP:
        roi_end = (x, y)
        selecting = False
        img_copy = img.copy()
        cv2.rectangle(img_copy, roi_start, roi_end, (0, 255, 0), 2)
        cv2.imshow("Ekran Goruntusu - Butonu sec", img_copy)


def capture_template(output_name):
    global img, img_copy

    # Cihaz kontrolü
    connected, info = check_device()
    if not connected:
        print(f"[HATA] {info}")
        sys.exit(1)
    print(f"Cihaz: {info}")

    # Ekran görüntüsü al
    print("Ekran goruntusu aliniyor...")
    screenshot_path = take_screenshot()

    # Görseli yükle
    img = cv2.imread(screenshot_path)
    if img is None:
        print("[HATA] Ekran goruntusu yuklenemedi!")
        sys.exit(1)

    # Ekranı küçült (çok büyükse)
    h, w = img.shape[:2]
    scale = 1.0
    if h > 1200:
        scale = 1200 / h
        display_img = cv2.resize(img, (int(w * scale), int(h * scale)))
    else:
        display_img = img.copy()

    img = display_img
    img_copy = img.copy()

    print("\n--- TALIMATLAR ---")
    print("1. Acilan pencerede Follow butonunun etrafini fare ile sec")
    print("2. Secimi yaptiktan sonra ENTER'a bas")
    print("3. Iptal icin ESC'ye bas")
    print("-------------------\n")

    cv2.namedWindow("Ekran Goruntusu - Butonu sec")
    cv2.setMouseCallback("Ekran Goruntusu - Butonu sec", mouse_callback)
    cv2.imshow("Ekran Goruntusu - Butonu sec", img)

    while True:
        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC
            print("Iptal edildi.")
            cv2.destroyAllWindows()
            sys.exit(0)
        elif key == 13:  # ENTER
            break

    cv2.destroyAllWindows()

    if roi_start is None or roi_end is None:
        print("[HATA] Secim yapilmadi!")
        sys.exit(1)

    # Seçili bölgeyi kes
    x1 = min(roi_start[0], roi_end[0])
    y1 = min(roi_start[1], roi_end[1])
    x2 = max(roi_start[0], roi_end[0])
    y2 = max(roi_start[1], roi_end[1])

    # Ölçeği geri al (orijinal çözünürlüğe dönüştür)
    orig_img = cv2.imread(screenshot_path)
    orig_h, orig_w = orig_img.shape[:2]
    actual_scale = orig_h / img.shape[0]

    ox1 = int(x1 * actual_scale)
    oy1 = int(y1 * actual_scale)
    ox2 = int(x2 * actual_scale)
    oy2 = int(y2 * actual_scale)

    cropped = orig_img[oy1:oy2, ox1:ox2]

    output_path = f"templates/{output_name}.png"
    cv2.imwrite(output_path, cropped)
    print(f"\nTemplate kaydedildi: {output_path}")
    print(f"Boyut: {cropped.shape[1]}x{cropped.shape[0]} piksel")


if __name__ == "__main__":
    print("Ne kaydetmek istiyorsun?")
    print("1. Follow butonu")
    print("2. Following butonu")
    choice = input("Secim (1/2): ").strip()

    if choice == "1":
        capture_template("follow_button")
    elif choice == "2":
        capture_template("following_button")
    else:
        print("Gecersiz secim!")
