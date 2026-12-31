"""
Beginner note (Anisha):
Before training, data must be clean. This script:
1. removes corrupted images, 2. removes duplicate images (by hash),
3. checks every YOLO label file is correct,
4. splits data into train (80%) and validation (20%),
5. creates dataset.yaml, which YOLO training needs.
"""
# python scripts/prepare_dataset.py --input data/raw --output data/processed \

import argparse
import hashlib
import random
import shutil
from pathlib import Path

from PIL import Image

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def file_hash(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def valid_label(path: Path, class_count: int) -> bool:
    for line in path.read_text().splitlines():
        parts = line.split()
        if len(parts) != 5:
            return False
        try:
            class_id = int(parts[0])
            values = [float(v) for v in parts[1:]]
        except ValueError:
            return False
        if not (0 <= class_id < class_count):
            return False
        if any(v < 0 or v > 1 for v in values):
            return False
    return True


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--classes", nargs="+", required=True)
    parser.add_argument("--val-ratio", type=float, default=0.2)
    args = parser.parse_args()

    source = Path(args.input)
    output = Path(args.output)
    images = sorted(
        p for p in (source / "images").glob("*") if p.suffix.lower() in IMAGE_EXTENSIONS
    )

    seen_hashes: set[str] = set()
    clean: list[Path] = []
    skipped = 0
    for image_path in images:
        label_path = source / "labels" / f"{image_path.stem}.txt"
        try:
            with Image.open(image_path) as image:
                image.verify()
        except Exception:
            skipped += 1
            continue
        digest = file_hash(image_path)
        if digest in seen_hashes:  # duplicate image
            skipped += 1
            continue
        if not label_path.exists() or not valid_label(label_path, len(args.classes)):
            skipped += 1
            continue
        seen_hashes.add(digest)
        clean.append(image_path)

    random.Random(42).shuffle(clean)
    val_count = int(len(clean) * args.val_ratio)
    splits = {"val": clean[:val_count], "train": clean[val_count:]}

    for split, paths in splits.items():
        (output / "images" / split).mkdir(parents=True, exist_ok=True)
        (output / "labels" / split).mkdir(parents=True, exist_ok=True)
        for image_path in paths:
            shutil.copy2(image_path, output / "images" / split / image_path.name)
            label = source / "labels" / f"{image_path.stem}.txt"
            shutil.copy2(label, output / "labels" / split / label.name)

    names = "\n".join(f"  {i}: {name}" for i, name in enumerate(args.classes))
    (output / "dataset.yaml").write_text(
        f"path: {output.resolve()}\ntrain: images/train\nval: images/val\nnames:\n{names}\n"
    )
    print(f"Clean images: {len(clean)} | skipped: {skipped}")
    print(f"Train: {len(splits['train'])} | Val: {len(splits['val'])}")
    print(f"Dataset YAML: {output / 'dataset.yaml'}")


if __name__ == "__main__":
    main()
