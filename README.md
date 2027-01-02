# VisionGuard AI — Smart Object Detection & Alert System

**Built by Anisha** · A fresher's end-to-end Computer Vision project

Hi, I'm Anisha. I built VisionGuard AI to learn how a real Computer Vision
product fits together — not just training a model in a notebook, but the
full journey: cleaning and annotating data, running inference from a
Python service, connecting it to a NestJS backend, showing results in
React, and publishing detection events to Kafka. I kept it
beginner-friendly on purpose, so every part is small, readable and easy
to explain.


A beginner-friendly, full-stack Computer Vision project built as separate
microservices. Upload an image in the React UI, the NestJS backend forwards
it to a Python inference service, detections are returned with bounding
boxes, and a `detection.completed` event is published to Apache Kafka.

It runs in **demo mode** with no GPU and no model download, and switches to
**real YOLO inference** with one environment variable.

![Sample output](sample-output/ui-preview.png)

Sample input, annotated output and JSON response are in `sample-output/`.
In demo mode every label is `object`; in YOLO mode you get real class
labels such as `person` and `car`.

New to the code? Start with [BEGINNER_CODE_GUIDE.md](BEGINNER_CODE_GUIDE.md) —
I explain every file there in simple words.

## Architecture

```mermaid
flowchart LR
    U[User] --> F[React Frontend :5173]
    F -->|POST /detections/analyze| B[NestJS Backend :3000]
    B -->|POST /predict| C[Python CV Service :8000]
    C --> D{Detector}
    D -->|MODEL_TYPE=demo| E[Background Detector]
    D -->|MODEL_TYPE=yolo| Y[YOLO via Ultralytics]
    B -->|detection.completed| K[Apache Kafka]
```

## Tech stack

| Area | Technology |
| --- | --- |
| Computer Vision | Python, YOLO (Ultralytics), ResNet18 (PyTorch), Pillow, NumPy |
| Inference engine | Custom OOP engine: preprocessing, confidence filtering, NMS, top-K heap, class counting |
| Backend | Node.js, NestJS, TypeScript, REST APIs |
| Frontend | React + Vite |
| Messaging | Apache Kafka (`detection.completed` events) |
| DevOps | Docker, Docker Compose, Linux |

## Features

- Image upload with live preview and bounding-box overlay
- Object label, confidence score, box coordinates, object counts, inference time
- Pluggable detectors behind one interface: `DemoDetector` and `YoloDetector`
- Dataset cleaning: corrupted/duplicate image removal, YOLO label validation,
  train/validation split
- Training scripts for YOLO detection and ResNet18 classification
- Precision/recall evaluation script (IoU-based matching)
- Detection history API and Kafka event publishing
- Unit tests for the detector, IoU and NMS

## How this maps to the job description

| JD requirement | Where it is in this project |
| --- | --- |
| Python programming | `cv-service/` (FastAPI service + scripts) |
| YOLO model training | `cv-service/scripts/train_yolo.py` |
| ResNet architectures | `cv-service/scripts/train_resnet.py` |
| CV inference engine | `cv-service/app/inference.py`, `detectors.py` |
| OOP concepts | `BaseDetector` abstraction, `InferenceEngine`, `Detection` dataclass |
| DSA in Python | BFS connected components, heap top-K, hash-map counting, NMS |
| Data cleaning / preprocessing / annotation | `scripts/prepare_dataset.py`, `app/preprocessing.py`, `data/README.md` |
| Node.js + NestJS | `backend/` |
| Microservices / distributed systems | Separate frontend, backend and CV services over REST + Kafka events |
| Apache Kafka | `backend/src/detections/kafka.service.ts`, `docker-compose.yml` |
| Docker + Linux | One Dockerfile per service + `docker-compose.yml` |
| React | `frontend/` |

## Run it — easiest way (Docker)

```bash
docker compose up --build
```

Then open:

- Frontend: http://localhost:5173
- Backend health: http://localhost:3000/health
- CV service health: http://localhost:8000/health

## Deploy on Vercel

I added `vercel.json`, `api/analyze.py`, and a root `requirements.txt`
so the project can also deploy on Vercel:

1. Import this GitHub repo in Vercel (Add New → Project).
2. Keep the root directory as the repo root — `vercel.json` already
   tells Vercel to build the React frontend from `frontend/`.
3. Deploy. The site opens at your `*.vercel.app` link, and image
   analysis works through the Python serverless function.

One honest note: Vercel is serverless, so it cannot keep NestJS,
Kafka, and the CV service running all the time. The Vercel version
runs the React frontend plus my Python inference engine (demo
detector) as one serverless function. The full microservices
architecture — NestJS + Kafka + YOLO mode — runs with Docker, as
shown above. I kept both because deployment limits are also part of
real engineering. — Anisha

## Run it — manually (3 terminals)

**1. Python CV service**

```bash
cd cv-service
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**2. NestJS backend**

```bash
cd backend
npm install
npm run start:dev
```

**3. React frontend**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and upload an image. For the clearest demo-mode
result, use an image where objects stand out from a plain background.

## Switch to real YOLO inference

```bash
cd cv-service
pip install -r requirements-ml.txt
MODEL_TYPE=yolo YOLO_MODEL=yolov8n.pt uvicorn app.main:app --port 8000
```

The first run downloads the small YOLOv8n weights automatically.

## Train on your own dataset

1. Annotate images in YOLO format (see `cv-service/data/README.md`).
2. Clean and split the dataset:

```bash
cd cv-service
python scripts/prepare_dataset.py --input data/raw \
  --output data/processed --classes person car helmet
```

3. Train:

```bash
python scripts/train_yolo.py --data data/processed/dataset.yaml --epochs 30
```

4. Serve your trained weights:

```bash
MODEL_TYPE=yolo YOLO_MODEL=runs/visionguard-yolo/weights/best.pt \
  uvicorn app.main:app --port 8000
```

ResNet18 classification training is in `scripts/train_resnet.py`.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `http://localhost:3000/health` | Backend health |
| `POST` | `http://localhost:3000/detections/analyze` | Upload image (`file`) and analyze |
| `GET` | `http://localhost:3000/detections` | Recent detection history |
| `GET` | `http://localhost:8000/health` | CV service health |
| `GET` | `http://localhost:8000/model-info` | Active model details |
| `POST` | `http://localhost:8000/predict` | Direct inference (`file`) |

Example response:

```json
{
  "model": "demo-background-detector",
  "image": { "width": 640, "height": 480 },
  "detections": [
    { "label": "object", "confidence": 0.9, "x_min": 40, "y_min": 30, "x_max": 120, "y_max": 110 }
  ],
  "counts": { "object": 1 },
  "total": 1,
  "inference_ms": 12.4
}
```

## Tests

```bash
cd cv-service
python -m pytest tests -q
```

## Project structure

```text
visionguard-ai/
  frontend/          React + Vite UI
  backend/           NestJS API + Kafka producer
  cv-service/
    app/             FastAPI app, detectors, inference engine, preprocessing
    scripts/         dataset prep, YOLO training, ResNet training, evaluation
    data/            annotation guide + example dataset.yaml
    tests/           pytest unit tests
  docs/              architecture notes
  docker-compose.yml frontend + backend + CV service + Kafka + Zookeeper
```

## Future improvements

- Webcam / RTSP live-stream detection
- PostgreSQL storage for detection history
- Alert rules (for example: "person without helmet") with email/WhatsApp alerts
- Model export to ONNX for faster CPU inference
- Authentication and role-based access


---

Made with curiosity by **Anisha** — feedback and suggestions are welcome.
