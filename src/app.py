import time
import numpy as np
import cv2
from fastapi import FastAPI, UploadFile, File
from ultralytics import YOLO
from src.alerts import evaluate_tile

CLASS_MAP = {
    0: "SMV",
    1: "LMV",
    2: "AFV",
    3: "CV",
    4: "MCV",
}

app = FastAPI(title="MVRSD-Watch API")
model = YOLO("models/best.pt")


@app.post("/predict")
def predict(file: UploadFile = File(...)):
    raw_bytes = file.file.read()
    data = np.frombuffer(raw_bytes, np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)

    t0 = time.time()
    results = model.predict(img, imgsz=640, conf=0.35, verbose=False)[0]
    latency_ms = (time.time() - t0) * 1000.0

    detections = []
    for b in results.boxes:
        detections.append({
            "class": CLASS_MAP[int(b.cls)],
            "conf": float(b.conf),
        })

    tile_name = file.filename if file.filename else "uploaded_tile"
    return evaluate_tile(detections, tile_name, latency_ms)