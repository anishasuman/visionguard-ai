# Architecture notes

*Designed and documented by Anisha.*

## Services

| Service | Port | Responsibility |
| --- | --- | --- |
| frontend (React + Vite, served by Nginx in Docker) | 5173 | Upload UI, preview, bounding-box overlay |
| backend (NestJS) | 3000 | API gateway, validation, history, Kafka events |
| cv-service (Python + FastAPI) | 8000 | Preprocessing, detector inference, NMS |
| kafka + zookeeper | 9092 | `detection.completed` event stream |

## Request flow

1. User selects an image in React; a local preview is shown immediately.
2. React sends `multipart/form-data` to `POST /detections/analyze`.
3. NestJS validates the file type and forwards it to the CV service.
4. The inference engine loads and resizes the image, runs the active
   detector, scales boxes back to original coordinates, filters by
   confidence, applies NMS and keeps the top 20 detections.
5. NestJS saves the record to in-memory history and publishes a Kafka event.
6. React draws boxes using percentage coordinates, so the overlay stays
   correct at any display size.

## Design choices for beginners

- **Demo detector by default:** the whole system runs on any laptop with no
  GPU, CUDA, or model download. Real YOLO is one env var away.
- **One detector interface:** `DemoDetector` and `YoloDetector` both extend
  `BaseDetector`, so the engine never changes when the model changes.
- **Kafka is optional locally:** with `KAFKA_ENABLED=false` the backend runs
  alone; Docker Compose turns it on with a real broker.
- **In-memory history:** keeps the first version simple; the service layer
  is the only place to change when adding a database.
