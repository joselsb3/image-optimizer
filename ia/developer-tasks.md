# Developer Tasks — Image Optimizer

Este documento lista tareas técnicas específicas y accionables para desarrolladores, alineadas con las historias de usuario y adaptadas a la arquitectura prevista (Flask backend, OpenCV para manipulación de imágenes, React frontend).

Para cada tarea se incluye: descripción, criterios de aceptación (CA), dependencias técnicas, archivos sugeridos a modificar/crear y estimación en puntos de historia (SP).

---

## 1. Backend - Endpoint `POST /api/optimize`
- Descripción:
  Implementar un endpoint RESTful en Flask: `POST /api/optimize` que acepte `multipart/form-data` con el archivo de imagen y parámetros (quality:int, autoOptimize:bool, targetFormat:str, width:int, height:int).
- Criterios de aceptación:
  - Acepta solo JPG/JPEG y PNG.
  - Rechaza archivos > 10 MB con HTTP 413 y JSON explicativo.
  - Retorna la imagen optimizada en el body con `Content-Type` correcto y encabezados para descarga opcional.
  - No escribe la imagen en disco (procesamiento en memoria).
  - Responde errores en JSON con estructura: {"error": "mensaje", "code": "IDENTIFIER"}.
- Dependencias técnicas: `backend/processing.py` (funciones de OpenCV), validación MIME.
- Archivos sugeridos: `backend/app.py`, `backend/requirements.txt`.
- Estimación: 3 SP

## 2. Backend - Validación y seguridad de archivos
- Descripción:
  Añadir utilidades de validación que comprueben MIME real (no solo extensión), tamaño y estructuras básicas de archivo para evitar ficheros maliciosos.
- Criterios de aceptación:
  - Rechaza archivos con MIME no JPG/PNG.
  - Rechaza > 10 MB.
  - No se permite subida de múltiples partes extrañas.
  - Logging de intentos fallidos con request id.
- Dependencias: Flask request, python-magic o equivalente, funciones de utilidades `backend/utils/validation.py`.
- Archivos sugeridos: `backend/utils/validation.py`, actualizar `backend/app.py`.
- Estimación: 2 SP

## 3. Processing - Módulo OpenCV básico (`processing.py`)
- Descripción:
  Crear un módulo con funciones puras para: `compress_image(image_bytes, quality, target_format)`, `convert_format(image, target_format)`, `resize_image(image, max_width, max_height)`.
- Criterios de aceptación:
  - `compress_image` devuelve bytes listos para enviar (JPEG/PNG) y acepta quality 0-100 (aplicable a JPEG).
  - `convert_format` gestiona transparencia al convertir PNG->JPEG (por ejemplo, compuesto sobre fondo configurable, default blanco).
  - `resize_image` mantiene aspect ratio y permite reducción basada en max_width/max_height.
  - Operaciones usan buffers en memoria (BytesIO) y no escriben en disco.
- Dependencias: opencv-python, numpy, Pillow (si se necesita manejo de transparencia más sencillo).
- Archivos: `backend/processing.py`.
- Estimación: 5 SP

## 4. Processing - Modo automático `auto_optimize`
- Descripción:
  Implementar función `auto_optimize(image_bytes)` que pruebe varias calidades/formats y elija la mejor relación tamaño/SSIM (o PSNR si SSIM no está disponible), devolviendo la imagen resultante y parámetros usados.
- Criterios de aceptación:
  - Devuelve: optimized_bytes, {format, quality, width, height, score}.
  - Ejecuta <= N pruebas (configurable) para mantener latencia razonable.
  - Tests con imágenes de muestra muestran reducción significativa sin pérdida visual notable.
- Dependencias: scikit-image (SSIM) o implementaciones equivalentes; `backend/processing.py`.
- Archivos: `backend/processing.py`, `tests/test_processing.py`.
- Estimación: 5 SP

## 5. Processing - Gestión eficiente de memoria y concurrencia
- Descripción:
  Asegurar que las funciones liberan referencias y son seguras en concurrencia alta; preparar hooks para operar en background si se escala a workers.
- Criterios de aceptación:
  - No hay fugas de memoria en pruebas de carga (script de benchmark básico).
  - API puede procesar varias solicitudes concurrentes sin bloquear el servidor (evaluar uso de threads/processes si es necesario).
- Dependencias: Gunicorn configuration o worker pool si se despliega en producción.
- Archivos: `backend/processing.py`, `ops/benchmark.py` (script de prueba).
- Estimación: 3 SP

## 6. Frontend - Componente `ImageUploader` (React)
- Descripción:
  Crear componente que permita drag-and-drop o selección de archivo, previsualice la imagen original y permita configurar quality, autoOptimize, format y dimensiones.
- Criterios de aceptación:
  - Permite arrastrar y soltar o usar el selector de archivos.
  - Previsualiza la imagen localmente antes de enviar.
  - Muestra controles: slider quality (0–100), toggle autoOptimize, select format (jpg/png), inputs width/height.
  - Envía `POST /api/optimize` y muestra progreso de subida/descarga.
- Dependencias: React, axios or fetch, librería de DnD opcional (react-dropzone).
- Archivos sugeridos: `frontend/src/components/ImageUploader.jsx`, `frontend/src/styles/ImageUploader.css`.
- Estimación: 5 SP

