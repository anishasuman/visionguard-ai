"""
Beginner note (Anisha):
This is the entry point of my Python service (FastAPI).
It exposes 3 simple APIs:
  GET  /health     -> is the service running?
  GET  /model-info -> which model is active?
  POST /predict    -> upload an image, get detections back.
MODEL_TYPE decides the detector: "demo" (default) or "yolo".
"""

import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .detectors import DemoDetector, YoloDetector
from .inference import InferenceEngine
from .preprocessing import InvalidImageError

MODEL_TYPE = os.getenv("MODEL_TYPE", "demo").lower()
CONFIDENCE = float(os.getenv("CONFIDENCE_THRESHOLD", "0.35"))

if MODEL_TYPE == "yolo":
    detector = YoloDetector(
        model_path=os.getenv("YOLO_MODEL", "yolov8n.pt"), confidence=CONFIDENCE
    )
else:
    detector = DemoDetector()

engine = InferenceEngine(detector, confidence_threshold=CONFIDENCE)
app = FastAPI(title="VisionGuard CV Service", version="1.0.0", description="Object-detection inference service built by Anisha.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "cv-service", "model": detector.name}


@app.get("/model-info")
def model_info():
    return {
        "model_type": MODEL_TYPE,
        "detector": detector.name,
        "confidence_threshold": CONFIDENCE,
        "supported_models": ["demo", "yolo (YOLOv8/YOLO11 via Ultralytics)"],
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if not (file.content_type or "").startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload an image file")
    try:
        return engine.predict(await file.read())
    except InvalidImageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
