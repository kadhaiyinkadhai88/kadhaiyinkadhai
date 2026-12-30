@bot.message_handler(commands=["idea"])
def handle_idea(message):
    topic = extract_topic(message.text, "/idea")
    if topic == "Tiruchirappalli Ucchi Pillayar Temple":
        topic = "Sabarimala 18 Padi — Hidden Meaning"
    bot.reply_to(
        message,
        f"<b>Idea Angles — {topic}</b>\n"
        "1. Vibhishana &amp; Vinayagar twist (Trichirappalli legend)\n"
        "2. 18 Padi inner meaning vs temple architecture\n"
        "3. Why devotees wait hours for one darshan moment",
    )


@bot.message_handler(commands=["script"])
def handle_script(message):
    topic = extract_topic(message.text, "/script")
    if topic == "Tiruchirappalli Ucchi Pillayar Temple":
        topic = "Sabarimala 18 Padi"

    part1 = (
        f"<b>60s Script — {topic}</b>\n\n"
        "<b>0–10s (Hook + Payoff):</b> "
        "இந்த இடத்தோட உண்மை தெரிஞ்சா நீ ஷாக் ஆகிடுவ — கடைசி 10 நொடில நடக்கிற விஷயம் தான் எல்லாத்தையும் மாத்துச்சு.\n\n"
        "<b>10–20s (Setup):</b> "
        "பார்க்கிறதுக்கு சாதாரண படிகள் மாதிரி தெரிஞ்சாலும், ஒவ்வொரு படிக்கும் பின்னாடி ஒரு ஆழமான அர்த்தம் ஒளிஞ்சிருக்கு.\n\n"
        "<b>20–30s (Build):</b> "
        "பழைய காலத்துல பயணிகள் தங்களோட ஆசை, கோபம், அகங்காரம் எல்லாத்தையும் கீழ விட்டுட்டு தான் மேல ஏறுவாங்க."
    )

    part2 = (
        "<b>30–40s (Escalation):</b> "
        "ஆனா நிறைய பேருக்கு அந்தப் படிகளோட வரிசை எதுக்காக இப்படி அமைச்சிருக்காங்கன்னு தெரியறதே இல்ல.\n\n"
        "<b>40–50s (Twist):</b> "
        "நடுவுல வர்ற அந்த முக்கியமான படி தான் மனசையும் உடலையும் ஒண்ணா இணைக்கிற பாலமா வேலை செய்யுது.\n\n"
        "<b>50–60s (Payoff + CTA):</b> "
        "அந்த ரகசியம் புரிஞ்ச நிமிஷம் தான் தரிசனம் முழுமையாச்சு. உங்களுக்கு எந்தப் படியோட கதை தெரியணும்னு கமெண்ட்ல சொல்லுங்க."
    )

    bot.reply_to(message, part1)
    bot.send_message(message.chat.id, part2)
