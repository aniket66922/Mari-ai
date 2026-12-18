import os, json, time, urllib.request

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"

def call(method, payload):
    req = urllib.request.Request(f"{API}/{method}", data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

offset = 0
last_reply = {}
while True:
    try:
        req = urllib.request.Request(f"{API}/getUpdates?timeout=25&offset={offset}")
        with urllib.request.urlopen(req, timeout=35) as r:
            updates = json.loads(r.read()).get("result", [])
        for u in updates:
            offset = u["update_id"] + 1
            msg = u.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            if chat_id and time.time() - last_reply.get(chat_id, 0) > 2:
                last_reply[chat_id] = time.time()
                call("sendMessage", {"chat_id": chat_id,
                    "text": "👋 Namaste!\n━━━━━━━━━━━━",
                    "reply_markup": {"inline_keyboard": [[
                        {"text": "👑 GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}
                    ]]}})
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
