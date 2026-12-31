"""
Beginner note (Anisha):
This script checks how good my detections are.
Precision = out of all boxes I predicted, how many were correct?
Recall    = out of all real objects, how many did I find?
A prediction counts as correct when its IoU with the real box is >= 0.5.
"""
# python scripts/evaluate.py --ground-truth gt.json --predictions pred.json

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.inference import iou
from app.models import Detection


def load(path: str) -> list[Detection]:
    return [
        Detection(
            label=item["label"],
            confidence=float(item.get("confidence", 1.0)),
            x_min=int(item["x_min"]),
            y_min=int(item["y_min"]),
            x_max=int(item["x_max"]),
            y_max=int(item["y_max"]),
        )
        for item in json.loads(Path(path).read_text())
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ground-truth", required=True)
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--iou-threshold", type=float, default=0.5)
    args = parser.parse_args()

    ground_truth = load(args.ground_truth)
    predictions = sorted(load(args.predictions), key=lambda d: d.confidence, reverse=True)
    matched: set[int] = set()
    true_positives = 0

    for prediction in predictions:
        best_index, best_iou = None, 0.0
        for index, truth in enumerate(ground_truth):
            if index in matched or truth.label != prediction.label:
                continue
            score = iou(prediction, truth)
            if score > best_iou:
                best_index, best_iou = index, score
        if best_index is not None and best_iou >= args.iou_threshold:
            matched.add(best_index)
            true_positives += 1

    false_positives = len(predictions) - true_positives
    false_negatives = len(ground_truth) - true_positives
    precision = true_positives / len(predictions) if predictions else 0
    recall = true_positives / len(ground_truth) if ground_truth else 0
    print(f"TP={true_positives} FP={false_positives} FN={false_negatives}")
    print(f"Precision={precision:.2%} Recall={recall:.2%}")


if __name__ == "__main__":
    main()
