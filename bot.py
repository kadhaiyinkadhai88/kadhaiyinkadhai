import os
import time
import threading
import urllib.parse
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
import feedparser
import telebot

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ALERT_CHAT_ID = os.environ.get("ALERT_CHAT_ID", "").strip()

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN environment variable is missing or empty")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
IST = timezone(timedelta(hours=5, minutes=30))

QUERIES = [
    "Sabarimala Makarajothi news Tamil",
    "Tirupati temple news",
    "Tamil Nadu temple mystery history",
    "Sthala puranam Tamil Nadu",
]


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


def fetch_top_10_trends():
    seen = set()
    items = []

    for q in QUERIES:
        encoded = urllib.parse.quote(q)
        url = f"https://news.google.com/rss/search?q={encoded}&hl=ta&gl=IN&ceid=IN:ta"
        feed = feedparser.parse(url)
        for entry in feed.entries:
            title = (entry.get("title") or "").strip()
            link = (entry.get("link") or "").strip()
            key = title.lower()
            if not title or key in seen:
                continue
            seen.add(key)
            items.append((title, link))
            if len(items) >= 10:
                break
        if len(items) >= 10:
            break

    if not items:
        return "<b>Top 10 Trends</b>\nIppo feed empty-a irukku, konjam kazhichu /trends try pannu."

    lines = ["<b>Kadhaiyin Kadhai — Top 10 Daily Trends</b>\n"]
    for idx, (title, link) in enumerate(items, start=1):
        safe_title = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if link:
            lines.append(f'{idx}. <a href="{link}">{safe_title}</a>')
        else:
            lines.append(f"{idx}. {safe_title}")
    return "\n".join(lines)


def daily_scheduler():
    last_sent_date = None
    while True:
        now = datetime.now(IST)
        today_str = now.strftime("%Y-%m-%d")
        if ALERT_CHAT_ID and now.hour == 7 and now.minute == 0 and last_sent_date != today_str:
            try:
                msg = fetch_top_10_trends()
                bot.send_message(ALERT_CHAT_ID, msg, disable_web_page_preview=True)
                last_sent_date = today_str
            except Exception:
                pass
        time.sleep(30)


@bot.message_handler(commands=["trends"])
def handle_trends(message):
    bot.reply_to(message, "Top 10 trends edukkurom, 2 sec...")
    msg = fetch_top_10_trends()
    bot.send_message(message.chat.id, msg, disable_web_page_preview=True)


@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.reply_to(
        message,
        "Vanakkam! Bot live-la irukku.\n"
        "Commands: /trends, /idea, /script, /shorts, /scene, /seo, /help",
    )


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.reply_to(
        message,
        "<b>Kadhaiyin Kadhai Bot Commands</b>\n"
        "/trends — Top 10 daily temple &amp; mystery news\n"
        "/idea &lt;topic&gt; — Sthala puranam angles\n"
        "/script &lt;topic&gt; — 60s Tamil voiceover (6 × 10s)\n"
        "/shorts &lt;topic&gt; — 9:16 Shorts outline\n"
        "/scene &lt;topic&gt; — 10s shot prompt\n"
        "/seo &lt;topic&gt; — Title, description &amp; tags",
    )


def extract_topic(text, default_topic):
    parts = (text or "").split(maxsplit=1)
    if len(parts) == 2 and parts[1].strip():
        return parts[1].strip()
    return default_topic


@bot.message_handler(commands=["idea"])
def handle_idea(message):
    topic = extract_topic(message.text, "Sabarimala 18 Padi — Hidden Meaning")
    bot.reply_to(
        message,
        f"<b>Idea Angles — {topic}</b>\n"
        "1. Vibhishana &amp; Vinayagar twist (Trichirappalli legend)\n"
        "2. 18 Padi inner meaning vs temple architecture\n"
        "3. Why devotees wait hours for one darshan moment",
    )


@bot.message_handler(commands=["script"])
def handle_script(message):
    topic = extract_topic(message.text, "Sabarimala 18 Padi")
    part1 = (
        f"<b>60s Script — {topic}</b>\n\n"
        "<b>0–10s (Hook + Payoff):</b> இந்த இடத்தோட உண்மை தெரிஞ்சா நீ ஷாக் ஆகிடுவ — கடைசி 10 நொடில நடக்கிற விஷயம் தான் எல்லாத்தையும் மாத்துச்சு.\n\n"
        "<b>10–20s (Setup):</b> பார்க்கிறதுக்கு சாதாரண படிகள் மாதிரி தெரிஞ்சாலும், ஒவ்வொரு படிக்கும் பின்னாடி ஒரு ஆழமான அர்த்தம் ஒளிஞ்சிருக்கு.\n\n"
        "<b>20–30s (Build):</b> பழைய காலத்துல பயணிகள் தங்களோட ஆசை, கோபம், அகங்காரம் எல்லாத்தையும் கீழ விட்டுட்டு தான் மேல ஏறுவாங்க."
    )
    part2 = (
        "<b>30–40s (Escalation):</b> ஆனா நிறைய பேருக்கு அந்தப் படிகளோட வரிசை எதுக்காக இப்படி அமைச்சிருக்காங்கன்னு தெரியறதே இல்ல.\n\n"
        "<b>40–50s (Twist):</b> நடுவுல வர்ற அந்த முக்கியமான படி தான் மனசையும் உடலையும் ஒண்ணா இணைக்கிற பாலமா வேலை செய்யுது.\n\n"
        "<b>50–60s (Payoff + CTA):</b> அந்த ரகசியம் புரிஞ்ச நிமிஷம் தான் தரிசனம் முழுமையாச்சு. உங்களுக்கு எந்தப் படியோட கதை தெரியணும்னு கமெண்ட்ல சொல்லுங்க."
    )
    bot.reply_to(message, part1)
    bot.send_message(message.chat.id, part2)


@bot.message_handler(commands=["shorts"])
def handle_shorts(message):
    topic = extract_topic(message.text, "Sabarimala 18 Padi")
    bot.reply_to(
        message,
        f"<b>9:16 Shorts Outline — {topic}</b>\n"
        "• 0–10s: Hook + payoff tease\n• 10–30s: Backstory &amp; setting\n• 30–50s: Turning point / mystery\n• 50–60s: Reveal + comment prompt",
    )


@bot.message_handler(commands=["scene"])
def handle_scene(message):
    topic = extract_topic(message.text, "Sabarimala 18 Padi")
    bot.reply_to(
        message,
        f"<b>10s Scene Prompt — {topic}</b>\n"
        "Vertical 9:16, slow push-in camera, moody golden-hour lighting, "
        "crisp depth of field, clean background for Tamil voiceover.",
    )


@bot.message_handler(commands=["seo"])
def handle_seo(message):
    topic = extract_topic(message.text, "Sabarimala 18 Padi")
    bot.reply_to(
        message,
        f"<b>SEO Pack — {topic}</b>\n"
        f"Title: {topic} | Theriyadha Tamil Kadhaigal #Shorts\n"
        "Tags: #KadhaiyinKadhai #TamilShorts #Mystery #SthalaPuranam",
    )


if __name__ == "__main__":
    threading.Thread(target=start_health_server, daemon=True).start()
    threading.Thread(target=daily_scheduler, daemon=True).start()
    bot.remove_webhook()
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
