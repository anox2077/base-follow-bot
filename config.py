# Base App Follow Bot - Ayarlar
import platform
import os

# ── Platform tespiti ──
IS_WINDOWS = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"

# ── Genel ayarlar ──
DAILY_QUOTA = 50
MIN_DELAY = 3
MAX_DELAY = 8
SCROLL_DELAY = 2
MATCH_THRESHOLD = 0.80

# ── Template dosyaları ──
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FOLLOW_BUTTON_TEMPLATE = os.path.join(BASE_DIR, "templates", "follow_button.png")
FOLLOWING_BUTTON_TEMPLATE = os.path.join(BASE_DIR, "templates", "following_button.png")

# ── Ekran görüntüsü ──
if IS_WINDOWS:
    SCREENSHOT_PATH = os.path.join(os.environ.get("TEMP", "C:\\Temp"), "bluestack_screen.png")
else:
    SCREENSHOT_PATH = "/tmp/bluestack_screen.png"

# ── BlueStacks ──
BLUESTACKS_WINDOW_NAME = "BlueStacks"

# ── macOS ayarları ──
SCROLL_AMOUNT = 5

# ── Windows / ADB ayarları ──
ADB_PATH = "adb"  # PATH'te olmalı veya tam yol verilebilir
SCROLL_X = 540
SCROLL_START_Y = 1600
SCROLL_END_Y = 800
SCROLL_DURATION_MS = 300

# ── Log ──
LOG_FILE = os.path.join(BASE_DIR, "bot_log.txt")
