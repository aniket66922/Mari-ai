# GOALKING Telegram Bot
import os, json, time, urllib.request, random, string

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"

def call(method, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(f"{API}/{method}", data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=35) as r:
        return json.loads(r.read())

def make_key():
    body = "-".join("".join(random.choices(string.ascii_uppercase + string.digits, k=4)) for _ in range(4))
    return f"GKX-{body}"

def main_menu(chat_id):
    call("sendMessage", {
        "chat_id": chat_id,
        "text": "Namaste!",
        "reply_markup": {"inline_keyboard": [
            [{"text": "Generate", "callback_data": "generate"}],
            [{"text": "GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}]
        ]}
    })

offset = 0
while True:
    try:
        updates = call("getUpdates", {"offset": offset, "timeout": 30}).get("result", [])
        for u in updates:
            offset = u["update_id"] + 1
            if "callback_query" in u:
                cq = u["callback_query"]
                chat_id = cq["message"]["chat"]["id"]
                data = cq.get("data", "")
                call("answerCallbackQuery", {"callback_query_id": cq["id"]})
                if data == "generate":
                    call("sendMessage", {
                        "chat_id": chat_id,
                        "text": "Select karo: Phone ya PC?",
                        "reply_markup": {"inline_keyboard": [[
                            {"text": "Phone", "callback_data": "phone"},
                            {"text": "PC", "callback_data": "pc"}
                        ], [
                            {"text": "Back", "callback_data": "back"}
                        ]]}
                    })
                elif data in ("phone", "pc"):
                    call("sendMessage", {
                        "chat_id": chat_id,
                        "text": f"{data.upper()} ke liye tumhari key:\n{make_key()}",
                        "reply_markup": {"inline_keyboard": [[
                            {"text": "Back", "callback_data": "back"}
                        ]]}
                    })
                elif data == "back":
                    main_menu(chat_id)
                continue
            msg = u.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            if chat_id:
                main_menu(chat_id)
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
