import requests
import os
import json
import re

URL = "https://apartmentfinder.hureninblaak333.nl/"
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
STATE_FILE = "seen_available.json"

def get_available_apartments(html):
    """Haal alle appartementnamen op met status Beschikbaar."""
    available = set()
    # Zoek blokken met een appartementnaam vlak voor <b>Status</b> Beschikbaar
    for match in re.finditer(
        r'(Blaak\s+\d+-\w+)[^<]{0,300}<b>Status</b>\s*Beschikbaar',
        html, re.DOTALL
    ):
        available.add(match.group(1).strip())
    return available

def load_seen():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return set(json.load(f))
    return set()

def save_seen(available):
    with open(STATE_FILE, "w") as f:
        json.dump(sorted(available), f)

def check():
    try:
        resp = requests.get(URL, timeout=15)
        available = get_available_apartments(resp.text)
        seen = load_seen()
        new_apartments = available - seen

        if new_apartments:
            msg = "🏠 *Nieuw beschikbaar op Blaak 333!*\n\n"
            for apt in sorted(new_apartments):
                msg += f"• {apt}\n"
            msg += f"\n{URL}"
            requests.post(
                f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
                json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"},
            )
            print(f"Notificatie verstuurd: {sorted(new_apartments)}")
        else:
            print("Geen nieuwe beschikbare appartementen.")

        # Sla de huidige stand op (ook als er niets nieuw is)
        save_seen(available)

    except Exception as e:
        print(f"Fout: {e}")

if __name__ == "__main__":
    check()
