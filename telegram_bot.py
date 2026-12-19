import os, json, time, urllib.request, urllib.parse, re, random, io, subprocess, sys
try:
    import PIL
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "Pillow", "qrcode[pil]", "edge-tts"])
try:
    import yt_dlp
    import yt_dlp_ejs  # YouTube ke JS challenge ke liye chahiye
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "-U", "yt-dlp[default]"])
    import yt_dlp

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"

def call(method, payload):
    req = urllib.request.Request(f"{API}/{method}", data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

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

def edit_photo(img_bytes, style):
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    im = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    if style == "blur":
        # background blur jaisa effect: poori photo halki blur, beech saaf
        blurred = im.filter(ImageFilter.GaussianBlur(12))
        w, h = im.size
        mask = Image.new("L", (w, h), 0)
        from PIL import ImageDraw
        d = ImageDraw.Draw(mask)
        d.ellipse([w*0.18, h*0.05, w*0.82, h*0.95], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(40))
        im = Image.composite(im, blurred, mask)
    elif style == "bw":
        im = ImageOps.grayscale(im).convert("RGB")
        im = ImageEnhance.Contrast(im).enhance(1.2)
    elif style == "warm":
        im = ImageEnhance.Color(im).enhance(1.35)
        im = ImageEnhance.Brightness(im).enhance(1.08)
        im = ImageEnhance.Contrast(im).enhance(1.12)
    else:  # auto
        im = ImageOps.autocontrast(im, cutoff=1)
        im = ImageEnhance.Color(im).enhance(1.25)
        im = ImageEnhance.Brightness(im).enhance(1.06)
        im = ImageEnhance.Sharpness(im).enhance(1.6)
    out = io.BytesIO()
    im.save(out, "JPEG", quality=92)
    return out.getvalue()


def send_video(chat_id, path, caption=""):
    boundary = "----GOALKINGX"
    data = open(path, "rb").read()
    body = b""
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode()
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode()
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"video.mp4\"\r\nContent-Type: video/mp4\r\n\r\n".encode()
    body += data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"{API}/sendVideo", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())

def download_link(url):
    if "instagram.com" in url:
        try:
            return instagram_download(url)
        except Exception as e:
            print("IG direct fail, yt-dlp try:", e)
    import tempfile, glob, shutil
    # YouTube ab JS runtime maangta hai; runner par node hota hai, deno nahi.
    # Default sirf deno on hota hai, isliye node alag se on karna padta hai.
    runtimes = {}
    if shutil.which("node"):
        runtimes["node"] = {}
    if shutil.which("deno"):
        runtimes["deno"] = {}
    last_error = None
    # Ek client block ho toh dusra try karo, ek saath sab nahi.
    for clients in (["android"], ["ios"], ["tv"], ["mweb"], ["web"], None):
        tmp = tempfile.mkdtemp()
        opts = {"outtmpl": tmp + "/%(id)s.%(ext)s",
                "format": "mp4[height<=720]/best[height<=720]/best",
                "max_filesize": 45*1024*1024, "quiet": True, "no_warnings": True,
                "socket_timeout": 30, "retries": 2,
                "remote_components": ["ejs:github"]}
        if runtimes:
            opts["js_runtimes"] = runtimes
        if clients:
            opts["extractor_args"] = {"youtube": {"player_client": clients}}
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                path = ydl.prepare_filename(info)
            if not os.path.exists(path):
                files = [f for f in glob.glob(tmp + "/*") if not f.endswith(".part")]
                path = files[0] if files else None
            if path and os.path.getsize(path) > 0:
                return path, (info.get("title") or "Video")[:80]
            last_error = Exception("download khaali aaya")
        except Exception as e:
            last_error = e
            print("Download try fail", clients, ":", str(e)[:200])
    raise last_error or Exception("download fail")


