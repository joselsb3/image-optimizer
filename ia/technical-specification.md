# Image Optimizer — Technical Specification

Version: 1.0.0

Author(s): José Luis Sánchez (proposed), equipo de desarrollo

Date: 2026-04-23

Abstract

Este documento técnico describe con detalle la arquitectura, diseño, requisitos, APIs, decisiones tecnológicas e instrucciones de implementación para el proyecto "Image Optimizer" — una aplicación web para optimizar imágenes (JPG/PNG) mediante compresión, conversión y redimensionado. Está dirigido a desarrolladores, arquitectos de software y operaciones (DevOps). El objetivo es ofrecer una especificación lista para implementación y extensible para futuras iteraciones.

---

Tabla de contenidos

- [Overview](#overview)
- [Requirements](#requirements)
  - [Functional Requirements](#functional-requirements)
  - [Non-functional Requirements](#non-functional-requirements)
  - [Prioritized User Stories](#prioritized-user-stories)
- [System Design](#system-design)
  - [High-level Architecture](#high-level-architecture)
  - [Component Details](#component-details)
  - [Deployment Architecture](#deployment-architecture)
- [Technologies Used](#technologies-used)
- [API Specification](#api-specification)
  - [POST /api/optimize](#post-apioptimize)
  - [Error Codes and Responses](#error-codes-and-responses)
- [Data Models and Storage](#data-models-and-storage)
- [Implementation Details](#implementation-details)
  - [Image Processing Algorithms](#image-processing-algorithms)
  - [Auto-optimize Algorithm (heuristic)](#auto-optimize-algorithm-heuristic)
  - [Memory and Concurrency Considerations](#memory-and-concurrency-considerations)
- [Deployment Plan](#deployment-plan)
  - [CI/CD](#cicd)
  - [Hosting and Scaling](#hosting-and-scaling)
  - [Monitoring and Logging](#monitoring-and-logging)
- [Testing Plan](#testing-plan)
- [Security Considerations](#security-considerations)
- [Performance Considerations](#performance-considerations)
- [Appendices](#appendices)
  - [Glossary](#glossary)
  - [References](#references)

---

## Overview

Purpose

Image Optimizer permite a los usuarios subir una única imagen (JPG/PNG) y obtener una versión optimizada mediante compresión, conversión de formato y/o redimensionado. El procesamiento se realiza en el backend (Flask) usando OpenCV para las transformaciones de imagen; la interfaz es una aplicación React que consume la API.

Scope

- Soporta subida de una imagen por petición (hasta 10 MB).
- Ofrece modo manual (slider de calidad) y modo automático (heurístico que balancea calidad/tamaño).
- No mantiene almacenamiento persistente de imágenes (stateless processing).
- Se diseña para uso interno y público con escalado horizontal.

Audiencia y escenarios de uso

- Developers: implementar y mantener la aplicación.
- DevOps: desplegar y escalar el servicio.
- Graphic Department: optimizar imágenes para producción.
- External users: uso público simple para reducir peso de imágenes web.

Casos de uso típicos

- Un diseñador sube una PNG de 4 MB, la convierte a JPG y reduce a 1920x1080 para web.
- Un usuario usa el modo automático para obtener la mejor relación calidad/tamaño sin ajustar parámetros.

---

## Requirements

### Functional Requirements

1. Upload single image (JPG/JPEG, PNG), max 10 MB.
2. Validate file type and size on client and server.
3. Compression with configurable quality (0–100).
4. Automatic optimization mode to pick the best configuration.
5. Format conversion (PNG ↔ JPG), handling transparency.
6. Image resizing (max width/height; maintain aspect ratio).
7. Side-by-side preview (original vs optimized) in frontend.
8. Download optimized result.
9. Backend exposes REST API for processing; no persistent storage of images.
10. Meaningful error messages and HTTP status codes.

### Non-Functional Requirements

- Performance: processing target < 3s for typical 10MB images in reference environment.
- Scalability: backend stateless to allow horizontal scaling.
- Security: server-side validation, reject malicious files, TLS enforced in production.
- Reliability: graceful error handling and retries on transient failures.
- Usability: responsive UI for desktop/tablet and progress feedback.

### Prioritized User Stories (Developer-focused)

1. As a user, I want to upload a single JPG or PNG image up to 10 MB, so that I can optimize the image through the web application. (High)
2. As a user, I want to drag-and-drop or select a file from my device, so that uploading an image is quick and convenient. (High)
3. As a user, I want the system to validate file type and size before processing, so that invalid or oversized files are rejected early. (High)
4. As a user, I want to adjust compression via a quality slider (0–100), so that I can balance file size and visual quality. (Medium)
5. As a user, I want an automatic optimization mode, so that the system chooses the best compression settings for me. (Medium)
6. As a user, I want to convert image formats between PNG and JPG, so that I can obtain the most suitable format for my use case. (Medium)
7. As a user, I want to resize the image (reduce resolution), so that I can decrease dimensions to meet target requirements. (Medium)
8. As a user, I want to see the original and optimized images side-by-side, so that I can compare visual differences before downloading. (Low)
9. As a user, I want to download the optimized image, so that I can use the resulting file locally or in production. (High)
10. As a user, I want the backend to process images via an API endpoint and return image data without persistent storage, so that my images are not retained on the server. (High)

Benchmarks and compliance

- Target processing latency: < 3s for 10 MB typical image on a reference VM (4 vCPU, 8 GB RAM).
- Rate limiting: configurable (e.g., 60 req/min per IP) to avoid abuse.
- No formal compliance standards required initially; follow OWASP and data protection best practices.

---

## System Design

### High-level Architecture

El sistema tiene 3 capas principales:

- Frontend: React SPA que gestiona la UX y comunicación con la API.
- Backend: Flask REST API que valida peticiones y orquesta operaciones de procesamiento.
- Processing: Módulo en Python que usa OpenCV (+ Pillow cuando sea necesario) para manipular imágenes en memoria.

Arquitectura en ASCII:

  [Client Browser]
        |
        | HTTPS
        v
  [React App - SPA]
        |
        | POST /api/optimize (multipart/form-data)
        v
  [Load Balancer] -> [Flask API Instances (Gunicorn)]
                          |
                          v
                 [Processing Module (OpenCV)]
                          |
                          v
               (returns image bytes) -> Flask streams response

Comentarios:
- Flask remains stateless; processing happens per request in memory.
- For heavy workloads, a worker queue (Celery/RQ) can offload long-running jobs; for current scope synchronous processing is primary.

### Component Details

Frontend (React)

- Responsibilities:
  - File selection/drag-drop.
  - Client-side validation of MIME/size.
  - UI controls: quality slider, autoOptimize toggle, format select, width/height inputs.
  - Preview original image and optimized result.
  - Upload/Download orchestration and progress UI.

- Important files/entry points (sugeridos):
  - `frontend/src/components/ImageUploader.jsx`
  - `frontend/src/components/ImageResult.jsx`
  - `frontend/src/services/api.js` (encapsula llamadas HTTP)

Backend (Flask)

- Responsibilities:
  - Expose `/api/optimize`.
  - Validate uploads (size/MIME).
  - Call processing module and return binary response.
  - Logging, metrics and error handling.

- Important files/entry points (sugeridos):
  - `backend/app.py` (Flask app, routes)
  - `backend/processing.py` (OpenCV wrapper)
  - `backend/utils/validation.py` (MIME/size helpers)
  - `backend/monitoring.py` (metrics/exporter)

Processing Module (OpenCV + Pillow)

- Responsibilities:
  - Implement compress, convert, resize operations.
  - Implement auto-optimize heuristic.
  - Ensure operations are memory-efficient and thread-safe.

- Important functions:
  - `compress_image(image_bytes, quality, target_format) -> bytes`
  - `convert_format(image, target_format) -> image_object`
  - `resize_image(image, max_width, max_height) -> image_object`
  - `auto_optimize(image_bytes, constraints) -> (bytes, params)`

### Deployment Architecture

- Local dev: `docker-compose` with services: frontend (Node), backend (Flask), optional reverse proxy (nginx).
- Production: containers orchestrated via Kubernetes or container service. Load balancer routes traffic to multiple Flask instances behind Gunicorn (configurable workers). Optional autoscaling based on CPU/memory.

Deployment diagram (simplified):

  [Internet] -> [CDN / TLS Termination] -> [Load Balancer]
                                         -> [Kubernetes / AutoScale Group]
                                            -> [Flask Pods (Gunicorn + workers)]
                                            -> [Optional Worker Pods (Celery) backed by Redis]

Notes:
- No persistent DB required. If logging/metrics are stored, consider external storage (Elasticsearch, Prometheus TSDB).

---

## Technologies Used

- Python 3.11+: Backend and processing module.
  - Reason: modern features, performance and broad library support.

- Flask: lightweight REST API.
  - Reason: quick to develop, flexible routing, simple to containerize.
  - Trade-offs: Single-threaded by default; use Gunicorn for production concurrency.

- OpenCV (opencv-python): image manipulation (resize, color conversion).
  - Reason: high-performance operations on arrays; well-tested.
  - Trade-offs: handling PNG transparency sometimes easier with Pillow; both will be used when appropriate.

- Pillow: supplementary image format handling and conversion (transparency blending).
  - Reason: convenient for alpha channel composition and saving with options.

- React (18+): Frontend SPA.
  - Reason: component-driven UI, good ecosystem for drag-and-drop and build tooling.

- Axios or fetch API: HTTP client in frontend.

- Docker / docker-compose: containerization for dev and prod images.

- Gunicorn + gevent/uvicorn workers: production-ready Python WSGI server (tune worker class for concurrency).

- pytest + pytest-cov: Python testing.

- Jest / React Testing Library: Frontend testing.

- Prometheus + Grafana: monitoring and dashboards.

- GitHub Actions: CI/CD pipeline.

- (Optional) Celery + Redis: for offloading long-running jobs if asynchronous processing required.

---

## API Specification

All endpoints require HTTPS in production and should be behind TLS termination (CDN or load balancer). The API is stateless and returns image bytes directly for successful optimization.

Base URL (example):

`https://api.example.com` or in dev `http://localhost:5000`

### POST /api/optimize

Description: procesa una imagen y devuelve el resultado optimizado.

Request

- Method: POST
- Content-Type: multipart/form-data
- Body fields:
  - `file` (required): image file (JPG/PNG) max 10 MB.
  - `quality` (optional, int): 0–100, applies to JPG output. Default: 85.
  - `autoOptimize` (optional, bool): if true, backend ignores `quality` and applies heuristic. Default: false.
  - `targetFormat` (optional, string): `jpeg` or `png`. If omitted, preserve original format. Default: original.
  - `maxWidth` (optional, int): if present, resize to fit width maintaining aspect ratio.
  - `maxHeight` (optional, int): if present, resize to fit height maintaining aspect ratio.

Example (curl):

```bash
curl -X POST \
  -F "file=@/path/to/image.png" \
  -F "quality=80" \
  -F "targetFormat=jpeg" \
  http://localhost:5000/api/optimize --output optimized.jpg
```

Response

- Success (200 OK):
  - If the client requests a binary image: the response `Content-Type` will be `image/jpeg` or `image/png` and the body will be the image bytes.
  - The server may include headers: `X-Original-Size`, `X-Optimized-Size`, `X-Optimization-Params` (JSON-encoded short summary).

- Error responses (application/json):
  - 400 Bad Request: invalid parameters or missing file.
  - 413 Payload Too Large: file exceeds 10 MB.
  - 415 Unsupported Media Type: not JPG/PNG.
  - 500 Internal Server Error: processing error.

Example success response headers:

```
Content-Type: image/jpeg
X-Original-Size: 3456789
X-Optimized-Size: 1234567
X-Optimization-Params: {"format":"jpeg","quality":80}
```

Notes

- The response strategy simplifies integration for the frontend: a single request returns optimized bytes ready for download or preview.
- Alternatively the API may return JSON with base64-encoded image; prefer binary streaming for efficiency.

### Error Codes and Responses

Standard JSON error body:

```json
{
  "error": "Human friendly message",
  "code": "ERROR_IDENTIFIER",
  "details": { ... optional ... }
}
```

Common error identifiers:
- `INVALID_FILE_TYPE` (415)
- `FILE_TOO_LARGE` (413)
- `MISSING_FILE` (400)
- `PROCESSING_ERROR` (500)
- `RATE_LIMIT_EXCEEDED` (429)

---

## Data Models and Storage

This project is intentionally stateless for image content. No user accounts or persistent image storage are used in the current scope.

Transient data

- Images are held in memory buffers during processing and sent back in the HTTP response.
- Logs and metrics may be stored externally (Elasticsearch, Prometheus, whatever the ops team requires).

If future requirements require persistence, suggested schema (relational) for image metadata only:

- images(metadata):
  - id (uuid)
  - original_filename (string)
  - original_size_bytes (int)
  - optimized_size_bytes (int)
  - format_original (string)
  - format_optimized (string)
  - quality_used (int)
  - created_at (timestamp)

Rationale: only metadata, not binary image content.

---

## Implementation Details

### Image Processing Algorithms

- Resize: use OpenCV `cv2.resize()` with interpolation `cv2.INTER_AREA` for downscaling.
- Color conversion: use `cv2.cvtColor()` to ensure correct color spaces.
- Compression (JPEG): Use OpenCV or Pillow to encode to JPEG with quality parameter. For PNG, use appropriate compression level.
- Transparency handling (PNG -> JPEG): composite over configurable background color (default white) using Pillow or manual alpha blend with numpy arrays.

Pseudocode for JPEG compression (in Python):

```python
# image_bytes: bytes
from io import BytesIO
import cv2
import numpy as np
from PIL import Image

# load image into numpy BGR using OpenCV
nparr = np.frombuffer(image_bytes, np.uint8)
img = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
# handle alpha
if img.shape[2] == 4:
    # convert to RGBA via PIL for comfortable alpha handling
    pil = Image.open(BytesIO(image_bytes)).convert("RGBA")
    background = Image.new("RGB", pil.size, (255,255,255))
    background.paste(pil, mask=pil.split()[3])
    output = BytesIO()
    background.save(output, format='JPEG', quality=quality)
    optimized_bytes = output.getvalue()
else:
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
    success, buf = cv2.imencode('.jpg', img, encode_param)
    optimized_bytes = buf.tobytes()
```

### Auto-optimize Algorithm (heuristic)

Goal: producir una imagen con el mejor balance entre tamaño y calidad sin probar todas las combinaciones exhaustivamente.

Approach:

1. Define a small candidate set for quality levels, e.g., [95, 85, 75, 65, 50].
2. For each candidate quality, encode image and compute a similarity metric (SSIM) vs original.
3. Score = alpha * (1 - normalized_size) + beta * normalized_SSIM, tune alpha/beta (e.g., alpha=0.6, beta=0.4) to prefer size savings.
4. Select candidate with highest score that meets minimal SSIM threshold (e.g., SSIM >= 0.95 for lossy acceptable) or fallback to highest SSIM if none meet threshold.
5. Limit number of encodings (e.g., max 5) to bound latency.

Pseudocode:

```python
from skimage.metrics import structural_similarity as ssim

candidates = [95, 85, 75, 65, 50]
scores = []
for q in candidates:
    optimized = compress_image(original_bytes, q, 'jpeg')
    size = len(optimized)
    similarity = ssim(original_gray, optimized_gray)
    normalized_size = 1 - (size / original_size)
    normalized_ssim = (similarity - min_ssim) / (1 - min_ssim)
    score = 0.6 * normalized_size + 0.4 * normalized_ssim
    scores.append((score, q, optimized))
# pick best score
best = max(scores, key=lambda x: x[0])
```

Notes:
- Use grayscale conversion for SSIM to reduce compute.
- Use a small downscaled version for SSIM computation to accelerate evaluation.

### Memory and Concurrency Considerations

- Use in-memory buffers (BytesIO) and release references promptly to allow GC.
- Avoid global mutable state in the processing module to be thread-safe.
- For high concurrency, run multiple Gunicorn worker processes (one per CPU core) rather than relying on threads if using CPU-bound operations (OpenCV is CPU-bound).
- Alternatively use worker pool (process pool) to parallelize encoding tasks inside a single request if beneficial.

---

## Deployment Plan

### CI/CD

- GitHub Actions workflow: linters (flake8, eslint), unit tests (pytest, jest), build images (Docker), and push images to registry (optional on merge to main).
- Protect `main` branch; require PR reviews and passing CI.

Example pipeline stages:
1. Checkout
2. Install dependencies (backend: pip install -r requirements.txt; frontend: npm install)
3. Lint (backend and frontend)
4. Run unit tests and coverage
5. Build Docker images
6. Push images (on protected branches or tags)

### Hosting and Scaling

- Containerize backend and frontend.
- Run behind a load balancer.
- Use autoscaling policies: scale based on CPU, memory, or custom metrics (e.g., request latency).
- For long-running jobs, introduce Celery + Redis and separate worker pods.

### Monitoring and Logging

- Collect metrics: request count, latency, size in/out, error rates. Expose `/metrics` for Prometheus.
- Structured logs with request id, timestamp, level, message, and context (original filename, sizes).
- Use Grafana dashboards for latency and error trends.

---

## Testing Plan

Testing levels

- Unit tests: `processing.py` functions, validation utilities. Use `pytest` and mocks for file inputs.
- Integration tests: spin a test Flask server and call `/api/optimize` with sample images; verify status codes and response headers.
- Frontend tests: component tests for `ImageUploader` and `ImageResult` with Jest + React Testing Library.
- End-to-end: Playwright or Cypress to exercise upload, processing and download flows.

Acceptance criteria

- All unit tests pass and coverage threshold for processing module >= 80%.
- Integration tests for API endpoints pass.
- Manual acceptance testing checklist satisfied (see `docs/acceptance-checklist.md`).

Test data

- Provide representative images: landscape JPG 1MB, PNG with transparency 4MB, large JPG 10MB.

Automated test runs

- Run test suite in CI on every PR. Fail PRs on test failures.

---

## Security Considerations

Potential vulnerabilities

- Malicious files disguised as images.
- Denial of Service via large or many concurrent uploads.
- Code injection in metadata fields.

Mitigations

- Strict server-side validation of MIME type (using python-magic or equivalent) and file signatures.
- Enforce max file size (10 MB) at reverse proxy/load balancer and application level.
- Rate limiting per IP (e.g., 60 rpm) and request throttling.
- Run service containers with least privileges; apply network segmentation.
- Use HTTPS/TLS for all communications; set secure headers (CSP, HSTS).
- Sanitize and limit headers and metadata returned to the client.
- Monitor for anomalies and implement alerting on error spikes.

Secure coding practices

- Validate all inputs, avoid eval/exec on user-supplied data.
- Use prepared statements for any potential DB interaction (not in scope currently).
- Dependency management and regular vulnerability scans (GitHub Dependabot).

---

## Performance Considerations

Optimization techniques

- Prefer using OpenCV for CPU-optimized operations; offload heavy tasks to worker processes if needed.
- Use streaming responses and avoid unnecessary copies of image bytes.
- Limit the number of candidate encodings in `auto_optimize`.
- Use caching for repeated requests (if same image/hash and params) with TTL.

Benchmarking tools

- `locust` for load testing.
- `py-spy` / `cProfile` for Python profiling.
- `ab` or `hey` for simple HTTP load tests.

Tuning recommendations

- Gunicorn worker formula: `workers = (2 x cores) + 1` as starting point; measure and adjust.
- Consider using smaller instance types with autoscaling rather than a single large VM for cost-effectiveness.

---

## Appendices

### Glossary

- SSIM: Structural Similarity Index.
- PSNR: Peak Signal-to-Noise Ratio.
- CDN: Content Delivery Network.
- SPA: Single Page Application.

### References

- OpenCV docs: https://opencv.org/
- Pillow docs: https://pillow.readthedocs.io/
- Flask docs: https://flask.palletsprojects.com/
- OWASP Top 10: https://owasp.org/
- skimage SSIM: https://scikit-image.org/

---

## Next steps & clarifying questions

1. ¿Deseas que incluya diagramas mermaid o imágenes SVG en el repositorio para las arquitecturas? (puedo generarlos y añadirlos).
2. ¿Prefieres que la API devuelva siempre bytes binarios o que soporte una opción `responseType=json` con base64 para integraciones específicas?
3. ¿Hacemos la implementación síncrona por ahora y dejamos Celery como opción futura? (recomendado)

Por favor responde a estas preguntas para que pueda ajustar la especificación y generar diagramas/artefactos adicionales si lo deseas.

