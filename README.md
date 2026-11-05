# MVRSD-Watch — Aerial Vehicle Detection & Alerting MVP

An experimental computer-vision application built using **YOLOv8n, FastAPI, and Streamlit** for detecting and classifying vehicles in 640×640 overhead aerial images.

The application combines object detection, confidence-based filtering, human-review routing, and rule-based spatial and temporal comparisons to generate structured JSON alerts.

> **Project Status:** Experimental MVP developed for computer-vision and software-engineering demonstration.

---

## Problem Statement

Manual inspection of overhead aerial imagery can be time-consuming, particularly when reviewing multiple image tiles and comparing observations across different captures.

Traditional object detectors provide bounding boxes and confidence scores but do not independently provide structured summaries, uncertainty handling, or application-level alert outputs.

MVRSD-Watch explores an integrated approach combining object detection with configurable rule-based processing and an interactive visualization interface.

---

## System Architecture

### 1. Object Detection — YOLOv8n

- **Model:** YOLOv8n
- **Input resolution:** 640 × 640
- **Dataset:** MVRSD_Aerial (`mrproudysharma/mvrsd-aerial`)
- **Total annotated images:** 3,000 (2,400 train / 600 val)
- **Training duration:** 20 epochs

| Index | Class | Description |
| :--- | :--- | :--- |
| 0 | `SMV` | Small Military Vehicle |
| 1 | `LMV` | Large Military Vehicle |
| 2 | `AFV` | Armored Fighting Vehicle |
| 3 | `CV` | Civilian Vehicle |
| 4 | `MCV` | Military Construction Vehicle |

### 2. Confidence-Based Filtering

Implemented in `src/alerts.py`. Predictions are separated into configurable confidence bands:

| Confidence | Processing |
| :--- | :--- |
| `>= 0.65` | Confirmed detection |
| `0.35 – 0.649` | Operator review queue |
| `< 0.35` | Filtered as background noise |

### 3. Rule-Based Alert Engine

- `CONVOY_ALERT`: Triggered when confirmed military vehicle detections in a tile are 3 or more (`mil_count >= 3`).
- `CIVILIAN_PROXIMITY_WARNING`: Triggered when an `AFV` or `LMV` is detected alongside at least 2 confirmed civilian vehicles (`CV`).
- `TEMPORAL_SURGE_ALERT`: Triggered when the confirmed military vehicle count increases by at least 2 between two observations (`t₀ → t₁`).
- `OPERATOR_REVIEW_NEEDED`: Generated when predictions fall within the intermediate confidence band.

### 4. FastAPI Backend

Implemented in `src/app.py`. The `POST /predict` endpoint returns structured JSON containing per-class confirmed counts, total confirmed military detections, review queue counts, triggered alert flags, and per-tile inference latency.

### 5. Streamlit Demo Interface

Implemented in `demo_app.py`. Supports single-image upload and inspection, bounding-box visualization, per-class detection summaries, alert telemetry, and side-by-side comparison of two observations (`t₀ → t₁`).

---

## Benchmark Results

Trained on Kaggle (`GPU T4 x2`, 20 epochs, `imgsz=640`, `batch=32`) using the **MVRSD_Aerial** dataset.

| Metric | Value |
| :--- | :--- |
| **Precision** | `0.803` (`0.80336`) |
| **Recall** | `0.787` (`0.78692`) |
| **mAP@50** | `0.835` (`0.83538`) |
| **mAP@50-95** | `0.578` (`0.57817`) |
| **Mean Latency** (600 val tiles) | `12.63 ms / tile` |
| **p95 Latency** (600 val tiles) | `18.23 ms / tile` |

---

## Demonstrations

### 1. Single-Image Inspection — No Alert

![Civilian Detection Demo](assets/demo_no_alert.png)

- Confirmed civilian detections (`CV`): `22`
- Confirmed military detections: `0`
- Review queue: `0`
- Generated alerts: None

### 2. Temporal Comparison (`t₀ → t₁`)

![Temporal Comparison Demo](assets/temporal_alert.jpg)

| Observation | Confirmed Military Detections |
| :--- | :--- |
| `t₀` — Baseline | `0` |
| `t₁` — Follow-up | `4` |
| Change | `+4` |

The configured temporal threshold is exceeded, generating a `TEMPORAL_SURGE_ALERT` alongside `OPERATOR_REVIEW_NEEDED`, `CONVOY_ALERT`, and `CIVILIAN_PROXIMITY_WARNING`.

---

## Technology Stack

| Category | Technologies |
| :--- | :--- |
| Programming Language | Python |
| Object Detection | YOLOv8n |
| Deep Learning | PyTorch |
| Computer Vision | OpenCV |
| Backend | FastAPI |
| Interactive Interface | Streamlit |
| Model Evaluation | Precision, Recall, mAP |
| Development Environment | Kaggle, Jupyter Notebook |

---

## Project Structure

    Border_Guard/
    ├── assets/
    │   ├── demo_no_alert.png
    │   └── temporal_alert.jpg
    ├── models/
    │   └── best.pt
    ├── notebooks/
    │   └── border-guard-v1.ipynb
    ├── src/
    │   ├── __init__.py
    │   ├── alerts.py
    │   └── app.py
    ├── demo_app.py
    ├── requirements.txt
    ├── .gitignore
    └── README.md

---

## Getting Started

### 1. Clone the Repository

    git clone https://github.com/saiyarram27/Border_Guard.git
    cd Border_Guard

### 2. Create a Virtual Environment

    python -m venv .venv
    .venv\Scripts\Activate.ps1

### 3. Install Dependencies

    pip install -r requirements.txt
    pip install streamlit

### 4. Run the FastAPI Server

    uvicorn src.app:app --reload

Open `http://127.0.0.1:8000/docs` to test `POST /predict`.

### 5. Run the Streamlit Interface

Open another terminal with the virtual environment activated:

    streamlit run demo_app.py

Open `http://localhost:8501`.

---

## Limitations & Future Improvements

- **Limitations:** Performance varies across lighting, resolution, and unseen imagery; small objects can shrink when wide-area tiles are resized to 640×640; confidence filtering does not eliminate all false positives/negatives; the API is stateless without persistent observation history.
- **Future Improvements:** Broader dataset evaluation, ONNX export for faster inference, automated `pytest` coverage, persistent storage for sector history, and improved API validation.

---

## Disclaimer

This repository is an experimental computer-vision and software-engineering project intended for educational and research demonstration. Outputs are model predictions and rule-based summaries, not verified ground truth. The application is not validated for operational surveillance, military decision-making, or autonomous actions.