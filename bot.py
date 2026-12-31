import os
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests
import telebot

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()

bot = telebot.TeleBot(BOT_TOKEN)


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        pass


def start_health_server():
    port = int(os.environ.get("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


def list_gemini_models():
    url = "https://generativelanguage.googleapis.com/v1beta/models"
    headers = {"x-goog-api-key": GEMINI_API_KEY}
    res = requests.get(url, headers=headers, timeout=20)
    if not res.ok:
        raise RuntimeError(f"ListModels {res.status_code}: {res.text[:300]}")
    models = []
    for m in res.json().get("models", []):
        if "generateContent" in m.get("supportedGenerationMethods", []):
            name = m.get("name", "").replace("models/", "", 1)
            if name:
                models.append(name)
    return models


def generate_tamil_draft(topic):
    prompt = (
        "You are a script assistant for Kadhaiyin Kadhai (casual Tamil, no robotic tone). "
        "Start narration immediately with a strong hook without a pause. "
        f"Topic: {topic}\n"
        "Return:\n1) 1-line Hook\n2) 45-60s Tamil Script\n3) 3 Title ideas\n4) Fact-check note"
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    headers = {
        "x-goog-api-key": GEMINI_API_KEY,
        "Content-Type": "application/json",
    }

    available = list_gemini_models()
    preferred = [m for m in available if "flash" in m]
    candidates = preferred + [m for m in available if m not in preferred]

    last_err = None
    for model in candidates[:6]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        res = requests.post(url, headers=headers, json=payload, timeout=30)
        if res.status_code == 404:
            last_err = f"404 on {model}"
            continue
        if not res.ok:
            raise RuntimeError(f"{res.status_code} on {model}: {res.text[:300]}")
        data = res.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    raise RuntimeError(f"No working model ({last_err})")


@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.reply_to(
        message,
        "Kadhai AI ready! Usage:\n/draft <unga topic>",
    )


@bot.message_handler(commands=["draft"])
def handle_draft(message):
    topic = message.text.replace("/draft", "", 1).strip()
    if not topic:
        bot.reply_to(message, "Usage: /draft <unga topic>")
        return
    bot.send_chat_action(message.chat.id, "typing")
    try:
        out = generate_tamil_draft(topic)
        bot.reply_to(message, out[:4000])
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")


if __name__ == "__main__":
    start_health_server()
    bot.remove_webhook()
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception as e:
            if "409" in str(e):
                time.sleep(15)
            else:
                time.sleep(5)
