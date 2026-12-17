# GOALKING Telegram Bot + admin panel + bot se hi customize
# Token environment me rakho: BOT_TOKEN, code me kabhi mat likho.
import os, json, time, urllib.request

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "8972441131"))
API = f"https://api.telegram.org/bot{TOKEN}"

users = set()
links = {"website": "https://muse.ai/s/goalkingx-key-if6zqsg34xkxa/fxVlkIEiWQPqmnAwotpaL_-8HSusCCO3oDdTHhYIs5A"}
welcome = "Namaste! Main GOALKING bot hoon.\nOwner: Aniket (@GOALKINGX_OFC)"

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
            raw = (msg.get("text") or "").strip()
            text = raw.lower()
            chat_id = (msg.get("chat") or {}).get("id")
            user_id = (msg.get("from") or {}).get("id")
            if not chat_id:
                continue
            users.add(user_id)
            is_admin = user_id == ADMIN_ID
            parts = raw.split(maxsplit=2)
            cmd = parts[0].lower() if parts else ""

            if cmd == "/myid":
                reply(chat_id, f"Tumhari Telegram ID: {user_id}")
            elif cmd == "/admin":
                if is_admin:
                    reply(chat_id, "Admin Panel\n"
                                   f"Users: {len(users)}\n"
                                   f"Links: {len(links)}\n\n"
                                   "Bot se hi badlo:\n"
                                   "/addlink naam link - naya link jodo\n"
                                   "/dellink naam - link hatao\n"
                                   "/setwelcome message - welcome badlo\n"
                                   "/stats - hisaab")
                else:
                    reply(chat_id, "Ye sirf admin ke liye hai.")
            elif cmd == "/addlink" and is_admin:
                if len(parts) == 3:
                    links[parts[1].lower()] = parts[2]
                    reply(chat_id, f"Link jud gaya: /{parts[1].lower()}")
                else:
                    reply(chat_id, "Aise likho: /addlink instagram https://instagram.com/...")
            elif cmd == "/dellink" and is_admin:
                if len(parts) >= 2 and parts[1].lower() in links:
                    del links[parts[1].lower()]
                    reply(chat_id, "Link hat gaya.")
                else:
                    reply(chat_id, "Aise likho: /dellink instagram")
            elif cmd == "/setwelcome" and is_admin:
                if len(parts) >= 2:
                    welcome = raw.split(maxsplit=1)[1]
                    reply(chat_id, "Welcome message badal gaya.")
                else:
                    reply(chat_id, "Aise likho: /setwelcome Namaste doston!")
            elif cmd == "/stats" and is_admin:
                reply(chat_id, f"Users: {len(users)}\nLinks: {', '.join('/'+k for k in links)}")
            elif cmd in ("/start", "hi", "hello", "namaste"):
                menu = "\n".join(f"/{k}" for k in links)
                reply(chat_id, welcome + "\n\n" + menu + "\n/help - madad")
            elif cmd == "/help":
                reply(chat_id, "Madad ke liye owner se baat karo:\nAniket (@GOALKINGX_OFC)")
            elif cmd.startswith("/") and cmd[1:] in links:
                reply(chat_id, links[cmd[1:]])
            else:
                reply(chat_id, "Madad ke liye owner Aniket (@GOALKINGX_OFC) ko message karo, ya /help likho.")
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
