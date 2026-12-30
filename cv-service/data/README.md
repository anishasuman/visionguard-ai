# Dataset and annotation guide

*Written by Anisha while learning YOLO annotation.*

Do not commit large datasets or model weights to GitHub.

## YOLO annotation format

One `.txt` file per image, with the same file name as the image.
Each line is one object:

```text
class_id x_center y_center width height
```

All coordinates are normalised between 0 and 1. Example for a person
in the centre of the image:

```text
0 0.50 0.50 0.30 0.70
```

Free annotation tools: Label Studio, CVAT, or Roboflow (export as YOLO).

## Folder layout before cleaning

```text
data/raw/
  images/
    img001.jpg
  labels/
    img001.txt
```

Then run:

```bash
python scripts/prepare_dataset.py \
  --input data/raw \
  --output data/processed \
  --classes person car helmet
```

The script removes corrupted and duplicate images, validates labels,
and creates an 80/20 train/validation split.
