import os, urllib.parse, urllib.request, base64, sys, datetime, json
sid=os.environ["TWILIO_SID"]; token=os.environ["TWILIO_TOKEN"]
frm=os.environ["TWILIO_FROM"]; to=os.environ["MY_NUMBER"]
messages=[
 "Namaste Aniket. Subah ke chhah baj gaye hain. Uth jao. Aaj tum apne sapne ke ek kadam aur paas jaoge. Main Anaya bol rahi hoon.",
 "Namaste Aniket. Subah ke chhah baj gaye hain. Uth jao. Mehnat karne walo ko koi rok nahi sakta. Main Anaya bol rahi hoon.",
 "Namaste Aniket. Subah ke chhah baj gaye hain. Uth jao. Aaj ka din tumhara hai, bas shuruaat kar do. Main Anaya bol rahi hoon.",
 "Namaste Aniket. Subah ke chhah baj gaye hain. Uth jao. Chhoti jeet bhi jeet hoti hai, aaj ek jeet pakki karo. Main Anaya bol rahi hoon.",
 "Namaste Aniket. Subah ke chhah baj gaye hain. Uth jao. Tum kar sakte ho, bas rukna mat. Main Anaya bol rahi hoon.",
 "Namaste Aniket. Subah ke chhah baj gaye hain. Uth jao. Kal se behtar banna hi asli jeet hai. Main Anaya bol rahi hoon.",
 "Namaste Aniket. Subah ke chhah baj gaye hain. Uth jao. Apne liye utho, apne sapno ke liye utho. Main Anaya bol rahi hoon.",
]

# Aaj call pehle ja chuki ho to dusri call mat karo
try:
    q=urllib.parse.urlencode({"To":to,"From":frm,"PageSize":"20"})
    req0=urllib.request.Request(f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Calls.json?{q}")
    req0.add_header("Authorization","Basic "+base64.b64encode(f"{sid}:{token}".encode()).decode())
    with urllib.request.urlopen(req0,timeout=30) as r:
        calls=json.loads(r.read()).get("calls",[])
    ist=datetime.timezone(datetime.timedelta(hours=5,minutes=30))
    today=datetime.datetime.now(ist).date()
    for c in calls:
        try:
            d=datetime.datetime.strptime(c.get("date_created",""),"%a, %d %b %Y %H:%M:%S %z").astimezone(ist)
        except Exception:
            continue
        if d.date()==today and d.hour==6 and c.get("status") not in ("failed","busy","no-answer","canceled"):
            print("Aaj ki call pehle ja chuki hai, dusri nahi kar raha")
            sys.exit(0)
except SystemExit:
    raise
except Exception as e:
    print("Pehli call check nahi ho payi, call kar raha hu:",e)

msg=messages[datetime.date.today().toordinal()%len(messages)]
xml=f'<Response><Say language="hi-IN" voice="Polly.Aditi">{msg}</Say></Response>'
url_twiml='https://twimlets.com/echo?Twiml='+urllib.parse.quote(xml)
data=urllib.parse.urlencode({"To":to,"From":frm,"Url":url_twiml}).encode()
req=urllib.request.Request(f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Calls.json",data=data)
req.add_header("Authorization","Basic "+base64.b64encode(f"{sid}:{token}".encode()).decode())
try:
    with urllib.request.urlopen(req,timeout=30) as r:
        print("Call lag gayi, status",r.status)
except Exception as e:
    print("Call nahi lagi:",e); sys.exit(1)
