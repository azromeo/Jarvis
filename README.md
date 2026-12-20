# J.A.R.V.I.S. — iPhone-ready web app starter

A responsive web app with an installable Home Screen experience (PWA), typed chat, browser speech input where supported, AI replies, and Fish Audio text-to-speech using your supplied voice model ID.

## Important
This is a source project, not a live hosted website. To use it from an iPhone, deploy it to a host with HTTPS, then open its URL in Safari and choose **Share → Add to Home Screen**. Microphone access requires HTTPS (localhost is also allowed for development).

## Setup
1. Install Python 3.10 or newer.
2. Create a virtual environment and install dependencies:
   `python -m venv .venv`
   - macOS/Linux: `source .venv/bin/activate`
   - Windows: `.venv\\Scripts\\activate`
   `pip install -r requirements.txt`
3. Set environment variables using your hosting provider's secret/environment settings. Use `.env.example` as a reference. Do not commit API keys.
4. Run locally: `python app.py`
5. Open `http://127.0.0.1:5000`.

## Deploy
Deploy as a Python Flask app using Gunicorn, with start command:
`gunicorn app:app`
Add `OPENAI_API_KEY`, `FISH_AUDIO_API_KEY`, `FISH_REFERENCE_ID`, and optionally `OPENAI_MODEL` as server environment variables. Enable HTTPS.

## iPhone installation
1. Open the deployed HTTPS URL in Safari.
2. Tap Share.
3. Tap Add to Home Screen.
4. Launch J.A.R.V.I.S. from the new Home Screen icon.

## Voice and AI
- AI responses use the OpenAI Chat Completions API from the server.
- Speech generation uses Fish Audio TTS and the configured reference ID.
- Browser speech recognition depends on iOS/Safari support and may vary by version.
- API keys stay on the backend and are never sent to browser JavaScript.

## Safety and limitations
This is a personal prototype. It is not an emergency service or a substitute for a trusted adult or qualified professional. Do not rely on it alone for medical, legal, financial, or safety-critical decisions.
