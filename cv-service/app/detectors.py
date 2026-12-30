"""
This file contains the two object detectors. (Written by Anisha.)

Simple idea:
- BaseDetector is the parent class. It only says:
  "every detector must have a detect(image) method."
- DemoDetector is my simple detector. It needs no GPU and no model file.
  It finds the parts of the image that look different from the background.
- YoloDetector is the real YOLO model. It gives labels like person/car.

Interview line:
"I used one common interface for both detectors, so I can switch from
demo mode to YOLO mode without changing the rest of my code.
This is polymorphism, an OOP concept."
"""

from abc import ABC, abstractmethod
from collections import deque

import numpy as np
from PIL import Image

from .models import Detection


class BaseDetector(ABC):
    """Parent class for all detectors."""

    name = "base"

    @abstractmethod
    def detect(self, image: Image.Image) -> list[Detection]:
        """Take an image, return a list of detected objects."""
        raise NotImplementedError


class DemoDetector(BaseDetector):
    """
    My simple background-difference detector.

    How it works, step by step:
    1. Guess the background colour from the 4 corners of the image.
    2. Mark every pixel that is very different from the background.
    3. Group nearby marked pixels together using BFS (a queue).
       Each group is one object.
    4. Draw an imaginary box around each group. That box is the detection.
    """

    name = "demo-background-detector"

    def __init__(self, threshold: int = 35):
        # How different a pixel must be from the background to count.
        self.threshold = threshold

    def detect(self, image: Image.Image) -> list[Detection]:
        pixels = np.asarray(image).astype(np.int16)
        height, width = pixels.shape[:2]

        # Step 1: background colour = average colour of the 4 corners.
        corners = [pixels[0, 0], pixels[0, -1], pixels[-1, 0], pixels[-1, -1]]
        background = np.median(np.array(corners), axis=0)

        # Step 2: mask[y][x] is True when that pixel is not background.
        difference = np.max(np.abs(pixels - background), axis=2)
        mask = difference > self.threshold

        # Step 3: visit pixels one by one and group connected pixels.
        visited = np.zeros((height, width), dtype=bool)
        detections = []

        for y in range(height):
            for x in range(width):
                if mask[y, x] and not visited[y, x]:
                    box = self._collect_one_object(mask, visited, x, y)
                    # Ignore very small groups, they are usually noise.
                    if box is not None and box.area >= 40:
                        detections.append(box)

        return detections

    def _collect_one_object(self, mask, visited, start_x, start_y):
        """BFS: starting from one pixel, collect all connected pixels."""
        height, width = mask.shape
        queue = deque()
        queue.append((start_x, start_y))
        visited[start_y, start_x] = True

        x_min = x_max = start_x
        y_min = y_max = start_y
        pixel_count = 0

        while queue:
            x, y = queue.popleft()
            pixel_count += 1

            # Grow the box so it covers every pixel of this object.
            x_min = min(x_min, x)
            x_max = max(x_max, x)
            y_min = min(y_min, y)
            y_max = max(y_max, y)

            # Check the 4 neighbours: right, left, down, up.
            neighbours = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            for nx, ny in neighbours:
                inside_image = 0 <= nx < width and 0 <= ny < height
                if inside_image and mask[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    queue.append((nx, ny))

        # Confidence: a solid, filled box means we are more sure.
        box_area = (x_max - x_min + 1) * (y_max - y_min + 1)
        fill_ratio = pixel_count / box_area
        confidence = min(0.95, 0.55 + fill_ratio * 0.4)

        return Detection(
            label="object",
            confidence=confidence,
            x_min=x_min,
            y_min=y_min,
            x_max=x_max,
            y_max=y_max,
        )


class YoloDetector(BaseDetector):
    """
    Real YOLO detection using the Ultralytics library.

    Before using it, install the ML packages:
        pip install -r requirements-ml.txt
    Then run the service with MODEL_TYPE=yolo.
    """

    name = "yolo"

    def __init__(self, model_path: str = "yolov8n.pt", confidence: float = 0.35):
        try:
            from ultralytics import YOLO
        except ImportError as error:
            raise RuntimeError(
                "Ultralytics is not installed. "
                "Run: pip install -r requirements-ml.txt"
            ) from error

        self.model = YOLO(model_path)  # load the model weights
        self.confidence = confidence

    def detect(self, image: Image.Image) -> list[Detection]:
        # Ask YOLO to find objects in the image.
        results = self.model.predict(
            image, conf=self.confidence, verbose=False
        )

        detections = []
        for result in results:
            for box in result.boxes:
                # box.xyxy = [x_min, y_min, x_max, y_max]
                x_min, y_min, x_max, y_max = box.xyxy[0].tolist()
                class_id = int(box.cls[0])

                detections.append(
                    Detection(
                        label=str(result.names[class_id]),  # e.g. "person"
                        confidence=float(box.conf[0]),
                        x_min=int(x_min),
                        y_min=int(y_min),
                        x_max=int(x_max),
                        y_max=int(y_max),
                    )
                )
        return detections