def instagram_download(url):
    import tempfile
    m = re.search(r"instagram\.com/(?:reel|p|tv)/([A-Za-z0-9_-]+)", url)
    if not m:
        raise Exception("bad link")
    code = m.group(1)
    headers = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15"}
    for page in [f"https://www.instagram.com/reel/{code}/embed/captioned/",
                 f"https://www.instagram.com/p/{code}/embed/captioned/"]:
        try:
            req = urllib.request.Request(page, headers=headers)
            html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
            vids = re.findall(r'"video_url":"([^"]+)"', html) + re.findall(r'<video[^>]+src="([^"]+)"', html)
            if vids:
                vurl = vids[0].replace("\\u0026", "&").replace("\\/", "/")
                tmp = tempfile.mkdtemp()
                path = tmp + "/video.mp4"
                req2 = urllib.request.Request(vurl, headers=headers)
                data = urllib.request.urlopen(req2, timeout=60).read()
                open(path, "wb").write(data)
                return path, "Instagram Reel"
        except Exception as e:
            print("IG fallback:", e)
    raise Exception("instagram blocked")


def make_qr(text):
    import qrcode
    img = qrcode.make(text)
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()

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
    data = asyncio.run(run())
    if len(data) < 1000:
        raise Exception("voice khaali aayi")
    return data

def make_voice(text):
    try:
        return _voice_google(text)
    except Exception as e:
        print("Google voice fail, edge try:", e)
        return _voice_edge(text)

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

def search_song(query):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query + " song")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    ids = re.findall(r'"videoId":"([A-Za-z0-9_-]{11})"', html)
    titles = re.findall(r'"title":\{"runs":\[\{"text":"([^"]+)"', html)
    results, seen = [], set()
    for i, vid in enumerate(ids):
        if vid in seen: continue
        seen.add(vid)
        results.append((vid, titles[i] if i < len(titles) else "Gaana"))
        if len(results) >= 5: break
    return results

JOKES = [
    "Teacher: Homework kyu nahi kiya? Student: Sir, light chali gayi thi. Teacher: Toh mombatti jala lete. Student: Sir, machis mandir mein thi. Teacher: Toh le aate. Student: Sir, nahaya nahi tha. Teacher: Kyu? Student: Sir, paani nahi tha. Teacher: Kyu? Student: Sir, motor nahi chali. Teacher: Kyu? Student: Sir, bola na light chali gayi thi! 😂",
    "Pappu doctor ke paas gaya: Doctor sahab, mujhe bhoolne ki bimari hai. Doctor: Kab se hai? Pappu: Kya kab se hai? 😂",
    "Biwi: Suno ji, doctor ne mujhe aaram ke liye Switzerland ya Paris jaane ko kaha hai, hum kahan jayenge? Pati: Dusre doctor ke paas! 😂",
]


MENU = {"inline_keyboard": [
    [{"text": "🔗 Video Download", "callback_data": "dl"},
     {"text": "📸 Photo Edit", "callback_data": "photo"}],
    [{"text": "🎵 Gaana Dhundho", "callback_data": "song"},
     {"text": "🔳 QR Code Banao", "callback_data": "qr"}],
    [{"text": "🎙️ Voice Banao", "callback_data": "voice"},
     {"text": "😂 Joke", "callback_data": "joke"}],
    [{"text": "👑 GOALKINGX_OFC", "url": "https://t.me/GOALKINGX_OFC"}],
]}

