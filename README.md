# VisionGuard AI — Smart Object Detection

**Built by Anisha**

Hi, I'm Anisha. I'm building VisionGuard AI step by step to learn how
Computer Vision works inside a real product.

## Day 1 — Computer Vision core

Today I built the Python inference service:

- `cv-service/app/detectors.py` — my simple demo detector + YOLO detector
- `cv-service/app/inference.py` — preprocessing, filtering, NMS, counting
- `cv-service/app/main.py` — FastAPI service with a `/predict` API
- `cv-service/tests/` — unit tests for the detector and NMS

Run it:

```bash
cd cv-service
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Next: training scripts, NestJS backend and Kafka events.

## Day 2 — Training + Backend

Today I added:

- Dataset cleaning and YOLO/ResNet training scripts
- NestJS backend that forwards images to the CV service
- Kafka `detection.completed` events
- Docker Compose for the full backend stack

Next: React frontend and final documentation.
