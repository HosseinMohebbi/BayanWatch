import os
import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from dotenv import load_dotenv
import requests

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
URL_BASE = os.getenv("URL_BASE", "https://my.bayanebartar.org/courses?term=")
INTERVAL = int(os.getenv("INTERVAL_SECONDS", 300))

if not BOT_TOKEN or not CHAT_ID:
    raise SystemExit("BOT_TOKEN or CHAT_ID not set in .env")

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

# تنظیمات Chrome headless
chrome_options = Options()
chrome_options.add_argument("--headless")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--disable-dev-shm-usage")
driver = webdriver.Chrome(options=chrome_options)

TERM_FILE = "latest_term.txt"

def save_latest_term(term):
    with open(TERM_FILE, "w") as f:
        f.write(str(term))

def load_latest_term(default=77):
    if os.path.exists(TERM_FILE):
        try:
            return int(open(TERM_FILE).read().strip())
        except:
            return default
    return default

LATEST_KNOWN_TERM = load_latest_term()

def send_telegram(msg: str):
    payload = {"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"}
    try:
        r = requests.post(TELEGRAM_API, data=payload, timeout=10)
        r.raise_for_status()
        logging.info("Telegram message sent.")
    except Exception as e:
        logging.exception("Failed to send Telegram message: %s", e)

def has_courses():
    return len(driver.find_elements(By.CSS_SELECTOR, "app-course-item-ticket")) > 0

def main():
    global LATEST_KNOWN_TERM

    logging.info("Starting Bayan Watcher (Selenium, only new term notifications)...")
    while True:
        try:
            next_term = LATEST_KNOWN_TERM + 1
            driver.get(f"{URL_BASE}{next_term}")

            # اگر کلاس برای ترم بعدی وجود دارد، ترم جدید باز شده
            if has_courses():
                send_telegram(f"🎉 ترم جدید اضافه شد:")
                LATEST_KNOWN_TERM = next_term
                save_latest_term(LATEST_KNOWN_TERM)
                logging.info(f"Detected new term: {next_term}")

        except Exception as e:
            logging.exception("Error checking courses: %s", e)
            send_telegram(f"⚠️ خطا در بررسی سایت: {e}")

        time.sleep(INTERVAL)

if __name__ == "__main__":
    try:
        main()
    finally:
        driver.quit()
