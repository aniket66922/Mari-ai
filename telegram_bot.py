import os, json, time, urllib.request, urllib.parse, io, subprocess, sys, tempfile
try:
    import edge_tts
    import speech_recognition
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q",
                           "edge-tts", "SpeechRecognition"])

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

# ---------- Product compare ----------
SHOPS = {
    "phone": [("Amazon", "https://www.amazon.in/s?k={}"),
              ("Flipkart", "https://www.flipkart.com/search?q={}"),
              ("Croma", "https://www.croma.com/searchB?q={}%3Arelevance"),
              ("Reliance Digital", "https://www.reliancedigital.in/search?q={}")],
    "grocery": [("Blinkit", "https://blinkit.com/s/?q={}"),
                ("Zepto", "https://www.zeptonow.com/search?query={}"),
                ("BigBasket", "https://www.bigbasket.com/ps/?q={}"),
                ("Amazon", "https://www.amazon.in/s?k={}")],
    "kapde": [("Meesho", "https://www.meesho.com/search?q={}"),
              ("Myntra", "https://www.myntra.com/search?q={}"),
              ("Ajio", "https://www.ajio.com/search/?text={}"),
              ("Flipkart", "https://www.flipkart.com/search?q={}")],
}
CATEGORY_LABEL = {"phone": "📱 Phone", "grocery": "🛒 Grocery", "kapde": "👕 Kapde"}

def place_name(lat, lon):
    url = (f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}"
           "&format=json&zoom=10")
    req = urllib.request.Request(url, headers={"User-Agent": "GOALKINGX-Bot/1.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=20).read())
    addr = data.get("address") or {}
    city = (addr.get("city") or addr.get("town") or addr.get("county")
            or addr.get("state_district") or "")
    state = addr.get("state") or ""
    return ", ".join([x for x in [city, state] if x]) or "tumhari jagah"

MENU = {"inline_keyboard": [
    [{"text": "🎙️ Voice Banao", "callback_data": "voice"},
     {"text": "🎧 Voice se Text", "callback_data": "stt"}],
    [{"text": "📱 Phone Compare", "callback_data": "phone"},
     {"text": "🛒 Grocery Compare", "callback_data": "grocery"}],
    [{"text": "👕 Kapde Compare", "callback_data": "kapde"},
     {"text": "📍 Location Bhejo", "callback_data": "location"}],
    [{"text": "👑 GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}],
]}

HELP = ("👑 GOALKINGX Bot\n"
        "━━━━━━━━━━━━\n"
        "🎙️ /voice namaste doston - awaaz bana dunga\n"
        "🎧 Voice message bhejo - likh kar dunga\n"
        "📱 /phone iphone 15 - price compare\n"
        "🛒 /grocery atta 10kg - price compare\n"
        "👕 /kapde tshirt - price compare\n"
        "📍 Location bhejo, apne sheher se compare karo")

offset = 0
last_reply = {}
user_place = {}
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
                elif chat_id and data == "stt":
                    call("sendMessage", {"chat_id": chat_id, "text": "🎧 Apna voice message bhejo, main likh kar dunga."})
                elif chat_id and data in SHOPS:
                    example = {"phone": "/phone iphone 15", "grocery": "/grocery atta 10kg",
                               "kapde": "/kapde tshirt"}[data]
                    call("sendMessage", {"chat_id": chat_id,
                        "text": f"{CATEGORY_LABEL[data]} compare ke liye aise likho: {example}"})
                elif chat_id and data == "location":
                    call("sendMessage", {"chat_id": chat_id,
                        "text": "📍 Neeche wala button dabao, ek baar permission mangega.",
                        "reply_markup": {"keyboard": [[{"text": "📍 Meri Location Bhejo",
                                                         "request_location": True}]],
                                         "resize_keyboard": True,
                                         "one_time_keyboard": True}})
                continue
            msg = u.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            if not chat_id:
                continue
            if time.time() - last_reply.get(chat_id, 0) <= 2:
                continue
            # Location aayi toh sheher yaad kar lo
            loc = msg.get("location") or {}
            if loc.get("latitude") is not None:
                last_reply[chat_id] = time.time()
                user_id = (msg.get("from") or {}).get("id") or chat_id
                try:
                    place = place_name(loc["latitude"], loc["longitude"])
                except Exception as e:
                    print("Location error:", e)
                    place = "tumhari jagah"
                user_place[user_id] = place
                call("sendMessage", {"chat_id": chat_id,
                    "text": f"📍 Mil gayi! Tum {place} se ho. Ab product compare karo.",
                    "reply_markup": {"remove_keyboard": True}})
                call("sendMessage", {"chat_id": chat_id, "text": HELP, "reply_markup": MENU})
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
            elif low.split("@")[0].split()[0] in ("/phone", "/grocery", "/kapde") if low.split() else False:
                category = low.split("@")[0].split()[0][1:]
                product = text.split(None, 1)[1].replace("@GOALKING_BOT", "").strip() \
                    if len(text.split(None, 1)) > 1 else ""
                if not product:
                    example = {"phone": "/phone iphone 15", "grocery": "/grocery atta 10kg",
                               "kapde": "/kapde tshirt"}[category]
                    call("sendMessage", {"chat_id": chat_id, "text": f"Aise likho: {example}"})
                else:
                    user_id = (msg.get("from") or {}).get("id") or chat_id
                    place = user_place.get(user_id)
                    where = f" ({place} se)" if place else ""
                    buttons = [[{"text": "🛍️ " + name,
                                  "url": url.format(urllib.parse.quote(product))}]
                               for name, url in SHOPS[category]]
                    buttons.append([{"text": "👑 GOALKINGX_OFC",
                                     "url": "https://t.me/GOALKINGX_OFC"}])
                    call("sendMessage", {"chat_id": chat_id,
                        "text": f"{CATEGORY_LABEL[category]} '{product}' ka price compare karo{where}.\n"
                                "Har dukaan ka button dabakar price dekho, jo sasta ho wahi lo:",
                        "reply_markup": {"inline_keyboard": buttons}})
            elif low.startswith("/start") or low.startswith("/help"):
                call("sendMessage", {"chat_id": chat_id, "text": HELP, "reply_markup": MENU})
            elif (msg.get("chat") or {}).get("type") == "private":
                call("sendMessage", {"chat_id": chat_id, "text": HELP, "reply_markup": MENU})
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
