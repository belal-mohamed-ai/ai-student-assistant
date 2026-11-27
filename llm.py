"""Provider-agnostic LLM call. No key is ever hardcoded.

Config (env var, .env file, or Streamlit secrets):
  LLM_PROVIDER   gemini (default) | openai   (openai = any OpenAI-compatible API)
  LLM_API_KEY    the key (GEMINI_API_KEY / GOOGLE_API_KEY also accepted for gemini)
  LLM_MODEL      default gemini-flash-lite-latest (gemini) or gpt-4o-mini (openai)
  LLM_BASE_URL   only for openai-compatible servers (Groq, OpenRouter, ...)
"""
import json
import os
import time
import urllib.request

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv is optional
    pass


FALLBACK_MODELS = ["gemini-flash-latest", "gemini-3.5-flash"]


def _secret(name):
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None


def get_config():
    provider = (_secret("LLM_PROVIDER") or "gemini").lower()
    key = _secret("LLM_API_KEY") or _secret("GEMINI_API_KEY") or _secret("GOOGLE_API_KEY")
    default_model = "gemini-flash-lite-latest" if provider == "gemini" else "gpt-4o-mini"
    return {
        "provider": provider,
        "key": key,
        "model": _secret("LLM_MODEL") or default_model,
        "base_url": _secret("LLM_BASE_URL") or "https://api.openai.com/v1",
    }


class LLMError(Exception):
    pass


def generate(system: str, user: str, temperature: float = 0.4) -> str:
    cfg = get_config()
    if not cfg["key"]:
        raise LLMError("NO_KEY")
    try:
        if cfg["provider"] == "gemini":
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=cfg["key"], http_options=types.HttpOptions(api_version="v1beta", timeout=30000))
            # Try the chosen model, then fallbacks; retry on busy/overloaded errors.
            models = [cfg["model"]] + [m for m in FALLBACK_MODELS if m != cfg["model"]]
            errors = []
            for model in models:
                for attempt in range(3):
                    try:
                        resp = client.models.generate_content(
                            model=model, contents=user,
                            config=types.GenerateContentConfig(
                                system_instruction=system, temperature=temperature))
                        if resp.text:
                            return resp.text.strip()
                        errors.append(model + ": EMPTY")
                        break
                    except Exception as exc:
                        text = str(exc)
                        if attempt == 0 or not any(e.startswith(model + ":") for e in errors):
                            errors.append(model + ": " + text[:150])
                        if "503" in text or "429" in text or "UNAVAILABLE" in text:
                            time.sleep(2 * (attempt + 1))
                            continue
                        break  # 404 / 400: try next model
            raise LLMError(" | ".join(errors)[:600])
        body = json.dumps({
            "model": cfg["model"],
            "temperature": temperature,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
        }).encode()
        req = urllib.request.Request(
            cfg["base_url"].rstrip("/") + "/chat/completions", data=body,
            headers={"Authorization": "Bearer " + cfg["key"],
                     "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)["choices"][0]["message"]["content"].strip()
    except LLMError:
        raise
    except Exception as exc:  # network, quota, bad key ...
        raise LLMError(type(exc).__name__ + ": " + str(exc)[:600])
