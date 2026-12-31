# Beginner Code Guide — by Anisha

I wrote this guide for myself, so I can explain every file of my project
in simple words. The code is kept at beginner/intermediate level on
purpose: small functions, simple loops, and comments everywhere.

## The full flow in 5 lines

1. User uploads an image on my **React** page.
2. React sends it to my **NestJS backend**.
3. Backend forwards it to my **Python CV service**.
4. Python detects objects and returns boxes + confidence as JSON.
5. Backend saves the result, publishes a **Kafka** event, and React
   draws green boxes on the image.

## Every file, in one line

### Python CV service (`cv-service/app/`)
| File | What it does |
| --- | --- |
| `main.py` | Starts the FastAPI service. APIs: `/health`, `/model-info`, `/predict`. |
| `models.py` | Defines one detection: label + confidence + box. |
| `preprocessing.py` | Checks the image is valid and resizes it for speed. |
| `detectors.py` | Two detectors: my simple demo detector and real YOLO. |
| `inference.py` | The engine: preprocess → detect → filter → NMS → top 20 → count. |

### Training and data scripts (`cv-service/scripts/`)
| File | What it does |
| --- | --- |
| `prepare_dataset.py` | Cleans data: removes bad/duplicate images, checks labels, splits train/val. |
| `train_yolo.py` | Fine-tunes YOLO on my dataset. Output: `best.pt`. |
| `train_resnet.py` | Trains a ResNet18 classifier using transfer learning. |
| `evaluate.py` | Calculates precision and recall of my detections. |

### Backend (`backend/src/`)
| File | What it does |
| --- | --- |
| `main.ts` | Starts the NestJS server. |
| `app.module.ts` | Registers my controller and services. |
| `detections.controller.ts` | Defines API URLs. No heavy logic here. |
| `detections.service.ts` | Real logic: validate → call Python → save → Kafka event. |
| `kafka.service.ts` | Publishes `detection.completed` events to Kafka. |

### Frontend (`frontend/src/`)
| File | What it does |
| --- | --- |
| `main.jsx` | Connects React to the web page. |
| `App.jsx` | Upload image, call backend, draw boxes, show results. |
| `styles.css` | Colours and layout of the page. |

## Words I should know

- **Inference** — using a trained model to get a prediction.
- **Bounding box** — the rectangle around a detected object.
- **Confidence** — how sure the model is, from 0 to 1.
- **IoU** — how much two boxes overlap. 1 = same box, 0 = no overlap.
- **NMS** — removing duplicate boxes, keeping the most confident one.
- **Preprocessing** — cleaning/resizing the image before the model sees it.
- **Annotation** — drawing boxes on training images and saving labels.
- **Fine-tuning** — teaching a ready model my own classes.
- **Transfer learning** — reusing a model trained on big data (ImageNet).
- **Microservice** — one small service doing one job, talking via APIs.
- **Kafka event** — a small message saying "a detection just finished".
- **Docker** — packaging each service so it runs the same everywhere.

## If the interviewer asks...

**"Explain your demo detector."**
It guesses the background colour from the image corners, marks pixels
that look different from the background, groups connected pixels using
BFS, and each group becomes one object with a box around it.

**"Then where is YOLO?"**
YOLO is the second detector in the same file. Both detectors follow the
same interface, so switching is one setting: `MODEL_TYPE=yolo`.
Demo mode exists so anyone can run my project without a GPU.

**"What DSA did you use?"**
BFS with a queue for grouping pixels, a heap for top-20 detections,
a hash map for counting labels, and sorting inside NMS.

**"What OOP did you use?"**
`BaseDetector` is a parent class, `DemoDetector` and `YoloDetector`
inherit from it. Same method name, different behaviour — polymorphism.

**"Why Kafka?"**
So other services (alerts, analytics) can react to detections later
without slowing down my main API.

**"What will you improve next?"**
Live webcam detection, saving history in PostgreSQL, and exporting the
YOLO model to ONNX for faster CPU inference.

## My honest level

I am a fresher. I kept the code simple so I understand every line.
The demo detector is intentionally basic, history is in-memory, and
there is no login yet. I would rather explain a simple project
correctly than a heavy project poorly.
