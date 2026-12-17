# GOALKING Telegram Bot + admin panel
# Token environment me rakho: BOT_TOKEN, code me kabhi mat likho.
import os, json, time, urllib.request

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "8972441131"))
API = f"https://api.telegram.org/bot{TOKEN}"

users = set()

def call(method, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(f"{API}/{method}", data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=35) as r:
        return json.loads(r.read())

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
            user_id = (msg.get("from") or {}).get("id")
            if not chat_id:
                continue
            users.add(user_id)
            is_admin = user_id == ADMIN_ID

            if text == "/myid":
                reply(chat_id, f"Tumhari Telegram ID: {user_id}")
            elif text == "/admin":
                if is_admin:
                    reply(chat_id, "Admin Panel\n"
                                   f"Users: {len(users)}\n\n"
                                   "/stats - hisaab dekho")
                else:
                    reply(chat_id, "Ye sirf admin ke liye hai.")
            elif text == "/stats" and is_admin:
                reply(chat_id, f"Users: {len(users)}")
            elif text in ("/start", "hi", "hello", "namaste"):
                reply(chat_id, "Namaste! Main GOALKING bot hoon.\nOwner: Aniket (@GOALKINGX_OFC)\n/website - website ka link\n/help - madad")
            elif text == "/website":
                reply(chat_id, "Website:\nhttps://muse.ai/s/goalkingx-key-if6zqsg34xkxa/fxVlkIEiWQPqmnAwotpaL_-8HSusCCO3oDdTHhYIs5A")
            elif text == "/help":
                reply(chat_id, "Madad ke liye owner se baat karo:\nAniket (@GOALKINGX_OFC)\n\n/website - website ka link\n/start - shuruaat")
            else:
                reply(chat_id, "Madad ke liye owner Aniket (@GOALKINGX_OFC) ko message karo, ya /help likho.")
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
