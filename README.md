# 📦 Otomatik Yedekleme & Bildirim Sistemi

Dosyaları otomatik olarak ZIP'leyen, Google Drive'a yükleyen, Gmail ile mail atan ve WhatsApp üzerinden ilgili kişileri bilgilendiren otomasyon aracı.

## 🔄 Akış

```
Dosyaları ZIP'le → Google Drive'a Yükle → Gmail ile Mail At → WhatsApp Bildirimi Gönder
```

## 🚀 Kurulum

### 1. Gereksinimler
```bash
pip install selenium chromedriver-autoinstaller
```

### 2. Gerekli Dosyaları Oluştur

| Dosya | İçerik |
|---|---|
| `kullaniciEposta.txt` | Mail atılacak adres (tek satır) |
| `numaralar.txt` | WP mesaj atılacak numaralar (her satıra bir numara, başında ülke kodu: `+905...`) |
| `otomatikmsjla.txt` | Gönderilecek mesajlar (her satıra bir mesaj) |
| `adminnumara.txt` | Admin WP numarası (tek satır) |

### 3. Yedeklenecek Dosyaları Koy
`DosyaYedekleme/` klasörüne yedeklemek istediğin dosyaları at.

### 4. Çalıştır
```bash
python main.py
```

İlk çalıştırmada Chrome açılır, **WhatsApp Web QR kodunu tarat.**  
Sonraki çalıştırmalarda oturum hatırlanır.

## 📁 Proje Yapısı

```
├── main.py                  # Ana script
├── DosyaYedekleme/          # Yedeklenecek dosyalar buraya
├── kullaniciEposta.txt      # Alıcı mail adresi
├── numaralar.txt            # WP numara listesi
├── otomatikmsjla.txt        # Gönderilecek mesajlar
├── adminnumara.txt          # Admin numarası
├── log.txt                  # Otomatik oluşur, işlem logları
└── chrome-data/             # Otomatik oluşur, Chrome oturumu
```

## ⚠️ Notlar

- Google hesabına ilk girişte manuel login gerekebilir.
- WhatsApp Web'de QR her yeni `chrome-data` dizininde bir kez taranır.
- `log.txt` dosyası her çalışmada güncellenir.

## 🛠️ Teknolojiler

- Python 3.10+
- Selenium WebDriver
- chromedriver-autoinstaller
- Google Drive Web UI
- Gmail Web UI  
- WhatsApp Web
