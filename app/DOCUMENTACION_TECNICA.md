# DaMaNiTe AI — Documentación técnica

**Versión:** MVP 1.0
**Estado:** funcional, desplegado en Render (plan gratuito)
**Stack:** Python 3 · Flask · HTML/CSS/JS · Groq y Google Gemini (APIs REST)

---

## 1. Resumen

DaMaNiTe AI es una aplicación web, adaptada a móvil, que genera cuentos infantiles personalizados con IA. La app conoce al niño (nombre, edad, padres y gustos) y crea un cuento a partir de lo que el niño pide, o uno aleatorio. En esta versión el resultado se muestra solo como texto, sin narrador.

### Problema que resuelve
Los cuentos en libros físicos son limitados, y las apps existentes ofrecen historias básicas que no se ajustan a la imaginación del niño. DaMaNiTe AI genera historias nuevas, con el niño como protagonista, bajo demanda.

### Alcance del MVP
| Incluido | Fuera de alcance |
|---|---|
| Perfil del niño (un solo perfil) | Narrador por voz |
| Generación de cuento por idea del usuario | Múltiples perfiles / cuentas de usuario |
| Cuento aleatorio | Historial o favoritos de cuentos |
| Interfaz adaptada a móvil | Diseño final y animaciones |
| Proveedores de IA con respaldo automático | Ilustraciones |

---

## 2. Arquitectura

```
┌──────────────┐   HTTP    ┌────────────────────────┐   HTTPS   ┌──────────────────┐
│  Navegador   │ ────────► │  Flask (app.py)        │ ────────► │  Groq API        │
│  (móvil/PC)  │ ◄──────── │  gunicorn en Render    │           └──────────────────┘
└──────────────┘   HTML/   │                        │   HTTPS   ┌──────────────────┐
                   JSON    │  data/profile.json     │ ────────► │  Gemini API      │
                           └────────────────────────┘ (respaldo)└──────────────────┘
```

- **Frontend:** plantillas Jinja2 con CSS propio y JavaScript sin frameworks. Hace una petición `fetch` a la API interna para generar el cuento.
- **Backend:** una sola aplicación Flask. Guarda el perfil, construye el prompt y llama a los proveedores de IA.
- **IA:** Groq como proveedor principal y Gemini como respaldo. Las llamadas se hacen por REST con `requests`, sin SDK.
- **Persistencia:** un archivo JSON local (`data/profile.json`).

---

## 3. Estructura del proyecto

```
app/
├── app.py                # Aplicación Flask: rutas, perfil y llamadas a la IA
├── requirements.txt      # Dependencias
├── Procfile              # Comando de arranque para Render
├── .env.example          # Plantilla de variables de entorno
├── .gitignore            # Excluye .env, data/profile.json y __pycache__
├── README.md
├── data/
│   └── profile.json      # Perfil guardado (se crea al registrar al niño)
├── templates/
│   ├── base.html         # Layout común
│   ├── setup.html        # Formulario de datos del niño
│   └── story.html        # Pantalla principal y visualización del cuento
└── static/
    └── style.css         # Estilos (mobile-first)
```

### Dependencias (`requirements.txt`)
| Paquete | Uso |
|---|---|
| `flask` | Servidor web y plantillas |
| `requests` | Llamadas HTTP a las APIs de IA |
| `python-dotenv` | Carga de variables desde `.env` en local |
| `gunicorn` | Servidor WSGI en producción |

---

## 4. Flujo de la aplicación

1. El usuario abre `/`.
2. Si **no existe perfil**, redirige a `/perfil` para pedir nombre del niño, edad, nombre de los padres y gustos.
3. Si **ya existe perfil**, muestra la pantalla principal con el campo **"Dime el cuento"** y dos botones: **Generar Cuento** y **Cuento Aleatorio**.
4. Al pulsar un botón, el navegador envía `POST /api/cuento`.
5. El backend construye el prompt con los datos del niño y llama a los proveedores en orden.
6. El cuento se muestra en pantalla: título y párrafos.

---

## 5. Rutas y API

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Pantalla principal. Redirige a `/perfil` si no hay perfil. |
| GET | `/perfil` | Formulario de datos del niño, precargado si ya existe. |
| POST | `/perfil` | Guarda el perfil. Los 4 campos son obligatorios; si falta alguno responde 400. |
| POST | `/api/cuento` | Genera un cuento. |

### `POST /api/cuento`

**Petición (JSON):**
```json
{ "idea": "una ardilla y su amiga rana", "random": false }
```
- `idea`: texto libre. Obligatorio si `random` es `false`.
- `random`: si es `true`, se ignora `idea` y el modelo inventa un cuento.

**Respuesta 200:**
```json
{ "title": "Título del cuento", "body": "Párrafo 1\n\nPárrafo 2 ..." }
```

**Errores:**
| Código | Causa |
|---|---|
| 400 | No hay perfil guardado, o no se envió idea ni `random`. |
| 500 | Falló la IA (clave faltante, cuota agotada, modelo inexistente, etc.). El mensaje incluye el motivo de cada proveedor, separados por ` | `. |
| 502 | No se pudo conectar con el proveedor. |

---

## 6. Integración con la IA

### Orden de proveedores
`generate_story()` arma la lista de proveedores según las claves configuradas:

1. **Groq**, si existe `GROQ_API_KEY`.
2. **Gemini**, si existe `GEMINI_API_KEY`.

Prueba cada uno en orden y devuelve el primer cuento válido. Si todos fallan, devuelve un error con el detalle de cada intento.

