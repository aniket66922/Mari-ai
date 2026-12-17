# GOALKING Telegram Bot - key dene wala bot
# Token environment me rakho: BOT_TOKEN, code me kabhi mat likho.
import os, json, time, urllib.request, random, string

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"

def call(method, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(f"{API}/{method}", data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=35) as r:
        return json.loads(r.read())

def make_key(days):
    body = "-".join("".join(random.choices(string.ascii_uppercase + string.digits, k=4)) for _ in range(4))
    return f"GKX-{body} ({days} din)"

def reply(chat_id, text):
    call("sendMessage", {"chat_id": chat_id, "text": text})

offset = 0
print("Bot chalu hai...")
while True:
    try:
        updates = call("getUpdates", {"offset": offset, "timeout": 30}).get("result", [])
        for u in updates:
            offset = u["update_id"] + 1
            msg = u.get("message") or {}
            text = (msg.get("text") or "").strip().lower()
            chat_id = (msg.get("chat") or {}).get("id")
            if not chat_id:
                continue
            if text in ("/start", "hi", "hello", "namaste"):
                reply(chat_id, "Namaste! Main GOALKING bot hoon.\nFree key ke liye likho:\n/key1 - 1 din\n/key7 - 7 din\n/key30 - 30 din")
            elif text == "/key1":
                reply(chat_id, "Tumhari free key:\n" + make_key(1))
            elif text == "/key7":
                reply(chat_id, "Tumhari free key:\n" + make_key(7))
            elif text == "/key30":
                reply(chat_id, "Tumhari free key:\n" + make_key(30))
            else:
                reply(chat_id, "Free key ke liye /key1, /key7 ya /key30 likho.")
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
