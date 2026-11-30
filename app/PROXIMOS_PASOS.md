# DaMaNiTe AI — Próximos pasos después del MVP

Hoja de ruta propuesta, ordenada por fases: primero se corrigen los riesgos del MVP, luego se valida con familias reales y después se agregan las funciones que diferencian el producto.

---

## Fase 1: Estabilizar (1 a 2 semanas)

Resuelve los problemas que hoy impiden usar la app con más de una persona.

| # | Tarea | Por qué |
|---|---|---|
| 1 | **Perfil por usuario.** Guardarlo en el navegador (`localStorage`) como paso rápido; más adelante, con cuentas reales. | Hoy el perfil es global: dos personas se sobrescriben los datos, y en Render gratuito se pierde al reiniciar. |
| 2 | **Mensajes de error amigables.** | Hoy se muestra el texto técnico del proveedor de IA. |
| 3 | **Proteger la cuota de las APIs.** Límite de uso por IP o contraseña simple. | Cualquiera con la URL consume la cuota. |
| 4 | **Hosting sin reposo.** Plan de pago básico de Render u otro proveedor. | El plan gratuito duerme la app (hasta ~1 minuto de espera) y borra datos. |
| 5 | **Streaming del cuento.** | El texto aparece mientras se escribe, en lugar de esperar varios segundos. |

**Resultado esperado:** la demo soporta pruebas con varias familias sin fallar.

---

## Fase 2: Validar con usuarios reales (2 a 4 semanas)

Es lo más importante después de presentar el MVP.

1. Probar con 5 a 10 familias y observar si el niño pide otro cuento, cuánto tiempo se queda y qué le gusta.
2. Medir algo concreto:
   - Cuentos generados por sesión.
   - Cuentos leídos completos.
   - Niños que vuelven a usar la app.
3. Preguntar a los padres qué les preocupa: contenido, tiempo de pantalla y privacidad.
4. Ajustar el prompt según lo aprendido (longitud por edad, tono, tipo de enseñanza).

**Resultado esperado:** evidencia de que el niño disfruta los cuentos, antes de invertir en funciones costosas.

---

## Fase 3: Funciones que diferencian el producto

| # | Función | Nota |
|---|---|---|
| 1 | **Narrador con voz** | Es el principal diferencial frente a las apps existentes. Empezar con síntesis de voz (TTS) y probar voces agradables para niños. |
| 2 | **Ambientación sonora** | Música y efectos según el cuento. |
| 3 | **Ilustraciones** generadas por IA | Un cuento más atractivo visualmente. |
| 4 | **Historial y favoritos** | Releer cuentos. |
| 5 | **Varios niños por cuenta** y cuentas para los padres | Uso familiar real. |

---

## Fase 4: Preparar el producto

1. **Seguridad infantil y privacidad.** La app guarda datos de menores. Revisar la normativa aplicable (como COPPA, GDPR-K o la ley local de protección de datos), el consentimiento de los padres y la política de privacidad.
2. **Filtro de contenido.** Hoy solo depende del prompt. Añadir una revisión de la respuesta antes de mostrarla.
3. **Modelo de negocio.** Opciones: suscripción mensual, cuentos gratis por día con plan premium, o paquetes para colegios.
4. **Costos.** Calcular el costo de IA por cuento para fijar precios con margen.
5. **App móvil o PWA instalable**, si las pruebas muestran que los usuarios la piden.

---

## Resumen de prioridades

| Prioridad | Qué hacer |
|---|---|
| Alta | Perfil en el navegador, errores amigables, límite de uso, streaming |
| Alta | Validar con familias reales |
| Media | Narrador con voz, historial y favoritos |
| Media | Privacidad y filtro de contenido |
| Baja | Ilustraciones, ambientación, cuentas múltiples, app móvil |

## Recomendación de arranque

Empezar por los cambios más rápidos de la Fase 1: **perfil en el navegador** y **mensajes de error amigables**. Después, salir a validar con familias antes de construir el narrador.
