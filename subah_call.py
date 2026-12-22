import os, urllib.parse, urllib.request, base64, sys, datetime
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
