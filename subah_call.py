import os, urllib.parse, urllib.request, base64, sys
sid=os.environ["TWILIO_SID"]; token=os.environ["TWILIO_TOKEN"]
frm=os.environ["TWILIO_FROM"]; to=os.environ["MY_NUMBER"]
xml='<Response><Say language="hi-IN" voice="Polly.Aditi">Namaste Aniket. Subah ke chhah baj gaye hain. Uth jao. Main Anaya bol rahi hoon.</Say></Response>'
url_twiml='https://twimlets.com/echo?Twiml='+urllib.parse.quote(xml)
data=urllib.parse.urlencode({"To":to,"From":frm,"Url":url_twiml}).encode()
req=urllib.request.Request(f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Calls.json",data=data)
req.add_header("Authorization","Basic "+base64.b64encode(f"{sid}:{token}".encode()).decode())
try:
    with urllib.request.urlopen(req,timeout=30) as r:
        print("Call lag gayi, status",r.status)
except Exception as e:
    print("Call nahi lagi:",e); sys.exit(1)
