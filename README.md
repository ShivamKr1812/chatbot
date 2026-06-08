# AI Chatbot (Flask + spaCy + Google Gemini)

This is a small, modular AI chatbot project built with Python, Flask, spaCy (NLP), and Google Gemini (via the `google-generativeai` client). It is suitable for a college project or to include on a resume as a backend + NLP demo.

## Project structure

- `app.py` — Flask backend, routes for `/` and `/chat`.
- `chatbot.py` — NLP preprocessing with spaCy and wrapper for Google Gemini.
- `requirements.txt` — Python dependencies.
- `templates/index.html` — Simple frontend (HTML + JS).
- `static/style.css` — Styles for the UI.
- `.env.example` — Example environment variable file.

## Setup (Windows PowerShell)

1. Create a virtual environment and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Upgrade pip and install dependencies:

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and add your Gemini API key:

```powershell
Copy-Item .env.example .env
notepad .env
# Set GEMINI_API_KEY=your_actual_key
```

4. Download the spaCy English model (required):

```powershell
python -m spacy download en_core_web_sm
```

5. Run the application (development):

```powershell
python .\app.py
```

Open http://localhost:5000 in your browser.

## How it works (high-level)

- The frontend (`index.html`) sends POST requests to `/chat` with JSON `{ "message": "..." }`.
- `app.py` receives the request and uses the `Chatbot` class from `chatbot.py`.
- `Chatbot` preprocesses the input using spaCy (lemmatization, remove stop words/punctuation) and calls Google Gemini via the `google-generativeai` client to generate a reply.

## Environment variables

- `GEMINI_API_KEY` — Your Google Generative AI / Gemini API key. Keep this secret. Use `.env` for local development and a secure secret store in production.

## Notes and best practices

- Do not commit `.env` or API keys to source control. Add `.env` to `.gitignore`.
- For production, run the app behind a WSGI server (gunicorn/uwsgi) and disable `debug` mode.
- The `chatbot.py` module is intentionally defensive about API responses — depending on client version, response shapes may differ.

## Next steps (suggested improvements)

1. Add a `README.md` (this file) — done.
2. Add unit tests (pytest) and mocks for Gemini calls so CI can run without network/API keys.
3. Add server-side rate limiting and request validation to `/chat`.
4. Improve the frontend: separate JS into `static/` file, add message timestamps, and show typing indicators.
5. Add logging and structured error reporting (e.g., Sentry) for production.
6. Add Dockerfile and docker-compose for easy deployment.

## License

This project is provided as-is for educational purposes. Replace or add an appropriate license for reuse.
