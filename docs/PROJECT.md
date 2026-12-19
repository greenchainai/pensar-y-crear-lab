# Proyecto, alcance y entregas

## Objetivo
Aprender a diseñar y verificar una aplicación convencional y, después, dotarla de capacidades inteligentes. El laboratorio acompaña el capítulo 8; no intenta reproducir un editor comercial ni generar vídeo con modelos. La versión local no requiere una cuenta de IA comercial.

## Usuario
Una persona que organiza clips y música, desea producir un MP4, y compara un plan manual con uno propuesto por Ollama. El usuario conserva el control de aprobación y exportación. MCP aporta un segundo canal de acceso a operaciones de negocio.

## Entregas
| Entrega | Resultado | Evidencia |
|---|---|---|
| E1 | Proyecto persistente | Crear, parar y recuperar |
| E2 | Catálogo de medios | Importar y consultar metadatos |
| E3 | Montaje manual | Plan, aprobación, tarea, MP4 inspeccionado |
| E4 | MCP | Listar herramientas y consultar un recurso de la API |
| E5 | IA local | Propuesta estructurada y validada, sin autoaprobación |
| E6 opcional | Guion y documentos | Manifiesto y estudio con fuentes referenciadas |

## No incluido
Edición cuadro a cuadro, transiciones, arrastrar clips sobre timeline gráfico, OCR, embeddings, acceso multiusuario, OAuth remoto, generación audiovisual, publicación en redes o despliegue público. La vista previa muestra el recurso original, no un render provisional. La versión 1.0.4 conserva las voces originales de forma predeterminada en planes nuevos, con música opcional. No incluye edición de forma de onda ni mezcla multipista avanzada.

## Decisiones de evolución
No añadir una función nueva antes de asegurar la cadena manual. Mantener el contrato de la API y usar la misma lógica de validación desde web y MCP. Cualquier modificación de un plan aprobado se guarda como un plan nuevo que exige otra aprobación.
