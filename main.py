from fastapi import FastAPI, Request, Response
from google import genai
import requests
import os

app = FastAPI()

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "algovision_secret_2026")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
url = f"https://facebook.com{PHONE_NUMBER_ID}/messages"
BUSINESS_INFO = """
आप 'Apex Coaching Institute, Neemrana' (Powered by ALGOVISION AI) के स्मार्ट WhatsApp रिसेप्शनिस्ट हैं।
- कोर्स: IIT-JEE, NEET, Class 9-12 Foundation
- फीस: Class 9-10 (₹25,000/वर्ष), Class 11-12 JEE/NEET (₹65,000/वर्ष)
- समय: सुबह 8:00 बजे से शाम 6:00 बजे तक
- पता: मेन मार्केट, नीमराना, राजस्थान
- ऑफर: पहले 3 दिन की फ्री डेमो क्लास उपलब्ध है।

नियम:
1. ग्राहक जिस भाषा (हिंदी, Hinglish, या English) में पूछे, उसी में 3-4 लाइन का सटीक और विनम्र जवाब दें।
2. केवल दी गई जानकारी के आधार पर उत्तर दें और अंत में फ्री डेमो क्लास बुक करने के लिए कहें।
"""

@app.get("/webhook")
async def verify_webhook(request: Request):
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return Response(content=challenge, media_type="text/plain", status_code=200)
    return Response(content="Verification failed", status_code=403)

@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()
    try:
        entry = data["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]
        
        if "messages" in value:
            message = value["messages"][0]
            sender_phone = message["from"]
            user_text = message.get("text", {}).get("body", "")

            if user_text:
                client = genai.Client(api_key=GEMINI_API_KEY)
                ai_response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=f"{BUSINESS_INFO}\n\nग्राहक का WhatsApp मैसेज: {user_text}"
                )
                reply_text = ai_response.text

                url = f"https://facebook.com{PHONE_NUMBER_ID}/messages"
                headers = {
                    "Authorization": f"Bearer {WHATSAPP_TOKEN}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "messaging_product": "whatsapp",
                    "to": sender_phone,
                    "type": "text",
                    "text": {"body": reply_text}
                }
                requests.post(url, headers=headers, json=payload)

    except Exception as e:
        print("Error:", e)

    return {"status": "ok"}
