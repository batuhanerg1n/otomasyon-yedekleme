import os
import zipfile
import time
import subprocess
from urllib.parse import quote

import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ============================================================
#  AYARLAR — sadece burası değiştirilir
# ============================================================
YEDEK_KLASOR   = "./DosyaYedekleme"
ZIP_KONUM      = os.path.abspath("yedekle.zip")
ALICI_EPOSTA_DOSYA  = "kullaniciEposta.txt"
NUMARALAR_DOSYA     = "numaralar.txt"
MESAJLAR_DOSYA      = "otomatikmsjla.txt"
ADMIN_DOSYA         = "adminnumara.txt"
LOG_DOSYA           = "log.txt"
CHROME_PROFIL       = os.path.abspath("chrome-data")
# ============================================================


# ─── YARDIMCI FONKSİYONLAR ───────────────────────────────

def log(mesaj: str):
    """Konsola yaz ve log dosyasına ekle."""
    print(mesaj)
    with open(LOG_DOSYA, "a", encoding="utf-8") as f:
        f.write(mesaj + "\n")


def dosya_oku(yol: str) -> list[str]:
    with open(yol, "r", encoding="utf-8") as f:
        return [satir.strip() for satir in f.readlines() if satir.strip()]


def tarayici_baslat() -> webdriver.Chrome:
    chromedriver_autoinstaller.install()
    options = webdriver.ChromeOptions()
    options.add_argument(f"--user-data-dir={CHROME_PROFIL}")
    options.add_argument("--start-maximized")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_experimental_option("detach", True)

    if not os.path.exists(CHROME_PROFIL):
        os.makedirs(CHROME_PROFIL)

    return webdriver.Chrome(options=options)


# ─── ADIM 1: ZIP OLUŞTUR ─────────────────────────────────

def zip_olustur() -> bool:
    """YEDEK_KLASOR içindeki dosyaları ZIP_KONUM'a sıkıştırır."""
    if not os.path.exists(YEDEK_KLASOR):
        log(f"[HATA] Yedeklenecek klasör bulunamadı: {YEDEK_KLASOR}")
        return False

    with zipfile.ZipFile(ZIP_KONUM, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(YEDEK_KLASOR):
            for dosya in files:
                tam_yol = os.path.join(root, dosya)
                goreceli = os.path.relpath(tam_yol, YEDEK_KLASOR)
                zf.write(tam_yol, goreceli)

    log(f"[ZIP] Oluşturuldu: {ZIP_KONUM}")
    return True


# ─── ADIM 2: GOOGLE DRIVE'A YÜKLE ───────────────────────

def drive_yukle(driver: webdriver.Chrome) -> bool:
    log("[DRIVE] Yükleme başlıyor...")
    try:
        driver.get("https://drive.google.com/drive/home")

        yeni_btn = WebDriverWait(driver, 60).until(
            EC.element_to_be_clickable(
                (By.XPATH, '//*[@id="drive_main_page"]//button[1]/span[2]')
            )
        )
        yeni_btn.click()
        time.sleep(1)

        # Dosya yükle kısayolu: Alt+C → U
        ActionChains(driver).key_down(Keys.ALT).send_keys("c").key_up(Keys.ALT).perform()
        time.sleep(1)
        ActionChains(driver).send_keys("u").perform()
        time.sleep(2)

        # Dosya yolu gönder
        ActionChains(driver).send_keys(ZIP_KONUM + Keys.RETURN).perform()
        time.sleep(10)

        log("[DRIVE] Dosya yüklendi.")
        return True
    except Exception as e:
        log(f"[HATA] Drive yükleme: {e}")
        return False


# ─── ADIM 3: GMAIL İLE MAİL AT ───────────────────────────

def gmail_gonder(driver: webdriver.Chrome, alici: str) -> bool:
    log(f"[GMAIL] Mail gönderiliyor → {alici}")
    try:
        driver.get("https://mail.google.com/")
        time.sleep(10)

        compose = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable(
                (By.XPATH, '//div[@role="button" and contains(., "Oluştur")]'
                           '| //div[@role="button" and contains(., "Compose")]')
            )
        )
        compose.click()
        time.sleep(5)

        # Alıcı
        to_field = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.NAME, "to"))
        )
        to_field.send_keys(alici)
        to_field.send_keys(Keys.TAB)
        time.sleep(1)

        # Konu
        konu = driver.find_element(By.NAME, "subjectbox")
        konu.send_keys("Otomatik Yedek Dosyası")
        time.sleep(1)

        # Gövde
        govde = driver.find_element(
            By.XPATH, '//div[@aria-label="Mesaj Gövdesi" or @aria-label="Message Body"]'
        )
        govde.send_keys(
            "Merhaba,\n\nYedek dosyası Google Drive'a yüklendi ve ekte iletilmektedir.\n\nOtomatik bildirim."
        )
        time.sleep(1)

        # Gönder
        gonder = driver.find_element(
            By.XPATH, '//div[@role="button" and contains(@aria-label, "Gönder")]'
                      '| //div[@role="button" and contains(@aria-label, "Send")]'
        )
        gonder.click()
        time.sleep(3)

        log("[GMAIL] Mail gönderildi.")
        return True
    except Exception as e:
        log(f"[HATA] Gmail: {e}")
        return False


