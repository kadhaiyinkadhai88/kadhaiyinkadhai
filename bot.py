import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import requests
import telebot

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
ALLOWED_ID = int(os.environ.get("ALLOWED_USER_ID", "0"))

bot = telebot.TeleBot(BOT_TOKEN)


def generate_tamil_draft(topic):
    url = ("https://generativelanguage.googleapis.com/v1beta/"
           "models/gemini-3.8-flash:generateContent")
    prompt = (
        "You are a script assistant for Kadhaiyin Kadhai "
        "(casual Tamil, no robotic tone). "
        "Start narration immediately with a strong hook. "
        f"Topic: {topic}\n"
        "Return:\n1) 1-line Hook\n2) 45-60s Tamil Script\n"
        "3) 3 Title ideas\n4) Fact-check note"
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    res = requests.post(url, json=payload, timeout=90,
                        headers={"x-goog-api-key": GEMINI_API_KEY})
    res.raise_for_status()
    parts = res.json()["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts)


@bot.message_handler(commands=["draft"])
def handle_draft(message):
    if message.from_user.id != ALLOWED_ID:
        bot.reply_to(message, f"Unga ID: {message.from_user.id}")
        return
    topic = message.text.partition(" ")[2].strip()
    if not topic:
        bot.reply_to(message, "Usage: /draft <unga topic>")
        return
    bot.send_chat_action(message.chat.id, "typing")
    try:
        bot.reply_to(message, generate_tamil_draft(topic)[:4000])
    except Exception as e:
        print(f"Draft failed: {e}", flush=True)
        bot.reply_to(message, "Draft failed. Logs paarunga.")


class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")


def run_health_server():
    port = int(os.environ.get("PORT", "10000"))
    HTTPServer(("0.0.0.0", port), Health).serve_forever()


if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    bot.infinity_polling(skip_pending=True)
