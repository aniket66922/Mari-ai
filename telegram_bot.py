import os, json, time, urllib.request, urllib.parse, io, subprocess, sys
try:
    import edge_tts
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "edge-tts"])

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"

def call(method, payload):
    req = urllib.request.Request(f"{API}/{method}", data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def _voice_google(text):
    # Google ki free awaaz; lambe text ko tukdon mein baant kar jodo.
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
    # Google band ho toh Microsoft ki Hindi awaaz (Swara).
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
    # Pehle ladki ki naram Hindi awaaz (Swara), band ho toh Google wali.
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

BLOCKED_WORDS = ["nude", "naked", "sex", "porn", "xxx", "bikini", "underwear",
                 "nangi", "nanga", "kapde bina", "bina kapde"]

def make_image(prompt):
    # GitHub ke AI photo bot wale idea par: Pollinations ki free service.
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
           + "?width=768&height=768&nologo=true")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=90).read()
    if len(data) < 5000:
        raise Exception("photo khaali aayi")
    return data

def send_photo(chat_id, img_bytes, caption=""):
    boundary = "----GOALKINGX"
    body = b""
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode()
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode()
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"photo.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n".encode()
    body += img_bytes + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"{API}/sendPhoto", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

MENU = {"inline_keyboard": [
    [{"text": "🎙️ Voice Banao", "callback_data": "voice"},
     {"text": "🖼️ AI Photo Banao", "callback_data": "image"}],
    [{"text": "👑 GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}],
]}

HELP = ("👑 GOALKINGX Bot\n"
        "━━━━━━━━━━━━\n"
        "🎙️ /voice namaste doston - awaaz bana dunga\n"
        "🖼️ /image ek billi chashma pehni hui - AI photo bana dunga")

offset = 0
last_reply = {}
last_image = {}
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
                elif chat_id and data == "image":
                    call("sendMessage", {"chat_id": chat_id, "text": "🖼️ Aise likho: /image ek billi chashma pehni hui"})
                continue
            msg = u.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            if not chat_id:
                continue
            if time.time() - last_reply.get(chat_id, 0) <= 2:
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
            elif low.startswith("/image"):
                prompt = text[6:].replace("@GOALKING_BOT", "").strip()
                if not prompt:
                    call("sendMessage", {"chat_id": chat_id, "text": "Aise likho: /image ek billi chashma pehni hui"})
                elif any(w in prompt.lower() for w in BLOCKED_WORDS):
                    call("sendMessage", {"chat_id": chat_id, "text": "Aisi photo nahi bana sakta. Kuch aur likho."})
                elif time.time() - last_image.get(chat_id, 0) < 20:
                    call("sendMessage", {"chat_id": chat_id, "text": "Thoda ruko, agli photo 20 second baad banao."})
                else:
                    last_image[chat_id] = time.time()
                    call("sendMessage", {"chat_id": chat_id, "text": "🖼️ Photo ban rahi hai, ruko..."})
                    try:
                        send_photo(chat_id, make_image(prompt), "🖼️ 👑 GOALKINGX")
                    except Exception as e:
                        print("Image error:", e)
                        call("sendMessage", {"chat_id": chat_id, "text": "Photo nahi bani, 1 minute baad phir try karo."})
            elif low.startswith("/start") or low.startswith("/help"):
                call("sendMessage", {"chat_id": chat_id, "text": HELP, "reply_markup": MENU})
            elif (msg.get("chat") or {}).get("type") == "private":
                call("sendMessage", {"chat_id": chat_id, "text": HELP, "reply_markup": MENU})
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
