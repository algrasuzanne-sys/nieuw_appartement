import requests
import os
import json
import re

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
STATE_FILE = "seen_available.json"

SITES = [
    {
        "name": "Blaak 333",
        "url": "https://apartmentfinder.hureninblaak333.nl/",
        "mode": "names",
        "pattern": r'(Blaak\s+\d+-\w+)[^<]{0,300}<b>Status</b>\s*Beschikbaar',
    },
    {
        "name": "Clubhouse Boompjes",
        "url": "https://www.woningzoeker.clubhouseboompjes.nl/",
        "mode": "count",
        "pattern": r'(\d+)\s*Beschikbaar',
    },
]

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return json.load(f)
    return {}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

def send_telegram(msg):
    requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
        json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"},
    )

def check_site(site, state):
    url = site["url"]
    name = site["name"]
    mode = site["mode"]

    try:
        resp = requests.get(url, timeout=15)
        html = resp.text
    except Exception as e:
        print(f"Fout bij ophalen {name}: {e}")
        return state

    if mode == "names":
        found = set(
            m.group(1).strip()
            for m in re.finditer(site["pattern"], html, re.DOTALL)
        )
        seen = set(state.get(name, []))
        new_items = found - seen
        if new_items:
            msg = f"🏠 *Nieuw beschikbaar: {name}!*\n\n"
            for apt in sorted(new_items):
                msg += f"• {apt}\n"
            msg += f"\n{url}"
            send_telegram(msg)
            print(f"Notificatie verstuurd voor {name}: {sorted(new_items)}")
        else:
            print(f"{name}: geen nieuwe appartementen.")
        state[name] = sorted(found)

    elif mode == "count":
        match = re.search(site["pattern"], html)
        current_count = int(match.group(1)) if match else 0
        previous_count = state.get(name, 0)
        if current_count > previous_count:
            msg = (
                f"🏠 *Nieuw beschikbaar: {name}!*\n\n"
                f"Aantal beschikbaar: {current_count} (was {previous_count})\n\n"
                f"{url}"
            )
            send_telegram(msg)
            print(f"Notificatie verstuurd voor {name}: {previous_count} → {current_count}")
        else:
            print(f"{name}: geen toename ({current_count} beschikbaar).")
        state[name] = current_count

    return state

def check():
    state = load_state()
    for site in SITES:
        state = check_site(site, state)
    save_state(state)

if __name__ == "__main__":
    check()
