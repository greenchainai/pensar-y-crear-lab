# Ocho laboratorios acompañados del libro

| Lab | Objetivo | Entregable y evidencia |
|---|---|---|
| LAB-01 | Distinguir explicación, dato y acción | Clasificar tres solicitudes y anotar qué se comprueba |
| LAB-02 | Prompt preciso | Comparar prompt libre con prompts/montaje-y-guion.md |
| LAB-03 | Especificación | Usar docs/SPECIFICATIONS.md y diseñar dos pruebas negativas |
| LAB-04 | Desarrollo con IA | Crear proyecto, retomar sesión y verificar persistencia |
| LAB-05 | Procedimiento reutilizable | Aplicar skill revisar-exportacion a una tarea |
| LAB-06 | MCP | Listar tools, consultar un recurso y comprobar un rechazo |
| LAB-07 | Seguridad | Validar rechazo de token MCP intentando aprobar |
| LAB-08 | Aplicación | Ejecutar el smoke, comprobar 32 s y exportar |

## Recorrido práctico
En LAB-04, LAB-06 y LAB-08 utiliza el README, API_INVENTORY y ejemplos/smoke.py. Para LAB-02 compara dos propuestas, sin atribuirles ejecución. En LAB-03 un criterio negativo puede ser un segmento de 9 s sobre un clip de 8 s. En LAB-05 repite el procedimiento después de modificar el formato. En LAB-07 no intentes operaciones fuera del laboratorio local. En LAB-08 verifica exportación y reinicio; opcionalmente genera guion y estudio con PDF propios. Lleva un registro de resultados esperados y observados.

Solución de referencia: el programa examples/smoke.py automatiza el flujo E1–E4; las pruebas unittest verifican controles. La respuesta de Ollama depende del modelo y se revisa, no hay una solución de texto única.
