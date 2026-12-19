# Datos de ejemplo

El botón **Generar material de prueba** genera, en el contenedor, cuatro clips originales de color uniforme de 8 segundos cada uno (360 × 640, H.264) y una pista WAV de 32 segundos con una onda sinusoidal a volumen reducido. No se distribuye material de terceros; es una señal de prueba, no música comercial. Se registran en la sección Material de prueba. Añádelos explícitamente con + al montaje (la generación no lo cambia). El renderer FFmpeg transforma a la resolución seleccionada.

`request-plan.json` es una plantilla, **no** un plan listo para ejecutar: sustituya el ID tras consultar la API o la biblioteca.

`smoke.py` automatiza un caso real desde el contenedor `api`, sin Python en el host:
```bash
docker compose exec -T api python examples/smoke.py
docker compose exec -T api python examples/smoke.py --ai
```
El segundo comando requiere Ollama y un modelo disponible. Cada ejecución crea un proyecto nuevo. No borra datos.
