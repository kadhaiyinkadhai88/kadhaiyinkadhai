import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests
import telebot

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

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


def generate_tamil_draft(topic: str) -> str:
    models = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]
    prompt = (
        "You are a script assistant for Kadhaiyin Kadhai (casual Tamil, no robotic tone). "
        "Start narration immediately with a strong hook. "
        f"Topic: {topic}\n"
        "Return:\n1) 1-line Hook\n2) 45-60s Tamil Script\n3) 3 Title ideas\n4) Fact-check note"
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    last_err = None
    for model in models:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={GEMINI_API_KEY}"
        )
        res = requests.post(url, json=payload, timeout=30)
        if res.status_code == 404:
            last_err = f"404 on {model}"
            continue
        res.raise_for_status()
        data = res.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    raise RuntimeError(f"No supported Gemini model found ({last_err})")


@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.reply_to(
        message,
        "Kadhai AI ready! Usage:\n/draft <unga topic>\n\nExample:\n/draft Rameswaram floating stones science",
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
    bot.infinity_polling(skip_pending=True)