# ─── ADIM 4: WHATSAPP BİLDİRİM ───────────────────────────

def wp_mesaj_gonder(driver: webdriver.Chrome, numara: str, mesaj: str):
    url = f"https://web.whatsapp.com/send?phone={numara}&text={quote(mesaj)}"
    driver.get(url)
    time.sleep(10)
    try:
        gonder_btn = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable(
                (By.XPATH, '//button[contains(@aria-label, "Gönder") or contains(@aria-label, "Send")]')
            )
        )
        gonder_btn.click()
        time.sleep(5)
        log(f"[WP] Mesaj gönderildi → {numara}")
    except Exception as e:
        log(f"[HATA] WP mesaj ({numara}): {e}")


def wp_yanit_kontrol(driver: webdriver.Chrome) -> str | None:
    try:
        mesajlar = driver.find_elements(
            By.XPATH, '//div[contains(@class,"message-in")]//span[@dir="ltr"]'
        )
        if mesajlar:
            return mesajlar[-1].text
    except Exception as e:
        log(f"[HATA] WP yanıt okuma: {e}")
    return None


def whatsapp_akisi(driver: webdriver.Chrome, drive_basarili: bool):
    """QR ile giriş yap, tüm numaralara mesaj gönder, yanıtları admin'e ilet."""
    log("[WP] WhatsApp Web açılıyor...")
    driver.get("https://web.whatsapp.com")

    try:
        WebDriverWait(driver, 90).until(
            EC.presence_of_element_located((By.XPATH, '//div[@id="pane-side"]'))
        )
    except Exception:
        log("[HATA] WhatsApp Web'e giriş yapılamadı.")
        return

    numaralar = dosya_oku(NUMARALAR_DOSYA)
    mesajlar  = dosya_oku(MESAJLAR_DOSYA)
    admin     = dosya_oku(ADMIN_DOSYA)[0]

    durum = "başarıyla tamamlandı ✅" if drive_basarili else "BAŞARISIZ oldu ❌"
    bildirim = f"Otomatik yedekleme işlemi {durum}. ZIP: {os.path.basename(ZIP_KONUM)}"

    for numara in numaralar:
        for mesaj in mesajlar:
            wp_mesaj_gonder(driver, numara, mesaj)

            yanit = None
            for _ in range(30):
                yanit = wp_yanit_kontrol(driver)
                if yanit:
                    log(f"[WP] Yanıt alındı ({numara}): {yanit}")
                    wp_mesaj_gonder(driver, admin, f"{numara} kişisinden yanıt: {yanit}")
                    break
                time.sleep(1)

            if not yanit:
                log(f"[WP] Yanıt alınamadı: {numara}")

    # Son olarak admin'e yedekleme durumunu bildir
    wp_mesaj_gonder(driver, admin, bildirim)


# ─── ANA AKIŞ ─────────────────────────────────────────────

def main():
    # Gerekli dosyaları kontrol et
    for dosya in [ALICI_EPOSTA_DOSYA, NUMARALAR_DOSYA, MESAJLAR_DOSYA, ADMIN_DOSYA]:
        if not os.path.exists(dosya):
            log(f"[HATA] Eksik dosya: {dosya}")
            return

    alici_eposta = dosya_oku(ALICI_EPOSTA_DOSYA)[0]

    # 1. ZIP oluştur
    if not zip_olustur():
        return

    # 2. Tarayıcı başlat
    driver = tarayici_baslat()
    drive_basarili = False

    try:
        # 3. Drive'a yükle
        drive_basarili = drive_yukle(driver)

        # 4. Mail at
        gmail_gonder(driver, alici_eposta)

        # 5. WhatsApp bildirimi
        whatsapp_akisi(driver, drive_basarili)

    except Exception as e:
        log(f"[KRİTİK HATA] {e}")
    finally:
        driver.quit()
        log("[BİTİŞ] Tarayıcı kapatıldı.")


if __name__ == "__main__":
    main()
