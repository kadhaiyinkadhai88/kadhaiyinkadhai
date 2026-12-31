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
            if
