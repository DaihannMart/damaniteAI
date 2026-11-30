# DaMaNiTe AI — Guía de migración a otra cuenta de GitHub y Render

Pasos para llevar el proyecto a un repositorio nuevo, en otra cuenta de GitHub, y desplegarlo en otra cuenta de Render con conexión a la IA (Groq y Gemini).

> **Regla de oro:** las API keys **nunca** van en el repositorio ni en este archivo. Solo viven en el archivo `.env` local (ignorado por git) y en las variables de entorno de Render.

---

## 1. Qué se traslada y qué no

| Se traslada (va a GitHub) | NO se traslada |
|---|---|
| `app.py`, `requirements.txt`, `Procfile` | `.env` (contiene las claves) |
| `templates/`, `static/` (incluye `static/images/`) | `__pycache__/` |
| `.env.example`, `.gitignore`, `README.md` y documentación | La carpeta `images/` original es opcional: los fondos que usa la app ya están en `static/images/` |

La app no tiene base de datos ni guarda datos del niño, así que no hay nada más que migrar.

---

## 2. Variables de entorno (lo que Render necesita para conectar a la IA)

Son las mismas que están configuradas hoy en Render (*Environment*). Se necesita **al menos una** de las dos claves (`GROQ_API_KEY` o `GEMINI_API_KEY`); con las dos hay respaldo automático (Groq primero, luego Gemini).

| Variable | Valor actual | Notas |
|---|---|---|
| `GROQ_API_KEY` | `<pegar aquí tu clave de Groq>` | Empieza por `gsk_`. Se crea en https://console.groq.com/keys |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Modelo de texto de Groq. Si no está disponible en la cuenta nueva, elegir otro de https://console.groq.com/docs/models |
| `GEMINI_API_KEY` | `<pegar aquí tu clave de Gemini>` | Se crea en https://aistudio.google.com/apikey |
| `GEMINI_MODEL` | `gemini-3.8-flash` | Modelo principal de Gemini. |
| `GEMINI_FALLBACK_MODELS` | `gemini-flash-latest` | Respaldo si el principal falla (503, 429 o 404). Admite varios, separados por coma. |

### Cómo obtener las claves
- **Opción A (recomendada):** crear claves nuevas en la cuenta de Groq y de Google AI Studio de la persona que será dueña del nuevo despliegue. Así cada cuenta usa su propia cuota.
- **Opción B:** reutilizar las claves actuales. En Render: *damanite-ai → Environment*, pulsar el ojo 👁 de cada variable y copiar el valor. Ambas cuentas compartirán la misma cuota.

---

## 3. Preparar el código en un repositorio nuevo

El proyecto vive hoy en la subcarpeta `app/` de un repositorio que tiene otros archivos (reportes de QA, etc.). Para el nuevo repo solo se necesita el contenido de `app/`.

### 3.1 Crear el repositorio vacío en la cuenta nueva
1. Iniciar sesión en GitHub con la cuenta nueva.
2. **New repository** → nombre, por ejemplo `damanite-ai`.
3. Dejarlo **vacío**: sin README, sin `.gitignore` y sin licencia.
4. Copiar la URL (`https://github.com/<cuenta-nueva>/damanite-ai.git`).

### 3.2 Copiar el proyecto sin el historial ni secretos (PowerShell)

```powershell
# 1. Copiar la carpeta app a una ubicación nueva, sin .env ni __pycache__
robocopy "C:\Users\josthin.sarmiento\Documents\automation-tests\app" "C:\proyectos\damanite-ai" /E /XF .env /XD __pycache__ images

# 2. Entrar e inicializar git
cd C:\proyectos\damanite-ai
git init -b main
git config user.name  "Nombre de la cuenta nueva"
git config user.email "correo-de-la-cuenta-nueva@ejemplo.com"
```

> `/XD images` omite la carpeta `images/` original (los fondos ya están copiados en `static/images/`). Si quieres conservarla, quita ese parámetro.

### 3.3 Verificar que no hay claves antes de subir

```powershell
git add .
git status                                   # NO debe aparecer .env
git grep -n -i -E "gsk_|AIza|api_key\s*=\s*\S{15,}"   # no debe devolver claves reales
```

Si algún comando muestra una clave real, **no continuar**: quitarla del archivo.

### 3.4 Subir el código

```powershell
git commit -m "Versión inicial de DaMaNiTe AI"
git remote add origin https://github.com/<cuenta-nueva>/damanite-ai.git
git push -u origin main
```

GitHub pedirá autenticarse con la cuenta nueva (navegador o *Personal Access Token*). Si Windows usa credenciales guardadas de la cuenta anterior, ir a **Administrador de credenciales de Windows → Credenciales de Windows**, borrar las entradas `git:https://github.com` y repetir el `push`.