HELP = ("👑 GOALKINGX Bot\n"
        "━━━━━━━━━━━━\n"
        "📸 Photo bhejo, main edit karke dunga!\n"
        "Photo ke saath likh sakte ho:\n"
        "blur - background blur\n"
        "bw - kaala safed\n"
        "warm - rang gehra\n\n"
        "🔗 Video ka link bhejo, download karke dunga\n"
        "🎵 /play gaane ka naam\n"
        "🎙️ /voice jo bolna hai - awaaz bana dunga\n"
        "😂 /joke - joke suno\n"
        "ℹ️ /help - madad")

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
                if chat_id and data == "dl":
                    call("sendMessage", {"chat_id": chat_id, "text": "🔗 YouTube, Instagram ya Facebook ka video link bhejo, download karke dunga."})
                elif chat_id and data == "photo":
                    call("sendMessage", {"chat_id": chat_id, "text": "📸 Photo bhejo, edit karke dunga. Saath mein blur, bw ya warm likh sakte ho."})
                elif chat_id and data == "song":
                    call("sendMessage", {"chat_id": chat_id, "text": "🎵 Aise likho: /play tum hi ho"})
                elif chat_id and data == "qr":
                    call("sendMessage", {"chat_id": chat_id, "text": "🔳 Aise likho: /qr tumhara naam ya number ya link"})
                elif chat_id and data == "voice":
                    call("sendMessage", {"chat_id": chat_id, "text": "🎙️ Aise likho: /voice namaste doston, kaise ho"})
                elif chat_id and data == "joke":
                    call("sendMessage", {"chat_id": chat_id, "text": random.choice(JOKES), "reply_markup": MENU})
                continue
            msg = u.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            if not chat_id:
                continue
            if time.time() - last_reply.get(chat_id, 0) <= 2:
                continue
            # Photo edit
            photos = msg.get("photo") or []
            if photos:
                last_reply[chat_id] = time.time()
                caption = (msg.get("caption") or "").strip().lower()
                style = "auto"
                for s in ["blur", "bw", "warm"]:
                    if s in caption: style = s
                try:
                    file_id = photos[-1]["file_id"]
                    info = call("getFile", {"file_id": file_id})
                    fpath = info["result"]["file_path"]
                    img = urllib.request.urlopen(
                        f"https://api.telegram.org/file/bot{TOKEN}/{fpath}", timeout=30).read()
                    edited = edit_photo(img, style)
                    send_photo(chat_id, edited, "✨ Edit ho gayi! 👑 GOALKINGX")
                except Exception as e:
                    print("Photo error:", e)
                    call("sendMessage", {"chat_id": chat_id, "text": "Photo edit nahi ho payi, phir se bhejo."})
                continue
            text = (msg.get("text") or "").strip()
            if not text:
                continue
            last_reply[chat_id] = time.time()
            low = text.lower().replace("@goalking_bot", "")
            if low.startswith("http://") or low.startswith("https://"):
                call("sendMessage", {"chat_id": chat_id, "text": "⏳ Download ho raha hai, ruko..."})
                try:
                    path, title = download_link(text.split()[0])
                    if path and os.path.getsize(path) < 49*1024*1024:
                        send_video(chat_id, path, "✅ " + title + "\n👑 GOALKINGX")
                    else:
                        call("sendMessage", {"chat_id": chat_id, "text": "Video bahut badi hai, chhoti video ka link bhejo."})
                except Exception as e:
                    print("Download error:", e)
                    call("sendMessage", {"chat_id": chat_id, "text": "Download nahi ho paya. Link sahi hai toh 1 minute baad phir bhejo."})
            elif low.startswith("/play"):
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
            elif low.startswith("/qr"):
                qr_text = text[3:].replace("@GOALKING_BOT", "").strip()
                if not qr_text:
                    call("sendMessage", {"chat_id": chat_id, "text": "Aise likho: /qr tumhara naam"})
                else:
                    try:
                        send_photo(chat_id, make_qr(qr_text), "🔳 QR Code taiyaar! 👑 GOALKINGX")
                    except Exception as e:
                        print("QR error:", e)
                        call("sendMessage", {"chat_id": chat_id, "text": "QR nahi bana, phir try karo."})
            elif low.startswith("/voice"):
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
            elif low.startswith("/joke"):
                call("sendMessage", {"chat_id": chat_id, "text": random.choice(JOKES)})
            elif low.startswith("/start") or low.startswith("/help"):
                call("sendMessage", {"chat_id": chat_id, "text": HELP, "reply_markup": MENU})
            elif (msg.get("chat") or {}).get("type") == "private":
                call("sendMessage", {"chat_id": chat_id, "text": HELP, "reply_markup": MENU})
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
