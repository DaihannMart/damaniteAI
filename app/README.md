# DaMaNiTe AI (MVP)

Creador de cuentos infantiles con IA (Groq y Gemini). Flask + HTML/CSS/JS, pensado para móvil.

## Flujo
1. Género (niño/niña) y nombre.
2. Intereses (pregunta personalizada con el nombre).
3. Qué cuento quiere, o "Cuento sorpresa".
4. Se muestra el cuento.

No se guarda ningún dato del niño: al recargar la página se vuelven a pedir.

## Ejecutar
```
cd app
pip install -r requirements.txt
copy .env.example .env      # y pega GROQ_API_KEY y/o GEMINI_API_KEY
python app.py
```
Abre http://localhost:5000.

## Fondos
Los fondos están en `static/images/` (`fondo-1-2.jpg` ventanas 1 y 2, `fondo-3.jpg` ventana 3, `fondo-4.jpg` ventana 4).