> **Alternativa sin copiar carpetas:** si el repositorio actual solo contuviera esta app, se puede usar *Settings → Transfer ownership* de GitHub para pasarlo a la otra cuenta con todo su historial.

---

## 4. Desplegar en Render (cuenta nueva)

### 4.1 Conectar GitHub
1. Crear o iniciar sesión en https://render.com con la cuenta nueva.
2. **New + → Web Service**.
3. **Connect GitHub** y autorizar la app de Render en la cuenta nueva de GitHub. Elegir *Only select repositories* y marcar `damanite-ai`.
4. Seleccionar el repositorio.

### 4.2 Configuración del servicio

| Ajuste | Valor |
|---|---|
| Name | `damanite-ai` (define la URL pública `https://<name>.onrender.com`) |
| Language / Runtime | `Python 3` |
| Branch | `main` |
| Root Directory | *(vacío)*, porque en el repo nuevo `app.py` queda en la raíz |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --timeout 120` |
| Instance Type | Free (o de pago, para evitar que se duerma) |
| Auto-Deploy | Yes |

### 4.3 Cargar las variables de entorno
1. En la sección **Environment Variables** (o después, en *Environment → Edit*), añadir las 5 variables de la sección 2 con sus valores.
2. **Save changes**. Render redespliega automáticamente.

> Tip: Render permite pegar varias de golpe con **Add from .env** (o *Edit → Add from .env*), usando este formato:
> ```
> GROQ_API_KEY=<tu clave>
> GROQ_MODEL=openai/gpt-oss-120b
> GEMINI_API_KEY=<tu clave>
> GEMINI_MODEL=gemini-3.8-flash
> GEMINI_FALLBACK_MODELS=gemini-flash-latest
> ```
> Ese texto solo se pega en Render. No lo guardes en un archivo dentro del repositorio.

### 4.4 Python recomendado (opcional)
Si el build falla por versión de Python, añadir la variable `PYTHON_VERSION` = `3.13.0` (la versión con la que se desarrolló localmente).

---

## 5. Verificación

1. En Render → **Logs**, esperar `Your service is live 🎉`.
2. Abrir la URL `https://<name>.onrender.com`. Debe aparecer la ventana 1 (niño o niña y nombre).
3. Completar el flujo hasta generar un cuento (o usar **Cuento sorpresa**).
4. Probar con **Niña**: las ventanas 2 y 3 deben mostrar el fondo de la princesa.

Verificación local opcional de que las claves funcionan, antes de desplegar:

```powershell
cd C:\proyectos\damanite-ai
pip install -r requirements.txt
copy .env.example .env     # editar .env y pegar las claves
python app.py              # abrir http://localhost:5000
```

---

## 6. Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| "Falta configurar GROQ_API_KEY o GEMINI_API_KEY" | No hay variables de IA en Render. Revisar *Environment*. |
| Error de Groq (401) | Clave incorrecta, con espacios o revocada. Volver a copiarla. |
| Error de Groq o Gemini (404 / modelo no existe) | El modelo no está disponible en esa cuenta. Cambiar `GROQ_MODEL` o `GEMINI_MODEL` por uno vigente. |
| Error (429) | Cuota gratuita agotada. Esperar o usar la otra IA, o crear otra clave. |
| La primera visita tarda ~1 minuto | Plan gratuito de Render: el servicio se duerme tras ~15 min sin uso. |
| Las imágenes de fondo no cargan | Verificar que `static/images/` esté en el repositorio (`fondo-1-2.jpg`, `fondo-3.jpg`, `fondo-3-nina.jpg`, `fondo-4.jpg`). |
| Render no ve el repositorio | En GitHub: *Settings → Applications → Render → Configure* y dar acceso al repositorio. |
| `git push` rechazado por permisos (403) | Windows usa las credenciales de la cuenta anterior. Borrarlas (ver 3.4). |

---

## 7. Seguridad

- **No compartas capturas** de la pantalla de *Environment* de Render con las variables visibles.
- Si una clave se mostró en una captura, un chat o un repositorio, **revócala y crea otra** en Groq o Google AI Studio, y actualiza la variable en Render.
- Cuando el nuevo despliegue funcione, revoca en las cuentas antiguas las claves que ya no se usen y borra o suspende el servicio anterior en Render.
- La app no tiene autenticación: cualquiera con la URL puede generar cuentos y gastar la cuota de las claves.

---

## 8. Lista de verificación rápida

- [ ] Repositorio vacío creado en la cuenta nueva de GitHub
- [ ] Código copiado **sin** `.env`, y `git grep` sin claves
- [ ] `git push` hecho con la cuenta nueva
- [ ] Render conectado a la cuenta nueva de GitHub
- [ ] Web Service con Build y Start Command correctos
- [ ] 5 variables de entorno cargadas
- [ ] La URL pública genera un cuento
- [ ] Claves antiguas revocadas si estuvieron expuestas
