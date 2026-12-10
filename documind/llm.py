import requests
from . import config


def generate(prompt):
    if config.LLM_PROVIDER == "gemini":
        import google.generativeai as genai
        genai.configure(api_key=config.GEMINI_API_KEY)
        return genai.GenerativeModel(config.GEMINI_MODEL).generate_content(prompt).text
    r = requests.post(f"{config.OLLAMA_URL}/api/generate",
                      json={"model": config.OLLAMA_MODEL, "prompt": prompt,
                            "stream": False}, timeout=120)
    r.raise_for_status()
    return r.json()["response"]
