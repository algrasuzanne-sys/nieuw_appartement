import requests
import os

URL = "https://apartmentfinder.hureninblaak333.nl/"
SUBSTRING = "<b>Status</b> Beschikbaar"
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def check():
    try:
        resp = requests.get(URL, timeout=15)
        if SUBSTRING in resp.text:
            message = (
                "🏠 *Appartement beschikbaar!*\n"
                f"Ga snel kijken: {URL}"
            )
            requests.post(
                f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
                json={"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"},
            )
            print("Notificatie verstuurd!")
        else:
            print("Nog niet beschikbaar.")
    except Exception as e:
        print(f"Fout: {e}")

if __name__ == "__main__":
    check()
