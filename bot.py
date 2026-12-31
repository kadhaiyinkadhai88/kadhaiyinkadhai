import os
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests
import telebot

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()

bot = telebot.TeleBot(BOT_TOKEN)

EXCLUDED_MODEL_TAGS = (
    "tts",
    "audio",
    "native-audio",
    "image",
    "imagen",
    "veo",
    "embedding",
    "aqa",
)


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


def _is_text_model(name: str) -> bool:
    low = name.lower()
    return not any(tag in low for tag in EXCLUDED_MODEL_TAGS)


def list_gemini_models():
    url = "https://generativelanguage.googleapis.com/v1beta/models"
    headers = {"x-goog-api-key": GEMINI_API_KEY}
    res = requests.get(url, headers=headers, timeout=20)
    if not res.ok:
        raise RuntimeError(f"ListModels {res.status_code}: {res.text[:300]}")
    models = []
    for m in res.json().get("models", []):
        methods = m.get("supportedGenerationMethods", [])
        if "generateContent" in methods:
            name = m.get("name", "").replace("models/", "", 1)
            if name and _is_text_model(name):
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
    flash_models = [m for m in available if "flash" in m.lower()]
    other_models = [m for m in available if m not in flash_models]
    candidates = (flash_models + other_models)[:6]

    if not candidates:
        raise RuntimeError("No text-capable Gemini model found in ListModels")

    last_err = None
    for model in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        res = requests.post(url, headers=headers, json=payload, timeout=30)
        if res.status_code in (400, 404):
            last_err = f"{res.status_code} on {model}: {res.text[:200]}"
            continue
        if not res.ok:
            raise RuntimeError(f"{res.status_code} on {model}: {res.text[:300]}")
        data = res.json()
        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        texts = [p.get("text", "") for p in parts if p.get("text")]
        if texts:
            return "\n".join(texts)
        last_err = f"Empty text on {model}"
    raise RuntimeError(f"No working text model ({last_err})")


@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.reply_to(message, "Kadhai AI ready! Usage:\n/draft <unga topic>")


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
