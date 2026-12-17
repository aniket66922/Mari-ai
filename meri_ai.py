# Meri AI - Aniket ki personal AI (pehla code)
# Ye chhota chatbot hai. Baad me isko asli AI service se jodenge.

def jawab(sawal):
    s = sawal.lower()
    if "hello" in s or "hi" in s or "namaste" in s:
        return "Hello Aniket! Main tumhari AI hoon."
    if "kaise ho" in s:
        return "Main thik hoon. Tum batao, kya karna hai?"
    if "time" in s or "samay" in s:
        from datetime import datetime
        return "Abhi time hai: " + datetime.now().strftime("%I:%M %p")
    if "bye" in s:
        return "Bye Aniket! Phir baat karenge."
    return "Samajh nahi aaya. Abhi main seekh rahi hoon."

if __name__ == "__main__":
    print("Meri AI shuru ho gayi. 'bye' likhne par band hogi.")
    while True:
        sawal = input("Tum: ")
        print("AI:", jawab(sawal))
        if "bye" in sawal.lower():
            break