### Groq
- Endpoint: `https://api.groq.com/openai/v1/chat/completions` (formato compatible con OpenAI).
- Modelo: variable `GROQ_MODEL` (por defecto `llama-3.3-70b-versatile`). **Ese valor por defecto puede no estar disponible en tu cuenta**; configura `GROQ_MODEL` con un modelo vigente de tu consola de Groq.

### Gemini
- Endpoint: `https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent`.
- Modelo principal: `GEMINI_MODEL` (por defecto `gemini-3.8-flash`).
- Modelos de respaldo: `GEMINI_FALLBACK_MODELS`, separados por coma. Cada modelo se intenta 2 veces. Se pasa al siguiente si hay 503, 429 o 404.
- Usa modelos de **texto** únicamente. Los modelos de audio, transcripción o los Pro sin cuota gratuita hacen fallar la generación.

### Prompt
El prompt se construye en `build_prompt()` e incluye:
- Rol de cuentacuentos para niños, en español.
- Datos del niño: nombre, edad, padres y gustos.
- La petición del niño, o la orden de inventar un cuento original.
- Reglas: el niño como protagonista, lenguaje adecuado a su edad, ambientación (sonidos, colores, lugares), diálogos, contenido apto para niños con final feliz y enseñanza.
- Formato: primera línea con el título, línea en blanco y cuento en párrafos cortos, de 300 a 500 palabras.

La respuesta se separa en título (primera línea, sin símbolos) y cuerpo (resto).

---

## 7. Configuración

### Variables de entorno
| Variable | Obligatoria | Descripción |
|---|---|---|
| `GROQ_API_KEY` | Una de las dos | API key de Groq (https://console.groq.com). |
| `GROQ_MODEL` | No | Modelo de Groq. |
| `GEMINI_API_KEY` | Una de las dos | API key de Google AI Studio (https://aistudio.google.com/apikey). |
| `GEMINI_MODEL` | No | Modelo principal de Gemini. |
| `GEMINI_FALLBACK_MODELS` | No | Modelos de respaldo de Gemini, separados por coma. |

Se necesita al menos una de las dos claves (`GROQ_API_KEY` o `GEMINI_API_KEY`).

### Ejecución local
```bash
cd app
pip install -r requirements.txt
copy .env.example .env       # Windows; en Linux/Mac: cp .env.example .env
# editar .env y pegar las claves
python app.py
```
La app queda en `http://localhost:5000`. Para probar desde el móvil, usar la IP del PC en la misma red.

---

## 8. Despliegue (Render)

La app está desplegada como **Web Service** en Render, conectado a un repositorio de GitHub.

| Ajuste | Valor |
|---|---|
| Runtime | Python 3 |
| Root Directory | `app` (si la app está en esa subcarpeta del repositorio) |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --timeout 120` |
| Variables | Las de la sección 7, configuradas en **Environment** |
| Auto-Deploy | Activo: cada push a la rama conectada redespliega |

`Procfile`: `web: gunicorn app:app --bind 0.0.0.0:$PORT --timeout 120`

### Notas del plan gratuito
- **Reposo:** tras unos 15 minutos sin uso el servicio se duerme, y la primera visita puede tardar cerca de un minuto.
- **Disco temporal:** `data/profile.json` se pierde cuando el servicio se reinicia o se redespliega. El usuario tendrá que volver a ingresar los datos del niño.
- La URL pública (`*.onrender.com`) se fija al crear el servicio y no cambia al renombrarlo.

---

## 9. Seguridad

- **Las API keys no están en el repositorio.** `.env` está en `.gitignore`. En producción se guardan como variables de entorno de Render.
- **Si una clave llega a subirse a Git,** hay que revocarla y crear otra, porque queda en el historial.
- **Acceso abierto:** cualquiera con la URL puede generar cuentas y consumir la cuota de las APIs. No hay autenticación ni límite de uso.
- **Debug:** `app.py` ejecuta `debug=True` solo con `python app.py`. En Render se usa gunicorn y no se aplica. No se debe ejecutar con `python app.py` expuesto a internet.
- **Contenido infantil:** el prompt pide contenido apto para niños, pero no hay filtrado propio de la respuesta.

---

## 10. Limitaciones conocidas

1. **Perfil único y global:** todos los visitantes comparten el mismo perfil. Dos personas probando a la vez se sobrescriben los datos.
2. **Persistencia no garantizada** en el plan gratuito de Render (ver sección 8).
3. **Cuotas gratuitas de las APIs.** Gemini permite pocas peticiones diarias en el plan gratuito. Groq tiene límites propios.
4. **Sin streaming:** el cuento aparece completo al terminar. La espera puede ser de varios segundos.
5. **Mensajes de error técnicos:** se muestra el texto original del proveedor, que no es apto para un niño.
6. **Sin pruebas automatizadas** en el MVP. Solo hubo pruebas manuales y simulaciones puntuales.

---

## 11. Mejoras propuestas

| Prioridad | Mejora | Beneficio |
|---|---|---|
| Alta | Guardar el perfil en el navegador (`localStorage`) | Soluciona perfil global y pérdida de datos. |
| Alta | Mensajes de error amigables | Mejor experiencia para el niño. |
| Alta | Límite de uso por IP o contraseña simple | Protege la cuota. |
| Media | Streaming de la respuesta | El texto aparece de inmediato. |
| Media | Historial y favoritos | Releer cuentos. |
| Media | Narrador con voz (TTS) | Funcionalidad prevista en la visión del producto. |
| Baja | Ilustraciones generadas por IA | Cuentos más atractivos. |
| Baja | Cuentas de usuario y varios perfiles | Uso familiar real. |
| Baja | Pruebas automatizadas | Menos regresiones. |
