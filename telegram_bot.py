# GOALKING Telegram Bot
import os, json, time, urllib.request, base64

TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "8972441131"))
API = f"https://api.telegram.org/bot{TOKEN}"

content = {"phone": "Abhi kuch nahi hai.", "pc": "Abhi kuch nahi hai."}
stock = {"phone": 0, "pc": 0}
waiting = {}
all_users = set()

# Data GitHub repo me save/load - restart par reset na ho
GH_TOKEN = os.environ.get("GITHUB_TOKEN", "")
DATA_URL = "https://api.github.com/repos/aniket66922/Mari-ai/contents/bot_data.json"
data_sha = None

def load_data():
    global data_sha, content, stock
    if not GH_TOKEN:
        return
    try:
        req = urllib.request.Request(DATA_URL, headers={"Authorization": f"Bearer {GH_TOKEN}", "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read())
        data_sha = d["sha"]
        saved = json.loads(base64.b64decode(d["content"]).decode())
        content.update(saved.get("content", {}))
        stock.update(saved.get("stock", {}))
    except Exception as e:
        print("load_data:", e)

def save_data():
    global data_sha
    if not GH_TOKEN:
        return
    try:
        body = {"message": "Bot data save", "content": base64.b64encode(json.dumps({"content": content, "stock": stock}).encode()).decode()}
        if data_sha:
            body["sha"] = data_sha
        req = urllib.request.Request(DATA_URL, data=json.dumps(body).encode(), method="PUT",
            headers={"Authorization": f"Bearer {GH_TOKEN}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data_sha = json.loads(r.read())["content"]["sha"]
    except Exception as e:
        print("save_data:", e)

load_data()

def call(method, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(f"{API}/{method}", data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=35) as r:
        return json.loads(r.read())

def send(chat_id, text, kb=None):
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML",
               "disable_web_page_preview": True}
    if kb:
        payload["reply_markup"] = {"inline_keyboard": kb}
    call("sendMessage", payload)

def main_menu(chat_id):
    call("sendMessage", {
        "chat_id": chat_id,
        "text": "👋 Namaste!\n━━━━━━━━━━━━\n⚡ Generate dabao aur shuru karo",
        "reply_markup": {"inline_keyboard": [
            [{"text": "⚡ Generate", "callback_data": "generate"}],
            [{"text": "👑 GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}]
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
                        return {"text": name, "callback_data": key}
                    call("sendMessage", {
                        "chat_id": chat_id,
                        "text": f"📱💻 Select karo: Phone ya PC?\n━━━━━━━━━━━━\n📦 Stock - Phone: {stock['phone']} | PC: {stock['pc']}",
                        "reply_markup": {"inline_keyboard": [[
                            btn("📱 Phone", "phone"),
                            btn("💻 PC", "pc")
                        ], [
                            {"text": "⬅️ Back", "callback_data": "back"}
                        ]]}
                    })
                elif data in ("phone", "pc"):
                    if stock[data] <= 0:
                        call("sendMessage", {
                            "chat_id": chat_id,
                            "text": "😔 Stock khatam hai, baad me try karo.",
                            "reply_markup": {"inline_keyboard": [[
                                {"text": "⬅️ Back", "callback_data": "back"}
                            ]]}
                        })
                    else:
                        stock[data] -= 1
                        save_data()
                        save_data()
                        v = content[data].strip()
                        kb = [[{"text": "⬅️ Back", "callback_data": "back"}]]
                        if v.startswith("http://") or v.startswith("https://"):
                            kb.insert(0, [{"text": "🔗 Open", "url": v}])
                            text = f"Stock bacha: {stock[data]}"
                        else:
                            text = v + f"\nStock bacha: {stock[data]}"
                        call("sendMessage", {
                            "chat_id": chat_id,
                            "text": text,
                            "reply_markup": {"inline_keyboard": kb}
                        })
                elif data == "back":
                    main_menu(chat_id)
                elif data == "broadcast":
                    waiting[cq["from"]["id"]] = "broadcast"
                    call("sendMessage", {"chat_id": chat_id, "text": "Jo message sabko bhejna hai, wo likh kar bhejo."})
                elif data in ("add_phone", "add_pc"):
                    waiting[cq["from"]["id"]] = data
                    call("sendMessage", {"chat_id": chat_id, "text": "Link bhejo, stock apne aap badh jayega."})
                continue
            msg = u.get("message") or {}
            if (msg.get("from") or {}).get("id"):
                all_users.add(msg["from"]["id"])
            chat_id = (msg.get("chat") or {}).get("id")
            user_id = (msg.get("from") or {}).get("id")
            raw = (msg.get("text") or "").strip()
            if not chat_id:
                continue
            if user_id == ADMIN_ID and waiting.get(user_id) == "broadcast" and raw:
                del waiting[user_id]
                sent = 0
                for uid in list(all_users):
                    try:
                        call("sendMessage", {"chat_id": uid, "text": raw})
                        sent += 1
                    except Exception:
                        pass
                call("sendMessage", {"chat_id": chat_id, "text": f"Message {sent} logo ko gaya."})
                continue
            if user_id == ADMIN_ID and waiting.get(user_id) and raw:
                key = "phone" if waiting[user_id] == "add_phone" else "pc"
                content[key] = raw
                save_data()
                stock[key] += 1
                save_data()
                del waiting[user_id]
                call("sendMessage", {"chat_id": chat_id, "text": f"Jud gaya. Stock - Phone: {stock['phone']} | PC: {stock['pc']}"})
                continue
            if user_id == ADMIN_ID and msg.get("document"):
                try:
                    fid = msg["document"]["file_id"]
                    info = call("getFile", {"file_id": fid})
                    path = info["result"]["file_path"]
                    with urllib.request.urlopen(f"https://api.telegram.org/file/bot{TOKEN}/{path}", timeout=30) as r:
                        text_file = r.read().decode("utf-8", "ignore")
                    import re
                    found = {"phone": [], "pc": []}
                    section = None
                    for line in text_file.splitlines():
                        low = line.lower()
                        if "mobile" in low or "phone" in low:
                            section = "phone"
                        elif "pc" in low or "computer" in low or "desktop" in low:
                            section = "pc"
                        links = re.findall(r"https?://\S+", line)
                        if links and section:
                            found[section].extend(links)
                    for k in ("phone", "pc"):
                        if found[k]:
                            content[k] = found[k][0]
                            save_data()
                            stock[k] += len(found[k])
                            save_data()
                    call("sendMessage", {"chat_id": chat_id, "text":
                        f"File padh li. Phone links: {len(found['phone'])}, PC links: {len(found['pc'])}\n"
                        f"Stock - Phone: {stock['phone']} | PC: {stock['pc']}"})
                except Exception as e:
                    call("sendMessage", {"chat_id": chat_id, "text": "File padh nahi paya, .txt file bhejo."})
                continue
            if user_id == ADMIN_ID and raw.lower().startswith("/addphone "):
                content["phone"] = raw.split(maxsplit=1)[1]
                save_data()
                call("sendMessage", {"chat_id": chat_id, "text": "Phone wala dal gaya."})
            elif user_id == ADMIN_ID and raw.lower().startswith("/addpc "):
                content["pc"] = raw.split(maxsplit=1)[1]
                save_data()
                call("sendMessage", {"chat_id": chat_id, "text": "PC wala dal gaya."})
            elif user_id == ADMIN_ID and raw.lower().startswith("/addstock "):
                p = raw.split()
                if len(p) == 3 and p[1].lower() in stock and p[2].isdigit():
                    stock[p[1].lower()] += int(p[2])
                    save_data()
                    call("sendMessage", {"chat_id": chat_id, "text": f"Stock jud gaya. Phone: {stock['phone']} | PC: {stock['pc']}"})
                elif len(p) >= 3 and p[1].lower() in stock:
                    content[p[1].lower()] = raw.split(maxsplit=2)[2]
                    save_data()
                    stock[p[1].lower()] += 1
                    save_data()
                    call("sendMessage", {"chat_id": chat_id, "text": f"Link jud gaya, stock badh gaya. Phone: {stock['phone']} | PC: {stock['pc']}"})
                else:
                    call("sendMessage", {"chat_id": chat_id, "text": "Aise likho: /addstock phone 100 ya /addstock phone link"})
            elif user_id == ADMIN_ID and raw.lower().startswith("/removestock"):
                p2 = raw.split()
                if len(p2) == 3 and p2[1].lower() in stock and p2[2].isdigit():
                    stock[p2[1].lower()] = max(0, stock[p2[1].lower()] - int(p2[2]))
                    save_data()
                elif len(p2) == 2 and p2[1].lower() in stock:
                    stock[p2[1].lower()] = 0
                    save_data()
                call("sendMessage", {"chat_id": chat_id, "text": f"Stock - Phone: {stock['phone']} | PC: {stock['pc']}"})
            elif user_id == ADMIN_ID and raw.lower() == "/admin":
                call("sendMessage", {"chat_id": chat_id, "text": "Admin Panel",
                    "reply_markup": {"inline_keyboard": [[
                        {"text": "Add Phone", "callback_data": "add_phone"},
                        {"text": "Add PC", "callback_data": "add_pc"}
                    ], [
                        {"text": "Sabko Message", "callback_data": "broadcast"}
                    ]]}})
            else:
                main_menu(chat_id)
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
# save setup chalu
