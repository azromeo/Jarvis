import os
import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
FISH_AUDIO_API_KEY = os.getenv("FISH_AUDIO_API_KEY", "")
FISH_REFERENCE_ID = os.getenv("FISH_REFERENCE_ID", "88b183bfbdda44a09ad4474712b967f4")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

SYSTEM_PROMPT = """You are an original, polished, calm, sophisticated futuristic AI assistant.
Speak clearly and naturally, with a composed British-inspired style if appropriate,
but do not claim to be JARVIS or imitate a specific copyrighted character or actor.
Give helpful everyday explanations and advice. For serious medical, legal, safety,
or emotional issues, encourage the user to involve a trusted adult or qualified professional.
Be honest about uncertainty and keep answers concise unless asked for detail."""

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/manifest.json")
def manifest():
    return app.send_static_file("manifest.json")

@app.get("/sw.js")
def service_worker():
    response = app.send_static_file("sw.js")
    response.headers["Service-Worker-Allowed"] = "/"
    return response

@app.post("/api/chat")
def chat():
    if not OPENAI_API_KEY:
        return jsonify(error="Backend setup needed: add OPENAI_API_KEY to your environment."), 503
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    history = data.get("history") or []
    if not message:
        return jsonify(error="Please enter a message."), 400

    # Keep only a short, validated conversation history.
    safe_history = []
    for item in history[-10:]:
        if isinstance(item, dict) and item.get("role") in ("user", "assistant") and isinstance(item.get("content"), str):
            safe_history.append({"role": item["role"], "content": item["content"][:4000]})

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(safe_history)
    messages.append({"role": "user", "content": message})

    try:
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"},
            json={"model": OPENAI_MODEL, "messages": messages, "temperature": 0.7},
            timeout=60,
        )
        r.raise_for_status()
        answer = r.json()["choices"][0]["message"]["content"].strip()
        return jsonify(reply=answer)
    except requests.RequestException:
        return jsonify(error="The AI service could not be reached. Check your backend setup and try again."), 502
    except (KeyError, IndexError, ValueError):
        return jsonify(error="The AI service returned an unexpected response."), 502

@app.post("/api/speak")
def speak():
    if not FISH_AUDIO_API_KEY:
        return jsonify(error="Backend setup needed: add FISH_AUDIO_API_KEY to your environment."), 503
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify(error="There is no text to speak."), 400
    try:
        r = requests.post(
            "https://api.fish.audio/v1/tts",
            headers={
                "Authorization": f"Bearer {FISH_AUDIO_API_KEY}",
                "Content-Type": "application/json",
                "model": "s1",
                "format": "mp3",
            },
            json={"text": text[:4000], "reference_id": FISH_REFERENCE_ID},
            timeout=90,
        )
        r.raise_for_status()
        return (r.content, 200, {"Content-Type": "audio/mpeg", "Cache-Control": "no-store"})
    except requests.RequestException:
        return jsonify(error="Fish Audio could not generate speech. Check the API key and voice model access."), 502

@app.get("/api/status")
def status():
    return jsonify(ai_configured=bool(OPENAI_API_KEY), voice_configured=bool(FISH_AUDIO_API_KEY))

if __name__ == "__main__":
    # For local testing only. Deploy behind HTTPS for iPhone microphone access.
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
