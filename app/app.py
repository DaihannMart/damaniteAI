"""DaMaNiTe AI - Creador de cuentos infantiles con IA (MVP)."""
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
MODELS = [GEMINI_MODEL] + [
    m.strip() for m in os.getenv("GEMINI_FALLBACK_MODELS", "").split(",") if m.strip()
]

app = Flask(__name__)


# ---------- Gemini ----------
def build_prompt(profile, idea):
    girl = profile["gender"] == "niña"
    if idea:
        request_line = f'{"La niña" if girl else "El niño"} pide este cuento: "{idea}".'
    else:
        request_line = "No pidió nada en concreto: inventa un cuento original y sorprendente."
    return f"""Eres un cuentacuentos mágico para niños. Escribe en español.

Datos de quien escuchará el cuento:
- Es {"una niña" if girl else "un niño"} y se llama {profile['child_name']}.
- Le gusta: {profile['likes']}

{request_line}

Reglas:
- Haz que {profile['child_name']} sea {"la protagonista" if girl else "el protagonista"} de la historia.
- Usa un lenguaje sencillo y cálido, adecuado para un niño pequeño.
- Incluye elementos de sus gustos, descripciones de ambiente (sonidos, colores, lugares) y diálogos divertidos.
- Contenido 100% apto para niños, con final feliz y una pequeña enseñanza.
- Formato: primera línea el título (sin símbolos ni markdown), luego una línea en blanco y el cuento en párrafos cortos. Entre 300 y 500 palabras."""


def _error_detail(resp):
    try:
        return resp.json()["error"]["message"]
    except Exception:
        return resp.text[:200]


def groq_text(prompt):
    """Genera texto con Groq (API compatible con OpenAI)."""
    api_key = os.getenv("GROQ_API_KEY")
    resp = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 1.0,
        },
        timeout=60,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Error de Groq ({resp.status_code}): {_error_detail(resp)}")
    try:
        return resp.json()["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError):
        raise RuntimeError("Groq no devolvió un cuento.")


def generate_story(profile, idea):
    """Prueba los proveedores configurados en orden (Groq, luego Gemini)."""
    prompt = build_prompt(profile, idea)
    providers = []
    if os.getenv("GROQ_API_KEY"):
        providers.append(groq_text)
    if os.getenv("GEMINI_API_KEY") not in (None, "", "tu_api_key_aqui"):
        providers.append(gemini_text)
    if not providers:
        raise RuntimeError("Falta configurar GROQ_API_KEY o GEMINI_API_KEY.")
    errors = []
    for provider in providers:
        try:
            text = provider(prompt)
        except (RuntimeError, requests.RequestException) as e:
            errors.append(str(e))
            continue
        if text:
            title, _, body = text.partition("\n")
            return {"title": title.strip("# *").strip(), "body": body.strip()}
        errors.append("Respuesta vacía.")
    raise RuntimeError(" | ".join(errors))


def gemini_text(prompt):
    api_key = os.getenv("GEMINI_API_KEY")
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 1.0},
    }
    # Modelo principal primero; si está saturado (503/429) o no existe (404),
    # se prueba el siguiente de GEMINI_FALLBACK_MODELS (separados por coma).
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for attempt in range(2):
            resp = requests.post(
                url,
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                json=payload,
                timeout=60,
            )
            if resp.status_code not in (429, 503):
                break
            if attempt == 0:
                time.sleep(2)
        if resp.status_code not in (404, 429, 503):
            break
    if resp.status_code != 200:
        raise RuntimeError(f"Error de Gemini ({resp.status_code}): {_error_detail(resp)}")
    try:
        parts = resp.json()["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts).strip()
    except (KeyError, IndexError):
        raise RuntimeError("Gemini no devolvió un cuento.")


# ---------- Rutas ----------
# La app no guarda datos del niño: todo viaja en cada petición y vive solo en el navegador.
@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/cuento")
def api_story():
    data = request.get_json(silent=True) or {}
    gender = (data.get("gender") or "").strip()
    name = (data.get("name") or "").strip()[:40]
    likes = (data.get("likes") or "").strip()[:300]
    if gender not in ("niño", "niña") or not name or not likes:
        return jsonify(error="Faltan datos para crear el cuento."), 400
    random_story = bool(data.get("random"))
    idea = "" if random_story else (data.get("idea") or "").strip()[:500]
    if not idea and not random_story:
        return jsonify(error="Cuéntame de qué quieres el cuento o elige 'Cuento sorpresa'."), 400
    profile = {"gender": gender, "child_name": name, "likes": likes}
    try:
        return jsonify(generate_story(profile, idea))
    except requests.RequestException:
        return jsonify(error="No se pudo conectar con el servicio de cuentos. Revisa tu internet."), 502
    except RuntimeError as e:
        return jsonify(error=str(e)), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
