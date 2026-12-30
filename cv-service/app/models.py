"""
Beginner note (Anisha):
This file defines ONE detected object.
A detection = label + confidence + box coordinates.
Example: label="person", confidence=0.92, box from (10,20) to (80,160).
"""

from dataclasses import asdict, dataclass


@dataclass
class Detection:
    """One detected object. Coordinates are in original-image pixels."""

    label: str
    confidence: float
    x_min: int
    y_min: int
    x_max: int
    y_max: int

    @property
    def area(self) -> int:
        return max(0, self.x_max - self.x_min) * max(0, self.y_max - self.y_min)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["confidence"] = round(float(self.confidence), 4)
        return data
