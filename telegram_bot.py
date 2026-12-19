import os, json, time, urllib.request, urllib.parse, io, subprocess, sys, tempfile
try:
    import edge_tts
    import speech_recognition
    import firebase_admin
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q",
                           "edge-tts", "SpeechRecognition", "firebase-admin"])

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"

def call(method, payload):
    req = urllib.request.Request(f"{API}/{method}", data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

# ---------- Likha hua -> awaaz ----------
def _voice_google(text):
    chunks, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > 180:
            chunks.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        chunks.append(cur)
    out = b""
    for chunk in chunks:
        url = ("https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=hi&q="
               + urllib.parse.quote(chunk))
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=30).read()
        if len(data) < 1000:
            raise Exception("voice khaali aayi")
        out += data
    return out

def _voice_edge(text):
    # Ladki ki naram Hindi awaaz (Swara).
    import asyncio
    import edge_tts
    async def run():
        comm = edge_tts.Communicate(text, "hi-IN-SwaraNeural")
        buf = io.BytesIO()
        async for part in comm.stream():
            if part["type"] == "audio":
                buf.write(part["data"])
        return buf.getvalue()
    data = asyncio.run(asyncio.wait_for(run(), timeout=25))
    if len(data) < 1000:
        raise Exception("voice khaali aayi")
    return data

def make_voice(text):
    try:
        return _voice_edge(text)
    except Exception as e:
        print("Edge voice fail, google try:", e)
        return _voice_google(text)

def send_audio(chat_id, mp3_bytes, caption=""):
    boundary = "----GOALKINGX"
    body = b""
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode()
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode()
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"title\"\r\n\r\nGOALKINGX Voice\r\n".encode()
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"audio\"; filename=\"voice.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n".encode()
    body += mp3_bytes + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"{API}/sendAudio", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

# ---------- Awaaz -> likha hua ----------
def voice_to_text(audio_bytes):
    import speech_recognition as sr
    tmp = tempfile.mkdtemp()
    src = tmp + "/voice.ogg"
    wav = tmp + "/voice.wav"
    open(src, "wb").write(audio_bytes)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src,
                    "-ar", "16000", "-ac", "1", wav],
                   check=True, timeout=60)
    r = sr.Recognizer()
    with sr.AudioFile(wav) as source:
        audio = r.record(source)
    return r.recognize_google(audio, language="hi-IN")

# ---------- Panel (Firebase) ----------
_db = None
def db():
    global _db
    if _db is None:
        import firebase_admin
        from firebase_admin import credentials, firestore
        cred = credentials.Certificate(json.loads(os.environ["FIREBASEKEY"]))
        firebase_admin.initialize_app(cred)
        _db = firestore.client()
    return _db

def find_by_telegram(tid):
    docs = db().collection("users").where("telegramId", "==", str(tid)).limit(1).get()
    return docs[0] if docs else None

def bot_link(chat_id, tid, code):
    docs = db().collection("users").where("botLinkCode", "==", code.upper()).limit(1).get()
    if not docs:
        return "Code galat hai. Panel ke My Balance page se naya code nikalo."
    doc = docs[0]
    doc.reference.update({"telegramId": str(tid)})
    return "✅ Account jud gaya, " + doc.to_dict().get("username", "") + "! Ab /key likho."

def bot_key(tid):
    import random, string
    from datetime import datetime, timedelta, timezone
    doc = find_by_telegram(tid)
    if not doc:
        return "Pehle account jodo. Panel ke My Balance page se code nikalo, phir bot mein /link CODE likho."
    u = doc.to_dict()
    if u.get("status") in ("blocked", "banned"):
        return "Tumhara account " + u["status"] + " hai."
    days = 30
    bal = u.get("balance", 50)
    if u.get("role") != "owner" and bal < days:
        return "Balance kam hai. Chahiye " + str(days) + ", hai " + str(bal) + ". Upar wale se balance mango."
    part = lambda: "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    key = "GKX-" + part() + "-" + part() + "-" + part() + "-" + part()
    exp = datetime.now(timezone.utc) + timedelta(days=days)
    upd = {"key": key, "keyDays": days, "keyBanned": False,
           "keyCreated": datetime.now(timezone.utc), "keyExpires": exp}
    if u.get("role") != "owner":
        upd["balance"] = bal - days
    doc.reference.update(upd)
    left = "Unlimited" if u.get("role") == "owner" else str(bal - days)
    return "🔑 Tumhari key:\n" + key + "\n\n30 din chalegi. Balance bacha: " + left + "\n\n👑 GOALKINGX"

def bot_balance(tid):
    doc = find_by_telegram(tid)
    if not doc:
        return "Pehle account jodo. Panel ke My Balance page se code nikalo, phir /link CODE likho."
    u = doc.to_dict()
    bal = "Unlimited" if u.get("role") == "owner" else str(u.get("balance", 50))
    return "💰 Balance: " + bal + "\nKey: " + (u.get("key") or "nahi bani")

