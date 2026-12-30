"""
My inference engine. (Written by Anisha.)

"Inference" simply means: using a model to get a prediction.

My engine does these steps in order:
1. Load the image and check it is valid.
2. Make the image smaller (max 640px) so detection is fast.
3. Run the detector (demo detector or YOLO).
4. Remove weak detections (low confidence).
5. Remove duplicate boxes with NMS.
6. Keep only the top 20 detections.
7. Count objects per label, e.g. {"person": 2, "car": 1}.
8. Return everything as a dictionary (which becomes JSON).
"""

import heapq
import time
from collections import Counter

from .detectors import BaseDetector
from .models import Detection
from .preprocessing import load_image, resize_for_inference


def iou(box_a: Detection, box_b: Detection) -> float:
    """
    IoU = Intersection over Union.

    It tells how much two boxes overlap.
    1.0 means both boxes are exactly the same.
    0.0 means they do not overlap at all.
    """
    # The overlapping rectangle:
    x_min = max(box_a.x_min, box_b.x_min)
    y_min = max(box_a.y_min, box_b.y_min)
    x_max = min(box_a.x_max, box_b.x_max)
    y_max = min(box_a.y_max, box_b.y_max)

    overlap_width = max(0, x_max - x_min)
    overlap_height = max(0, y_max - y_min)
    intersection = overlap_width * overlap_height

    union = box_a.area + box_b.area - intersection
    if union == 0:
        return 0.0
    return intersection / union


def non_max_suppression(detections, iou_threshold=0.45):
    """
    NMS in simple words:
    A model often gives 2-3 boxes for the same object.
    NMS keeps the box with the highest confidence
    and removes the other overlapping boxes.
    """
    # Step 1: sort boxes, highest confidence first.
    ordered = sorted(detections, key=lambda d: d.confidence, reverse=True)

    kept = []
    for candidate in ordered:
        # Step 2: keep this box only if it does not heavily overlap
        # a box we already kept (of the same label).
        is_duplicate = False
        for chosen in kept:
            same_label = candidate.label == chosen.label
            overlaps_a_lot = iou(candidate, chosen) >= iou_threshold
            if same_label and overlaps_a_lot:
                is_duplicate = True
                break

        if not is_duplicate:
            kept.append(candidate)

    return kept


def top_k(detections, k=20):
    """Return only the k most confident detections (using a heap)."""
    if k <= 0:
        return []
    return heapq.nlargest(k, detections, key=lambda d: d.confidence)


class InferenceEngine:
    """Connects preprocessing + detector + filtering in one place."""

    def __init__(
        self,
        detector: BaseDetector,
        confidence_threshold: float = 0.35,
        max_image_size: int = 640,
        max_detections: int = 20,
    ):
        self.detector = detector
        self.confidence_threshold = confidence_threshold
        self.max_image_size = max_image_size
        self.max_detections = max_detections

    def predict(self, image_bytes: bytes) -> dict:
        start_time = time.perf_counter()

        # Step 1 and 2: load the image, then resize it for speed.
        original_image = load_image(image_bytes)
        small_image, scale_x, scale_y = resize_for_inference(
            original_image, self.max_image_size
        )

        # Step 3: run the detector on the small image.
        raw_detections = self.detector.detect(small_image)

        # Step 4: remove weak detections, and convert box coordinates
        # back to the original (big) image size.
        good_detections = []
        for detection in raw_detections:
            if detection.confidence < self.confidence_threshold:
                continue
            good_detections.append(
                Detection(
                    label=detection.label,
                    confidence=detection.confidence,
                    x_min=int(detection.x_min * scale_x),
                    y_min=int(detection.y_min * scale_y),
                    x_max=int(detection.x_max * scale_x),
                    y_max=int(detection.y_max * scale_y),
                )
            )

        # Step 5 and 6: remove duplicate boxes, keep the top 20.
        final_detections = top_k(
            non_max_suppression(good_detections), self.max_detections
        )

        # Step 7: count labels, e.g. {"object": 3}.
        counts = dict(Counter(d.label for d in final_detections))

        # Step 8: prepare the final answer.
        inference_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "model": self.detector.name,
            "image": {
                "width": original_image.width,
                "height": original_image.height,
            },
            "detections": [d.to_dict() for d in final_detections],
            "counts": counts,
            "total": len(final_detections),
            "inference_ms": inference_ms,
        }
