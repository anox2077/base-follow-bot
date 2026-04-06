# Base Follow Bot

Base App (Coinbase sosyal uygulamasi) uzerinde otomatik takip botu. BlueStacks emulator uzerinde calisan Follow butonlarini tespit edip tiklar.

## Ozellikler

- **Template Matching** - OpenCV ile Follow/Following buton tespiti
- **Modern Web UI** - Tarayici tabanli modern koyu tema arayuz (pywebview ile native pencere)
- **Cross-Platform** - macOS (screencapture + cliclick) ve Windows (ADB) destegi
- **Akilli Scroll** - Liste sonuna kadar otomatik kaydirma
- **Insan Davranisi** - Rastgele bekleme sureleri (3-8 sn arasi)
- **Canli Log** - Anlık islem kayitlari ve ilerleme cubugu
- **Ayarlanabilir** - Kota, bekleme sureleri, hassasiyet GUI uzerinden degistirilebilir
- **Guvenli Durdurma** - ESC tusu veya Durdur butonu ile aninda durdurma

## Ekran Goruntusu

Uygulama koyu temali "Mission Control" tasarimina sahip modern bir dashboard sunar:
- Durum paneli (BlueStacks baglantisi, bot durumu)
- Buyuk ilerleme gostergesi
- Ayarlar (kota slider, bekleme sureleri)
- Terminal tarzi log alani
- Baslat / Durdur / Test Et butonlari

## Kurulum

### macOS

```bash
# Gerekli paketleri kur
pip3 install flask pywebview opencv-python numpy

# cliclick kur (tiklama icin)
brew install cliclick

# Uygulamayi baslat
python3 app.py
```

### Windows

1. **Python 3.9+** kur: https://www.python.org/downloads/
   - Kurulumda **"Add Python to PATH"** kutusunu isaretlemeyi unutma!
2. **BlueStacks** kur ve ADB'yi etkinlestir:
   - BlueStacks Ayarlar > Gelismis > Android Debug Bridge (ADB) > Ac
3. `Baslat.bat` dosyasina cift tikla
   - Ilk seferde gerekli paketler otomatik kurulur
   - Sonraki acilislarda dogrudan uygulama acilir

### Windows EXE Olusturma (Opsiyonel)

Tek bir .exe dosyasi olusturmak icin:
1. Once `Baslat.bat` ile en az bir kez calistir (paketler kurulsun)
2. `exe_olustur.bat` dosyasina cift tikla
3. `dist/BaseFollowBot.exe` dosyasi olusur

## Kullanim

1. BlueStacks'i ac ve Base App'e giris yap
2. Takip etmek istedigin bir hesabin **Followers** listesini ac
3. `python3 app.py` ile botu baslat (veya `Baslat.bat` Windows'ta)
4. Arayuzden kota ve ayarlari yap
5. **Baslat** butonuna tikla
6. Durdurmak icin **ESC** tusu veya **Durdur** butonu

### CLI Kullanimi (GUI olmadan)

```bash
# Test modu (sadece tespit, tiklama yapmaz)
python3 bot.py --test

# 20 kisi takip et
python3 bot.py 20

# Varsayilan kotayla (50)
python3 bot.py
```

## Dosya Yapisi

```
BaseFollowBot/
├── app.py                  # Masaustu uygulama (pywebview)
├── server.py               # Flask API server
├── bot.py                  # Ana bot mantigi
├── config.py               # Ayarlar
├── platform_utils.py       # Platform soyutlama (macOS/Windows)
├── mac_utils.py            # macOS: screencapture + cliclick
├── adb_utils.py            # Windows: ADB komutlari
├── detector.py             # OpenCV template matching
├── capture_template.py     # Template yakalama araci
├── web/
│   └── index.html          # Modern web arayuzu
├── templates/
│   ├── follow_button.png   # Follow butonu template
│   └── following_button.png # Following butonu template
├── Baslat.bat              # Windows tek-tikla baslat
├── exe_olustur.bat         # Windows EXE olusturucu
└── README.md
```

## Teknik Detaylar

### Platform Destegi

| Ozellik | macOS | Windows |
|---------|-------|---------|
| Screenshot | screencapture + OpenCV crop | ADB screencap |
| Tiklama | cliclick | ADB input tap |
| Scroll | cliclick drag | ADB input swipe |
| Pencere tespiti | AppleScript | ADB devices |

### Buton Tespiti

OpenCV `matchTemplate` ile coklu olcekte template matching:
- Follow butonlari (mavi) tespit edilir
- Following butonlari (beyaz/gri) tespit edilir ve haric tutulur
- Yakin noktalar birlestirilir (duplicate onleme)
- Y koordinatina gore siralanir (yukaridan asagiya)

### Guvenlik Onlemleri

- Gunluk kota limiti (varsayilan: 50, maks: 1000)
- Rastgele bekleme sureleri (insan davranisi simulasyonu)
- Bos ekran sayaci (5 bos ekrandan sonra otomatik durma)
- Manuel durdurma (ESC tusu)

## Ayarlar

| Ayar | Varsayilan | Aciklama |
|------|------------|----------|
| Takip Kotasi | 50 | Tek seferde takip edilecek kisi sayisi |
| Min Bekleme | 3 sn | Tiklamalar arasi minimum bekleme |
| Max Bekleme | 8 sn | Tiklamalar arasi maksimum bekleme |
| Scroll Bekleme | 2 sn | Kaydirma sonrasi bekleme |
| Eslesme Hassasiyeti | 0.80 | Template matching esik degeri (0-1) |

## Gelistirme Notlari

- macOS'ta Tkinter/CustomTkinter render sorunlari yasandi → Web UI + pywebview cozumu
- CGEvent subprocess crash sorunu → cliclick cozumu
- BlueStacks macOS'ta ADB desteklemiyor → screencapture + cliclick native yaklasim
- BlueStacks Windows'ta ADB destekliyor → dogrudan ADB kullanimi
