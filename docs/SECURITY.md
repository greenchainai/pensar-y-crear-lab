# Seguridad y límites del laboratorio

Este proyecto no es un servicio público ni posee autenticación empresarial. Su modelo de confianza es un operador local, con dos tokens aleatorios de distinto alcance. Todos los proyectos pertenecen a ese mismo operador; no hay cuentas, tenants ni ACL individuales. Antes de exposición remota hace falta un diseño de autenticación, TLS, autorización por usuario/proyecto, auditoría centralizada, límites, gestión de secretos y evaluación de amenazas.

## Controles implementados
- Puertos UI/API vinculados a 127.0.0.1. PostgreSQL y Ollama no se publican. MCP stdio bajo demanda.
- LAB_TOKEN y MCP_TOKEN diferentes. El LAN/Internet no es un destino soportado. El token de usuario solo se guarda en memoria en la UI.
- Verificación de pertenencia de recursos, planes y trabajos a su proyecto en todas las rutas de detalle. SQL parametrizado; no SQL que venga del modelo.
- Borrador inmutable, hash canónico SHA-256, aprobación por usuario, exportación habilitada solo del plan aprobado; eliminación de recursos no referenciados reservada al usuario, verificando el proyecto y auditando la acción.
- Originales con nombre interno generado y hash, rutas resueltas dentro del directorio controlado. Validación de tipo mediante ffprobe y listas limitadas de protocolos/formatos. No se envían argumentos shell libremente.
- Límites de archivos, tiempo de FFmpeg, duración, número de segmentos y cola; publicación del resultado tras verificación. Contenedores de aplicación no root, sin capacidades Linux adicionales. No se monta el socket Docker.
- PDF fuente: seleccionados de forma explícita; contenido como dato no confiable; referencias de hallazgos contrastadas contra referencias recuperadas. Evita documentos no confiables o confidenciales.
- La llamada HTTP local deshabilita proxies ambientales; Ollama se configura por operador. El panel IA no concede permisos al modelo.
- Auditoría de eventos de negocio, sin token, prompt completo ni datos binarios en logs de servicio.

## Riesgos residuales
El parséo de archivos multimedia/PDF complejos (incluidos PDFs con alta expansión) puede consumir recursos o explotar vulnerabilidades de dependencias. El modo local no es un sandbox de seguridad completo: solo utiliza archivos de confianza. PDF no realiza OCR y la extracción síncrona puede ser lenta. Las solicitudes directas a API no cuentan con el límite de Nginx durante la fase de parsing multipart; el backend sí valida el tamaño al almacenar. No existe escaneo antivirus, cuotas de disco globales ni rate-limiting robusto. Un actor que posea LAB_TOKEN puede aprobar acciones sin pasar por la web: la aprobación es una capacidad de ese rol. Un operador con Docker puede acceder a secretos y volúmenes. El almacenamiento no está cifrado por la aplicación.

## Antes de publicar
Valida dependencias, imágenes y licencias; actualiza parches, ejecuta pruebas negativas y realiza backup/restore. No publiques .env, modelos, archivos personales ni copias de base. Usa cifrado de disco del sistema. No distribuyas material audiovisual ajeno.
