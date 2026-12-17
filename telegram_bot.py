# GOALKING Telegram Bot - key dene wala bot + admin panel
# Token environment me rakho: BOT_TOKEN, code me kabhi mat likho.
import os, json, time, urllib.request, random, string

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "8972441131"))  # sirf admin ki Telegram ID
API = f"https://api.telegram.org/bot{TOKEN}"

users = set()
keys_given = 0
bot_on = True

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
            user_id = (msg.get("from") or {}).get("id")
            if not chat_id:
                continue
            users.add(user_id)
            is_admin = ADMIN_ID and user_id == ADMIN_ID

            if text == "/myid":
                reply(chat_id, f"Tumhari Telegram ID: {user_id}")
            elif text == "/admin":
                if is_admin:
                    reply(chat_id, "Admin Panel\n"
                                   f"Users: {len(users)}\n"
                                   f"Keys di gayi: {keys_given}\n"
                                   f"Bot: {'CHALU' if bot_on else 'BAND'}\n\n"
                                   "/stats - hisaab dekho\n"
                                   "/band - key dena band karo\n"
                                   "/chalu - key dena chalu karo")
                else:
                    reply(chat_id, "Ye sirf admin ke liye hai.")
            elif text == "/stats" and is_admin:
                reply(chat_id, f"Users: {len(users)}\nKeys di gayi: {keys_given}\nBot: {'CHALU' if bot_on else 'BAND'}")
            elif text == "/band" and is_admin:
                bot_on = False
                reply(chat_id, "Key dena band kar diya.")
            elif text == "/chalu" and is_admin:
                bot_on = True
                reply(chat_id, "Key dena chalu kar diya.")
            elif text in ("/start", "hi", "hello", "namaste"):
                reply(chat_id, "Namaste! Main GOALKING bot hoon.\nFree key ke liye likho:\n/key1 - 1 din\n/key7 - 7 din\n/key30 - 30 din\n/website - key website")
            elif text == "/website":
                reply(chat_id, "Key website:\nhttps://muse.ai/s/goalkingx-key-if6zqsg34xkxa/fxVlkIEiWQPqmnAwotpaL_-8HSusCCO3oDdTHhYIs5A")
            elif text == "/help":
                reply(chat_id, "Madad:\n/key1 - 1 din ki free key\n/key7 - 7 din ki free key\n/key30 - 30 din ki free key\n/website - key website ka link")
            elif text in ("/key1", "/key7", "/key30"):
                if not bot_on and not is_admin:
                    reply(chat_id, "Abhi key band hai, baad me try karo.")
                else:
                    days = int(text.replace("/key", ""))
                    keys_given += 1
                    reply(chat_id, "Tumhari free key:\n" + make_key(days))
            else:
                reply(chat_id, "Free key ke liye /key1, /key7 ya /key30 likho. Madad ke liye /help")
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
