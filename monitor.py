import os
import requests
from datetime import datetime, timezone, timedelta

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

def send_telegram(msg):
    if not BOT_TOKEN or not CHAT_ID:
        print("Walang BOT_TOKEN o CHAT_ID")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"}, timeout=15)
def main():
    send_telegram("✅ <b>TEST ALERT!</b>\n\nGumagana na yung BitGo Monitor mo boss! Pag may bagong hoodeth token, ganito yung matatanggap mo.")
    headers = {"Accept": "application/vnd.github+json"}

    r = requests.get("https://api.github.com/repos/BitGo/BitGoJS/pulls?state=open&per_page=20&sort=created&direction=desc", headers=headers, timeout=20)
    if r.status_code != 200:
        print(f"GitHub API error: {r.status_code}")
        return
    now = datetime.now(timezone.utc)
    for pr in r.json():
        created = datetime.fromisoformat(pr['created_at'].replace("Z", "+00:00"))
        if (now - created) > timedelta(minutes=10):
            continue
        title = pr['title'].lower()
        body = (pr.get('body') or "").lower()
        if "hoodeth" in title or "hoodeth" in body or "cashcat" in title:
            msg = f"🚨 <b>BITGO NEW PR DETECTED!</b>\n\n<b>Title:</b> {pr['title']}\n<b>Link:</b> {pr['html_url']}"
            print(f"FOUND: {pr['title']}")
            send_telegram(msg)
    r2 = requests.get("https://api.github.com/repos/BitGo/BitGoJS/commits?path=modules/statics/src/hoodethTokens.ts&per_page=5", headers=headers, timeout=20)
    if r2.status_code == 200:
        for c in r2.json():
            created = datetime.fromisoformat(c['commit']['committer']['date'].replace("Z", "+00:00"))
            if (now - created) > timedelta(minutes=10):
                continue
            msg = f"🔥 <b>HOODETH TOKENS FILE UPDATED!</b>\n\n<b>Commit:</b> {c['commit']['message'][:200]}\n<b>Link:</b> {c['html_url']}"
            print(f"FILE UPDATE: {c['commit']['message']}")
            send_telegram(msg)
    print("Check done - walang bago o na-alert na")

if __name__ == "__main__":
    main()
