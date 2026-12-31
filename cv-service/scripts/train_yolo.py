"""
Beginner note (Anisha):
This script fine-tunes a YOLO model on my own dataset.
"Fine-tune" means: start from a model that already knows general
objects, then teach it my classes (person, car, helmet...).
After training, best.pt is my trained model file.
"""
# pip install -r requirements-ml.txt
# python scripts/train_yolo.py --data data/processed/dataset.yaml --epochs 30

import argparse


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, help="Path to dataset.yaml")
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    args = parser.parse_args()

    from ultralytics import YOLO

    model = YOLO(args.model)
    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        project="runs",
        name="visionguard-yolo",
    )
    print("Best weights: runs/visionguard-yolo/weights/best.pt")
    print("Use them with: MODEL_TYPE=yolo YOLO_MODEL=runs/visionguard-yolo/weights/best.pt")


if __name__ == "__main__":
    main()