## 7. Frontend - Resultado y descarga (`ImageResult`)
- Descripción:
  Mostrar imagen optimizada, estadísticas (tamaño original vs optimizado y porcentaje ahorro) y botón para descarga con nombre apropiado.
- Criterios de aceptación:
  - Muestra tamaño original y optimizado en bytes y % de ahorro.
  - Botón descarga devuelve el archivo con el tipo y extensión correctos.
  - Maneja errores de la API y permite reintentar.
- Archivos: `frontend/src/components/ImageResult.jsx`.
- Estimación: 2 SP

## 8. Frontend - Validación cliente y UX
- Descripción:
  Validar tipo y tamaño en cliente antes de subir; mostrar mensajes claros; bloquear controles durante procesamiento.
- Criterios de aceptación:
  - Bloqueo de UI durante petición y spinner de actividad.
  - Prevención de envío de archivos inválidos y mensajes de ayuda.
- Archivos: `frontend/src/components/*`.
- Estimación: 2 SP

## 9. Integración - Contrato API y documentación
- Descripción:
  Documentar el contrato del endpoint `POST /api/optimize` (campos esperados, formatos, errores, ejemplos curl/Postman) en `backend/docs/api.md`.
- Criterios de aceptación:
  - Documento con: parámetros, tipos, ejemplos de request y response (200, 4xx, 5xx).
  - Ejemplos de curl y petición desde JS usando fetch/axios.
- Archivos: `backend/docs/api.md`.
- Estimación: 1 SP

## 10. Tests - Unitarios e Integración
- Descripción:
  Añadir pruebas unitarias para `processing.py` y pruebas de integración que invoquen `POST /api/optimize` con imágenes de test.
- Criterios de aceptación:
  - Cobertura mínima del 80% en el módulo de procesamiento.
  - Tests de integración que validen flujo end-to-end en local (sin persistencia).
- Dependencias: pytest, requests (para integración), pytest-cov.
- Archivos: `tests/test_processing.py`, `tests/test_api_integration.py`.
- Estimación: 4 SP

## 11. CI/CD - GitHub Actions
- Descripción:
  Crear pipeline que corra linters (Flake8, ESLint), tests (pytest, jest) y construya imágenes Docker para backend/frontend.
- Criterios de aceptación:
  - Workflow `.github/workflows/ci.yml` ejecuta los pasos y falla el PR si algo falla.
  - Artefacto de build o imagen Docker disponible como salida.
- Archivos: `/.github/workflows/ci.yml`, `Dockerfile.backend`, `Dockerfile.frontend`.
- Estimación: 3 SP

## 12. Infra - Docker + docker-compose
- Descripción:
  Dockerizar backend y frontend y proveer `docker-compose.yml` para desarrollo local (servicios separables: web, api).
- Criterios de aceptación:
  - `docker-compose up --build` levanta la app localmente.
  - Documentación de cómo escalar Flask stateless detrás de un load balancer.
- Archivos: `docker-compose.yml`, `Dockerfile.backend`, `Dockerfile.frontend`, `ops/README.md`.
- Estimación: 3 SP

## 13. Observabilidad y métricas
- Descripción:
  Añadir logging estructurado con request id y métricas básicas (latencia, tamaño entrada/salida, errores). Exponer `/metrics` si se integra con Prometheus.
- Criterios de aceptación:
  - Logs contienen request id y nivel (INFO/ERROR).
  - Endpoint `/metrics` o exportador compatible disponible.
- Archivos: `backend/app.py`, `backend/monitoring.py`.
- Estimación: 2 SP

## 14. Performance - Benchmark y tuning
- Descripción:
  Escribir un script de benchmark que mida la latencia de procesamiento para imágenes de 1MB, 5MB y 10MB. Documentar resultados y recomendaciones.
- Criterios de aceptación:
  - Script ejecutable `ops/benchmark.py` con reportes de tiempos medios.
  - Informe `ops/benchmark-report.md` con conclusiones.
- Archivos: `ops/benchmark.py`, `ops/benchmark-report.md`.
- Estimación: 2 SP

## 15. Acceptance - Checklist de demo
- Descripción:
  Crear checklist de aceptación que cubra los criterios del documento de requisitos para la demo final y verificación por Product Owner.
- Criterios de aceptación:
  - Archivo `docs/acceptance-checklist.md` listo y aprobado por el equipo.
- Archivos: `docs/acceptance-checklist.md`.
- Estimación: 1 SP

---

## Prioridades y notas prácticas
- Recomiendo comenzar por las tareas 1, 3 y 6 (endpoint, procesamiento básico y componente de subida) en el primer sprint.
- Mantener el backend sin persistencia por diseño; cualquier necesidad de persistencia futura deberá pasar por revisiones de privacidad.
- Añadir pruebas automáticas antes de integrar la tarea 4 (auto-optimize) para facilitar validación.

Si quieres, puedo:
- Crear este fichero físicamente en la ruta solicitada (ya lo hice).
- Desglosar una historia concreta en tareas de menor granularidad (issues GitHub).
- Generar plantillas de PR y checklist de revisión de código.


