# AI Agent add-on

Run as before (`streamlit run app.py`), then open **AI Agent** in the sidebar. No new packages.

Choose one provider:
- **Ollama** (local, private, no key): install Ollama, then `ollama pull <a model with tool support>`.
- **Groq** or **Google Gemini**: create an API key and paste it in the sidebar, or set `GROQ_API_KEY` / `GEMINI_API_KEY`.

Tests: `pip install pytest` then `python -m pytest`.

Limits: no live job search, no sending applications, no login. Do not deploy publicly with real data.
