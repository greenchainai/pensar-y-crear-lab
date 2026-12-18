# Frontend
React 19 y Vite, servido por Nginx en imagen de producción. npm ci instala el lockfile; npm run build compila la interfaz. Nginx redirige /api a FastAPI y preserva el encabezado Authorization. No se almacena el token en localStorage ni se incluye en el build. La vista previa muestra el recurso original individual.
