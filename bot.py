import os, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests, telebot

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()
bot = telebot.TeleBot(BOT_TOKEN)
SKIP = ("tts", "audio", "image", "imagen", "veo", "embedding", "aqa")

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def log_message(self, *a): pass

def start_health():
    p = int(os.environ.get("PORT", "10000"))
    threading.Thread(target=HTTPServer(("0.0.0.0", p), H).serve_forever, daemon=True).start()

def draft_tamil(topic):
    hdr = {"x-goog-api-key": GEMINI_API_KEY, "Content-Type": "application/json"}
    r = requests.get("https://generativelanguage.googleapis.com/v1beta/models", headers={"x-goog-api-key": GEMINI_API_KEY}, timeout=20)
    if not r.ok: raise RuntimeError(f"ListModels {r.status_code}: {r.text[:250]}")
    models = [
        m.get("name", "").replace("models/", "", 1)
        for m in r.json().get("models", [])
        if "generateContent" in m.get("supportedGenerationMethods", [])
        and not any(t in m.get("name", "").lower() for t in SKIP)
    ]
    models.sort(key=lambda n: (0 if "flash-lite" in n else 1 if "2.0-flash" in n else 2 if "2.5-flash" in n else 3 if "flash" in n else 4, n))
    payload = {"contents": [{"parts": [{"text": f"Kadhaiyin Kadhai casual Tamil script assistant. No pause hook. Topic: {topic}\nReturn: 1) 1-line Hook 2) 45-60s Tamil Script 3) 3 Titles 4) Fact-check note"}]}]}
    err = None
    for m in models[:8]:
        for i in range(2):
            res = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers=hdr, json=payload, timeout=30)
            if res.status_code in (400, 404): err = f"{res.status_code} {m}"; break
            if res.status_code in (429, 503): err = f"{res.status_code} {m}"; time.sleep(2); continue
            if not res.ok: raise RuntimeError(f"{res.status_code} {m}: {res.text[:250]}")
            parts = res.json().get("candidates", [{}])[0].get("content", {}).get("parts", [])
            txt = "\n".join(p.get("text", "") for p in parts if p.get("text"))
            if txt: return txt
            err = f"empty {m}"; break
    raise RuntimeError(f"No model ({err})")

@bot.message_handler(commands=["start"])
def on_start(msg): bot.reply_to(msg, "Ready! /draft <topic>")

@bot.message_handler(commands=["draft"])
def on_draft(msg):
    t = msg.text.replace("/draft", "", 1).strip()
    if not t: bot.reply_to(msg, "Usage: /draft <topic>"); return
    bot.send_chat_action(msg.chat.id, "typing")
    try: bot.reply_to(msg, draft_tamil(t)[:4000])
    except Exception as e: bot.reply_to(msg, f"Error: {e}")

if __name__ == "__main__":
    start_health()
    bot.remove_webhook()
    while True:
        try: bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception as e: time.sleep(15 if "409" in str(e) else 5)
