# Copy-paste submission for Rudra Dynamics

Replace the two placeholders, then send this as your reply email / form text.

---

**Subject:** Updated Project Details and GitHub Link — Anisha

Dear Rudra Dynamics Team,

Thank you for shortlisting me. I'm Anisha, and I'm excited to share the project I've been building to learn Computer Vision end to end. Please find my updated project details below.

**Project:** VisionGuard AI — Smart Object Detection & Alert System

**GitHub Link:** [PASTE YOUR GITHUB REPOSITORY LINK HERE]

**Project summary:**
VisionGuard AI is a full-stack Computer Vision application built as
microservices. A user uploads an image from a React frontend; a NestJS
backend forwards it to a Python inference service, which returns detected
objects with labels, confidence scores and bounding boxes. Every completed
detection also publishes a `detection.completed` event to Apache Kafka.

**How it matches the job description:**

- **Python:** FastAPI-based CV inference service and training/data scripts
- **Computer Vision (YOLO / ResNet):** YOLO training + inference scripts and
  a ResNet18 transfer-learning classifier
- **Inference engine:** custom OOP engine with preprocessing, confidence
  filtering, Non-Maximum Suppression, top-K selection and class counting
- **OOP + DSA:** detector abstraction/polymorphism, BFS connected
  components, heap-based top-K, hash-map counting
- **Data cleaning & annotation:** dataset preparation script that removes
  corrupted/duplicate images, validates YOLO-format labels and creates
  train/validation splits
- **Node.js / NestJS / Microservices:** separate frontend, backend and CV
  services communicating over REST
- **Kafka, Docker, Linux:** Kafka event publishing and a full
  Docker Compose setup for all services
- **React:** image upload UI with bounding-box overlay and results panel

**How to run:** `docker compose up --build`, then open
http://localhost:5173. The project also runs in a demo mode without a GPU,
and switches to real YOLO inference with `MODEL_TYPE=yolo`.

I would be happy to walk through the architecture and code in the next round.

Regards,  
Anisha  
[Your Phone Number]

---

## Before you send — 10-minute checklist

1. Create a GitHub account (if needed) and a **public** repository named
   `visionguard-ai`.
2. Upload this whole folder to it (GitHub website: *Add file → Upload files*,
   or use git commands below). Do not upload datasets or `.pt` weight files.
3. Open the repository link in a private/incognito window to confirm it is public.
4. Run the project once yourself (`docker compose up --build`, or the manual
   3-terminal steps in the README) and upload a test image.
5. Read `INTERVIEW_GUIDE.md` so you can explain every part in your own words.
6. Replace the placeholders above and send.

### Git commands (optional, from inside this folder)

```bash
git init
git add .
git commit -m "VisionGuard AI: CV object detection microservices"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/visionguard-ai.git
git push -u origin main
```
