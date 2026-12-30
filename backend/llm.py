"""Minimal OpenAI-compatible chat client (Groq, Gemini or local Ollama). Standard library only."""
import json
import os
from urllib import request, error

PROVIDERS = {
    "Ollama (local, no key)": {"url": "http://localhost:11434/v1", "env": None},
    "Groq": {"url": "https://api.groq.com/openai/v1", "env": "GROQ_API_KEY"},
    "Google Gemini": {"url": "https://generativelanguage.googleapis.com/v1beta/openai", "env": "GEMINI_API_KEY"},
}

class LLMError(RuntimeError):
    pass

def default_key(provider):
    env = PROVIDERS[provider]["env"]
    return os.getenv(env, "") if env else "ollama"

def _call(provider, key, path, body=None):
    req = request.Request(
        PROVIDERS[provider]["url"] + path,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                 "User-Agent": "RozgarAI/1.0"},
    )
    try:
        with request.urlopen(req, timeout=180) as res:
            return json.load(res)
    except error.HTTPError as exc:
        raise LLMError(f"{provider} returned {exc.code}: {exc.read().decode(errors='ignore')[:400]}") from exc
    except (error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise LLMError(f"Could not reach {provider}: {exc}") from exc

def list_models(provider, key):
    data = _call(provider, key, "/models").get("data") or []
    return sorted(m["id"].removeprefix("models/") for m in data)

def chat(provider, key, model, messages, tools):
    body = {"model": model, "messages": messages, "tools": tools}
    return _call(provider, key, "/chat/completions", body)["choices"][0]["message"]
