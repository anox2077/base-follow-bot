"""WhatsApp'tan gelen ekran görüntüsünden ilk template'leri kes."""

import cv2

img_path = "/Users/sametorhan/Library/Containers/net.whatsapp.WhatsApp/Data/tmp/documents/EC320DDA-2682-4524-A4A7-3203A3D354FB/PHOTO-2026-04-06-19-49-53.jpg"

img = cv2.imread(img_path)
if img is None:
    print("Gorsel yuklenemedi!")
    exit(1)

h, w = img.shape[:2]
print(f"Gorsel boyutu: {w}x{h}")

# Follow butonlarından birini kes (Tamim Khan'ın yanındaki)
# Görsele bakarak yaklaşık koordinatları belirliyorum
# Butonlar sağ tarafta, beyaz arka plan üzerinde siyah "Follow" yazısı

# Birkaç farklı yükseklikten deneyelim - görselin boyutuna göre oransal hesaplayalım
# Tamim Khan satırı yaklaşık %22-25 civarı
button_x1 = int(w * 0.73)
button_x2 = int(w * 0.93)
button_y1 = int(h * 0.195)
button_y2 = int(h * 0.235)

follow_btn = img[button_y1:button_y2, button_x1:button_x2]
cv2.imwrite("templates/follow_button.png", follow_btn)
print(f"Follow button template kaydedildi: {follow_btn.shape[1]}x{follow_btn.shape[0]}")

# Görseli kontrol için buton çevresine dikdörtgen çiz
debug = img.copy()
cv2.rectangle(debug, (button_x1, button_y1), (button_x2, button_y2), (0, 255, 0), 3)
cv2.imwrite("/tmp/debug_template.png", debug)
print("Debug gorsel: /tmp/debug_template.png")
