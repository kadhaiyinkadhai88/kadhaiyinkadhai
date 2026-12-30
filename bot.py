import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import telebot

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN environment variable is missing or empty")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        return


def start_health_server():
    port = int(os.environ.get("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.reply_to(
        message,
        "Vanakkam! Bot live-la irukku.\n"
        "Commands: /idea, /script, /shorts, /scene, /seo, /help",
    )


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.reply_to(
        message,
        "<b>Kadhaiyin Kadhai Bot Commands</b>\n"
        "/idea &lt;topic&gt; — Sthala puranam / mystery angles\n"
        "/script &lt;topic&gt; — 1st-sec hook + payoff tease voiceover\n"
        "/shorts &lt;topic&gt; — 9:16 Shorts outline (10s clips)\n"
        "/scene &lt;topic&gt; — 10-second modular shot prompt\n"
        "/seo &lt;topic&gt; — Title, description &amp; tags",
    )


def extract_topic(text, command):
    parts = text.split(maxsplit=1)
    if len(parts) == 2 and parts[1].strip():
        return parts[1].strip()
    return "Tiruchirappalli Ucchi Pillayar Temple"


@bot.message_handler(commands=["idea"])
def handle_idea(message):
    topic = extract_topic(message.text, "/idea")
    bot.reply_to(
        message,
        f"<b>Idea Angles — {topic}</b>\n"
        "1. Hidden legend &amp; unspoken twist\n"
        "2. Architecture clue nobody notices\n"
        "3. Devotee memory vs historical record",
    )


@bot.message_handler(commands=["script"])
def handle_script(message):
    topic = extract_topic(message.text, "/script")
    bot.reply_to(
        message,
        f"<b>Voiceover Draft — {topic}</b>\n"
        "0-1s (Hook): Indha idathoda unmai therinja nee shock aagiduva.\n"
        "Payoff tease: Kadaisi 5 seconds-la nadandha vishayam dhaan ellathaiyum maathuchu.\n"
        "Body: [Single-speaker Tamil narration — keep sentences short]\n"
        "CTA: Un opinion-a comment-la sollunga.",
    )


@bot.message_handler(commands=["shorts"])
def handle_shorts(message):
    topic = extract_topic(message.text, "/shorts")
    bot.reply_to(
        message,
        f"<b>9:16 Shorts Outline — {topic}</b>\n"
        "• 0–10s: Hook + payoff tease\n"
        "• 10–30s: Backstory &amp; setting\n"
        "• 30–50s: Turning point / mystery\n"
        "• 50–60s: Reveal + comment prompt",
    )


@bot.message_handler(commands=["scene"])
def handle_scene(message):
    topic = extract_topic(message.text, "/scene")
    bot.reply_to(
        message,
        f"<b>10s Scene Prompt — {topic}</b>\n"
        "Vertical 9:16, slow push-in camera, moody golden-hour lighting, "
        "crisp depth of field, clean background for Tamil voiceover.",
    )


@bot.message_handler(commands=["seo"])
def handle_seo(message):
    topic = extract_topic(message.text, "/seo")
    bot.reply_to(
        message,
        f"<b>SEO Pack — {topic}</b>\n"
        f"Title: {topic} | Theriyadha Tamil Kadhaigal #Shorts\n"
        "Tags: #KadhaiyinKadhai #TamilShorts #Mystery #SthalaPuranam",
    )


if __name__ == "__main__":
    threading.Thread(target=start_health_server, daemon=True).start()
    bot.remove_webhook()
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
