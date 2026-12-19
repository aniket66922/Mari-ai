import os, json, time, urllib.request, urllib.parse, re, random

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"

def call(method, payload):
    req = urllib.request.Request(f"{API}/{method}", data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def search_song(query):
    # YouTube search page se pehla video nikalo
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query + " song")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    ids = re.findall(r'"videoId":"([A-Za-z0-9_-]{11})"', html)
    titles = re.findall(r'"title":\{"runs":\[\{"text":"([^"]+)"', html)
    results = []
    seen = set()
    for i, vid in enumerate(ids):
        if vid in seen: continue
        seen.add(vid)
        title = titles[i] if i < len(titles) else "Gaana"
        results.append((vid, title))
        if len(results) >= 5: break
    return results

JOKES = [
    "Teacher: Homework kyu nahi kiya? Student: Sir, light chali gayi thi. Teacher: Toh mombatti jala lete. Student: Sir, machis mandir mein thi. Teacher: Toh le aate. Student: Sir, nahaya nahi tha. Teacher: Kyu? Student: Sir, paani nahi tha. Teacher: Kyu? Student: Sir, motor nahi chali. Teacher: Kyu? Student: Sir, bola na light chali gayi thi! 😂",
    "Pappu doctor ke paas gaya: Doctor sahab, mujhe bhoolne ki bimari hai. Doctor: Kab se hai? Pappu: Kya kab se hai? 😂",
    "Biwi: Suno ji, doctor ne mujhe aaram ke liye Switzerland ya Paris jaane ko kaha hai, hum kahan jayenge? Pati: Dusre doctor ke paas! 😂",
]

HELP = ("🎵 GOALKINGX Music Bot\n"
        "━━━━━━━━━━━━\n"
        "Gaana dhundhne ke liye likho:\n"
        "/play gaane ka naam\n\n"
        "Example: /play tum hi ho\n\n"
        "Aur commands:\n"
        "/joke - Joke suno\n"
        "/help - Madad")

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
            text = (msg.get("text") or "").strip()
            if not chat_id or not text:
                continue
            if time.time() - last_reply.get(chat_id, 0) <= 2:
                continue
            last_reply[chat_id] = time.time()
            low = text.lower()
            # group mein /play@GOALKING_BOT bhi chale
            low_clean = low.replace("@goalking_bot", "")
            if low_clean.startswith("/play"):
                query = text[5:].replace("@GOALKING_BOT", "").strip()
                if not query:
                    call("sendMessage", {"chat_id": chat_id, "text": "Gaane ka naam likho, jaise: /play tum hi ho"})
                    continue
                try:
                    results = search_song(query)
                except Exception:
                    results = []
                if not results:
                    call("sendMessage", {"chat_id": chat_id, "text": "Gaana nahi mila, dusra naam try karo."})
                    continue
                buttons = [[{"text": "▶️ " + t[:45], "url": f"https://www.youtube.com/watch?v={v}"}] for v, t in results]
                buttons.append([{"text": "👑 GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}])
                call("sendMessage", {"chat_id": chat_id,
                    "text": f"🎵 '{query}' ke gaane mile, dabakar suno:",
                    "reply_markup": {"inline_keyboard": buttons}})
            elif low_clean.startswith("/joke"):
                call("sendMessage", {"chat_id": chat_id, "text": random.choice(JOKES)})
            elif low_clean.startswith("/start") or low_clean.startswith("/help"):
                call("sendMessage", {"chat_id": chat_id, "text": HELP,
                    "reply_markup": {"inline_keyboard": [[
                        {"text": "👑 GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}
                    ]]}})
            elif (msg.get("chat") or {}).get("type") == "private":
                call("sendMessage", {"chat_id": chat_id, "text": HELP})
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
