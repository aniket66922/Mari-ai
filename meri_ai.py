# Meri AI - dusra version
# Asli AI service se judti hai. Key environment me rakho, code me kabhi mat likho.
# Chalane se pehle:  export AI_API_KEY="tumhari-key"
# Phir:              python3 meri_ai.py

import os, json, urllib.request

API_KEY = os.environ.get("AI_API_KEY", "")

def asli_ai_jawab(sawal):
    """Free AI service (Gemini) se jawab lao."""
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + API_KEY
    data = json.dumps({
        "contents": [{"parts": [{"text": "Tum Aniket ki personal AI ho. Roman Hindi me chhota jawab do. Sawal: " + sawal}]}]
    }).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        jawab = json.loads(r.read())
    return jawab["candidates"][0]["content"]["parts"][0]["text"]

def jawab(sawal):
    if not API_KEY:
        return "Pehle AI_API_KEY set karo, tab main asli jawab dungi."
    try:
        return asli_ai_jawab(sawal)
    except Exception as e:
        return "AI se judne me dikkat aayi: " + str(e)

if __name__ == "__main__":
    print("Meri AI shuru. 'bye' likhne par band.")
    while True:
        sawal = input("Tum: ")
        print("AI:", jawab(sawal))
        if "bye" in sawal.lower():
            break
