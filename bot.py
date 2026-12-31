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