MENU = {"inline_keyboard": [
    [{"text": "🎙️ Voice Banao", "callback_data": "voice"},
     {"text": "🎧 Voice se Text", "callback_data": "stt"}],
    [{"text": "🔑 Key Nikalo", "callback_data": "key"},
     {"text": "💰 Balance", "callback_data": "balance"}],
    [{"text": "👑 GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}],
]}

HELP = ("👑 GOALKINGX Bot\n"
        "━━━━━━━━━━━━\n"
        "🎙️ /voice namaste doston - awaaz bana dunga\n"
        "🎧 Voice message bhejo - likh kar dunga\n"
        "🔑 /key - panel wali key nikalo\n"
        "💰 /balance - balance dekho\n"
        "🤖 /link CODE - panel account jodo")

offset = 0
last_reply = {}
while True:
    try:
        req = urllib.request.Request(f"{API}/getUpdates?timeout=25&offset={offset}")
        with urllib.request.urlopen(req, timeout=35) as r:
            updates = json.loads(r.read()).get("result", [])
        for u in updates:
            offset = u["update_id"] + 1
            cb = u.get("callback_query") or {}
            if cb:
                chat_id = ((cb.get("message") or {}).get("chat") or {}).get("id")
                data = cb.get("data")
                try:
                    call("answerCallbackQuery", {"callback_query_id": cb["id"]})
                except Exception:
                    pass
                if chat_id and data == "voice":
                    call("sendMessage", {"chat_id": chat_id, "text": "🎙️ Aise likho: /voice namaste doston, kaise ho"})
                elif chat_id and data in ("key", "balance"):
                    tid = (cb.get("from") or {}).get("id")
                    try:
                        out = bot_key(tid) if data == "key" else bot_balance(tid)
                    except Exception as e:
                        print("Panel error:", e)
                        out = "Panel se jud nahi paya, thodi der baad try karo."
                    call("sendMessage", {"chat_id": chat_id, "text": out})
                elif chat_id and data == "stt":
                    call("sendMessage", {"chat_id": chat_id, "text": "🎧 Apna voice message bhejo, main likh kar dunga."})
                continue
            msg = u.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            if not chat_id:
                continue
            if time.time() - last_reply.get(chat_id, 0) <= 2:
                continue
            # Voice message -> text
            voice = msg.get("voice") or msg.get("audio") or {}
            if voice.get("file_id"):
                last_reply[chat_id] = time.time()
                if (voice.get("duration") or 0) > 120:
                    call("sendMessage", {"chat_id": chat_id, "text": "Voice chhoti bhejo, 2 minute tak."})
                    continue
                call("sendMessage", {"chat_id": chat_id, "text": "🎧 Sun raha hoon, ruko..."})
                try:
                    info = call("getFile", {"file_id": voice["file_id"]})
                    fpath = info["result"]["file_path"]
                    audio = urllib.request.urlopen(
                        f"https://api.telegram.org/file/bot{TOKEN}/{fpath}", timeout=60).read()
                    text_out = voice_to_text(audio)
                    call("sendMessage", {"chat_id": chat_id,
                        "text": "📝 " + text_out + "\n\n👑 GOALKINGX"})
                except Exception as e:
                    print("STT error:", e)
                    call("sendMessage", {"chat_id": chat_id,
                        "text": "Awaaz saaf nahi aayi, phir se bolo aur bhejo."})
                continue
            text = (msg.get("text") or "").strip()
            if not text:
                continue
            last_reply[chat_id] = time.time()
            low = text.lower().replace("@goalking_bot", "")
            if low.startswith("/voice"):
                voice_text = text[6:].replace("@GOALKING_BOT", "").strip()
                if not voice_text:
                    call("sendMessage", {"chat_id": chat_id, "text": "Aise likho: /voice namaste doston, kaise ho"})
                elif len(voice_text) > 300:
                    call("sendMessage", {"chat_id": chat_id, "text": "Thoda chhota likho, 300 akshar tak."})
                else:
                    try:
                        send_audio(chat_id, make_voice(voice_text), "🎙️ 👑 GOALKINGX")
                    except Exception as e:
                        print("Voice error:", e)
                        call("sendMessage", {"chat_id": chat_id, "text": "Awaaz nahi bani, 1 minute baad phir try karo."})
            elif low.startswith("/link"):
                code = text[5:].replace("@GOALKING_BOT", "").strip()
                tid = (msg.get("from") or {}).get("id")
                try:
                    out = bot_link(chat_id, tid, code) if code else "Aise likho: /link TUMHARA-CODE"
                except Exception as e:
                    print("Link error:", e)
                    out = "Panel se jud nahi paya, thodi der baad try karo."
                call("sendMessage", {"chat_id": chat_id, "text": out})
            elif low.startswith("/key") or low.startswith("/balance"):
                tid = (msg.get("from") or {}).get("id")
                try:
                    out = bot_key(tid) if low.startswith("/key") else bot_balance(tid)
                except Exception as e:
                    print("Panel error:", e)
                    out = "Panel se jud nahi paya, thodi der baad try karo."
                call("sendMessage", {"chat_id": chat_id, "text": out})
            elif low.startswith("/start") or low.startswith("/help"):
                call("sendMessage", {"chat_id": chat_id, "text": HELP, "reply_markup": MENU})
            elif (msg.get("chat") or {}).get("type") == "private":
                call("sendMessage", {"chat_id": chat_id, "text": HELP, "reply_markup": MENU})
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
