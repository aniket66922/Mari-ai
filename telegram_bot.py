# GOALKING Telegram Bot
import os, json, time, urllib.request

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"

def call(method, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(f"{API}/{method}", data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=35) as r:
        return json.loads(r.read())

offset = 0
while True:
    try:
        updates = call("getUpdates", {"offset": offset, "timeout": 30}).get("result", [])
        for u in updates:
            offset = u["update_id"] + 1
            msg = u.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            if chat_id:
                call("sendMessage", {
                    "chat_id": chat_id,
                    "text": "Namaste! Owner: Aniket",
                    "reply_markup": {"inline_keyboard": [[
                        {"text": "GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}
                    ]]}
                })
    except Exception as e:
        print("Error:", e)
        time.sleep(5)

# auto-restart test
