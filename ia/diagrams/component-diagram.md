# Component Diagram — Image Optimizer

Below is a component diagram in Mermaid format that illustrates the main components of the Image Optimizer system and the primary data flows between them.

```mermaid
flowchart LR
  %% Client side
  subgraph Client[Client / Frontend]
    direction TB
    Browser["Client Browser<br/>(React SPA)"]
  end

  CDN["CDN / Static Hosting<br/>(S3 / Cloudfront or similar)"]

  %% Edge
  LB["Load Balancer / API Gateway"]

  %% Cluster
  subgraph Cluster[Kubernetes / Container Hosts]
    direction TB
    APIPod["Flask API<br/>(Gunicorn + Flask)"]
    Validation["Validation Utils<br/>(MIME, size, signatures)"]
    Processing["Processing Module<br/>(OpenCV + Pillow)"]
    Celery["Optional: Celery Workers"]
    Redis["Redis (Queue)"]
    APIPod -->|"validate request"| Validation
    Validation -->|"pass file bytes"| Processing
    Processing -->|"optimized bytes"| APIPod
    APIPod -->|"response (image bytes + headers)"| LB

    %% Optional async flow
    APIPod -->|"enqueue long job"| Redis
    Redis -->|"job"| Celery
    Celery -->|"process"| Processing
    Celery -->|"store metrics/logs"| Prom
  end

  %% Observability and storage
  Prom["Prometheus<br/>(metrics)"]
  Graf["Grafana<br/>(dashboard)"]
  ES["Elasticsearch / Log Storage"]
  Kib["Kibana"]

  %% Arrows between infra
  APIPod -->|"metrics / telemetry"| Prom
  Processing -->|"metrics"| Prom
  APIPod -->|"structured logs"| ES
  ES --> Kib
  Prom --> Graf

  %% Data flows from client to services
  Browser -->|"GET static assets"| CDN
  Browser -->|"POST /api/optimize (multipart/form-data)"| LB
  LB -->|"route request"| APIPod
  LB -->|"serve static assets"| CDN
  LB -->|"TLS termination / rate limit"| APIPod

  %% Download / preview
  APIPod -->|"return optimized image"| Browser
  Browser -->|"display preview / download"| Browser

  %% Notes
  classDef infra fill:#f3f4f6,stroke:#e5e7eb;
  class Cluster,Prom,ES,Graf,Kib,CDN,LB infra;

```

Legend:
- Client/Frontend: React SPA running in user's browser; uploads images and downloads optimized result.
- CDN: Hosts static frontend assets; can cache responses or serve optimized images for repeated requests.
- Load Balancer / API Gateway: TLS termination, routing, rate limiting, and optionally auth.
- Flask API (Gunicorn): Receives requests, validates inputs and orchestrates processing.
- Validation Utils: Server-side file checks (MIME, magic bytes, size limits).
- Processing Module: Core image operations using OpenCV (+ Pillow for alpha handling) performed in-memory.
- Optional Celery Workers + Redis: For asynchronous/offloaded processing if required.
- Prometheus / Grafana and Elasticsearch / Kibana: Observability and log storage.

Notes:
- The diagram shows synchronous flow as primary; an optional asynchronous path via Redis/Celery is included for scalability.
- All image payloads are processed in-memory; by design the system does not persist image binaries to disk or DB.

If you want, I can:
- Insert the Mermaid diagram directly into `technical-specification.md` under the System Design section.
- Generate an SVG/PDF export of the diagram and add it to the `diagrams/` folder.
- Produce a simplified PNG for documentation pages.
