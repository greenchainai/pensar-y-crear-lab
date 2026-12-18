# Worker de exportación
Arranca como contenedor separado, una sola instancia. Lee cola de PostgreSQL, adquiere tarea, valida aprobación, reencoda segmentos, concatena y añade banda sonora. Comprueba duración/dimensiones/pistas y publica el MP4. No escalar este servicio sin implementar leasing y recuperación concurrente. El flujo manual no depende de Ollama.
