# User Stories — Image Optimizer (SCRUM)

Este documento contiene las historias de usuario en formato SCRUM orientadas a desarrolladores. Cada historia está redactada en la forma: "As a user, I want to ..., so that ...".

## Historias de usuario

1. As a user, I want to upload a single JPG or PNG image up to 10 MB, so that I can optimize the image through the web application.
2. As a user, I want to drag-and-drop or select a file from my device, so that uploading an image is quick and convenient.
3. As a user, I want the system to validate file type and size before processing, so that invalid or oversized files are rejected early.
4. As a user, I want to adjust compression via a quality slider (0–100), so that I can balance file size and visual quality.
5. As a user, I want an automatic optimization mode, so that the system chooses the best compression settings for me.
6. As a user, I want to convert image formats between PNG and JPG, so that I can obtain the most suitable format for my use case.
7. As a user, I want to resize the image (reduce resolution), so that I can decrease dimensions to meet target requirements.
8. As a user, I want to see the original and optimized images side-by-side, so that I can compare visual differences before downloading.
9. As a user, I want to download the optimized image, so that I can use the resulting file locally or in production.
10. As a user, I want the backend to process images via an API endpoint and return image data without persistent storage, so that my images are not retained on the server.
11. As a user, I want meaningful error messages when processing fails, so that I understand and can correct upload or processing issues.
12. As a user, I want server-side validation and malicious file rejection, so that the service is secure and resilient to threats.
13. As a user, I want the image processing to complete quickly (target < 3 seconds for typical 10 MB images), so that my workflow remains efficient.
14. As a user, I want the system designed to scale horizontally and handle high concurrent usage, so that the service remains available under public and internal load.
15. As a user, I want the UI to be simple, responsive and provide immediate feedback during upload and processing, so that the experience is usable on desktop and tablet devices.
16. As a user, I want clear API documentation and examples for the optimize endpoint, so that developers can integrate and test the service reliably.

---

## Notas para desarrolladores

- Estas historias están pensadas para ser desglosadas en tareas técnicas en el backlog (por ejemplo: endpoint Flask, módulo de procesamiento con OpenCV, componentes React, tests y CI/CD).
- Se recomienda añadir criterios de aceptación concretos y estimaciones de esfuerzo antes de asignarlas a un sprint.

