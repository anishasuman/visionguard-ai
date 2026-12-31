# Interview guide — explain VisionGuard in your own words

*Notes by Anisha, for explaining my own project.*

Start like this: "Hi, I'm Anisha. I built VisionGuard AI because I wanted
to understand how Computer Vision works inside a real product, not only
in a training notebook."

## 30-second explanation

"VisionGuard AI is an object-detection system split into microservices.
The React frontend uploads an image to a NestJS backend. The backend calls
a Python CV service, which preprocesses the image, runs a detector —
YOLO in real mode — filters low-confidence boxes, applies Non-Maximum
Suppression, and returns labels, confidence and bounding boxes. The backend
stores the result in history and publishes a detection event to Kafka, so
other services like alerts or analytics can consume it later. Everything
runs together with Docker Compose."

## Likely questions and short answers

**Why microservices instead of one app?**
The CV model is Python and CPU/GPU-heavy, while the API is Node.js. Keeping
them separate means each can scale and deploy independently, and the model
can be swapped without touching the backend.

**What is NMS (Non-Maximum Suppression)?**
Models often predict several overlapping boxes for one object. NMS keeps the
highest-confidence box and removes boxes that overlap it too much, measured
by IoU (Intersection over Union).

**What is IoU?**
Overlap area divided by total combined area of two boxes. 1 means identical
boxes, 0 means no overlap.

**How does your inference engine optimise performance?**
Images are resized to a maximum of 640px before inference, low-confidence
detections are filtered early, a heap keeps only the top 20 detections, and
inference time is measured and returned with every response.

**Demo mode vs YOLO mode?**
Demo mode is a background-difference detector using BFS connected
components — it needs no GPU or weights, so anyone can run and test the
full pipeline. Setting `MODEL_TYPE=yolo` switches the same engine to real
YOLO inference through Ultralytics. Both implement the same
`BaseDetector` interface — that is polymorphism.

**How do you clean and prepare data?**
`prepare_dataset.py` verifies every image opens correctly, removes exact
duplicates using file hashes, validates YOLO labels (5 values, coordinates
between 0 and 1, valid class id), then creates an 80/20 train/val split
and generates `dataset.yaml`.

**YOLO vs ResNet — when would you use each?**
YOLO detects *where* objects are (bounding boxes + labels) in one pass, so
it suits detection. ResNet is a classification backbone — it answers *what*
is in the image, or can classify a cropped region, for example
helmet vs no-helmet.

**Why Kafka here?**
Detection results are events. Publishing `detection.completed` to Kafka
decouples the backend from future consumers — an alert service, analytics,
or a database writer can subscribe without slowing down the API. If Kafka
is down, the API still responds; the publish failure is only logged.

**Which DSA did you use?**
BFS with a queue for connected components in the demo detector, a heap for
top-K detections, a hash map (`Counter`) for class counts, and sorting
inside NMS.

**How would you scale this?**
Run multiple CV-service replicas behind a load balancer, move history to
PostgreSQL, process video frames asynchronously through Kafka, and export
the model to ONNX/TensorRT for faster inference.

## Be honest about scope

This is a fresher-level project: demo mode is intentionally simple, history
is in-memory, and there is no authentication yet. Saying what you would add
next (see README "Future improvements") sounds stronger than overstating
what is already there.


For file-by-file simple explanations, see `BEGINNER_CODE_GUIDE.md`.
