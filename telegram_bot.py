# GOALKING Telegram Bot
import os, json, time, urllib.request

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "8972441131"))
API = f"https://api.telegram.org/bot{TOKEN}"

content = {"phone": "Abhi kuch nahi hai.", "pc": "Abhi kuch nahi hai."}

def call(method, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(f"{API}/{method}", data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=35) as r:
        return json.loads(r.read())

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
                    def btn(name, key):
                        v = content[key].strip()
                        if v.startswith("http://") or v.startswith("https://"):
                            return {"text": name, "url": v}
                        return {"text": name, "callback_data": key}
                    call("sendMessage", {
                        "chat_id": chat_id,
                        "text": "Select karo: Phone ya PC?",
                        "reply_markup": {"inline_keyboard": [[
                            btn("Phone", "phone"),
                            btn("PC", "pc")
                        ], [
                            {"text": "Back", "callback_data": "back"}
                        ]]}
                    })
                elif data in ("phone", "pc"):
                    call("sendMessage", {
                        "chat_id": chat_id,
                        "text": content[data],
                        "reply_markup": {"inline_keyboard": [[
                            {"text": "Back", "callback_data": "back"}
                        ]]}
                    })
                elif data == "back":
                    main_menu(chat_id)
                continue
            msg = u.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            user_id = (msg.get("from") or {}).get("id")
            raw = (msg.get("text") or "").strip()
            if not chat_id:
                continue
            if user_id == ADMIN_ID and raw.lower().startswith("/addphone "):
                content["phone"] = raw.split(maxsplit=1)[1]
                call("sendMessage", {"chat_id": chat_id, "text": "Phone wala dal gaya."})
            elif user_id == ADMIN_ID and raw.lower().startswith("/addpc "):
                content["pc"] = raw.split(maxsplit=1)[1]
                call("sendMessage", {"chat_id": chat_id, "text": "PC wala dal gaya."})
            elif user_id == ADMIN_ID and raw.lower() == "/admin":
                call("sendMessage", {"chat_id": chat_id, "text":
                    "Admin Panel\n/addphone jo dena hai - Phone par ye milega\n/addpc jo dena hai - PC par ye milega"})
            else:
                main_menu(chat_id)
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
