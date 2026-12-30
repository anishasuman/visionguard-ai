"""
Beginner note (Anisha):
These are my unit tests. They check 2 things:
1. my demo detector finds an object in a sample image,
2. IoU and NMS remove duplicate boxes correctly.
Run them with: python -m pytest tests -q
"""

from io import BytesIO

from PIL import Image, ImageDraw

from app.detectors import DemoDetector
from app.inference import InferenceEngine, iou, non_max_suppression
from app.models import Detection


def sample_image_bytes() -> bytes:
    image = Image.new("RGB", (200, 160), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((40, 30, 120, 110), fill="black")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def test_demo_detector_finds_object():
    result = InferenceEngine(DemoDetector()).predict(sample_image_bytes())
    assert result["total"] == 1
    box = result["detections"][0]
    assert box["x_min"] <= 45 and box["y_min"] <= 35
    assert box["x_max"] >= 115 and box["y_max"] >= 105


def test_iou_and_nms():
    a = Detection("person", 0.9, 0, 0, 100, 100)
    b = Detection("person", 0.8, 5, 5, 105, 105)
    c = Detection("car", 0.7, 5, 5, 105, 105)
    assert iou(a, b) > 0.8
    kept = non_max_suppression([a, b, c])
    assert [d.label for d in kept] == ["person", "car"]
