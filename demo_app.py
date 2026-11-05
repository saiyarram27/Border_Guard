import time
import cv2
import numpy as np
import streamlit as st
from ultralytics import YOLO
from src.alerts import evaluate_tile

CLASS_MAP = {
    0: "SMV",
    1: "LMV",
    2: "AFV",
    3: "CV",
    4: "MCV",
}

st.set_page_config(page_title="MVRSD-Watch Demo", layout="wide")
st.title("MVRSD-Watch — Aerial Vehicle Alert Demo")


@st.cache_resource
def load_model():
    return YOLO("models/best.pt")


model = load_model()

uploaded_file = st.file_uploader(
    "Upload a raw aerial image tile (JPG/PNG)", type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    raw_bytes = np.frombuffer(uploaded_file.read(), np.uint8)
    img_bgr = cv2.imdecode(raw_bytes, cv2.IMREAD_COLOR)

    t0 = time.time()
    results = model.predict(img_bgr, imgsz=640, conf=0.35, verbose=False)[0]
    latency_ms = (time.time() - t0) * 1000.0

    # Apply verified class names before plotting
    results.names.update(CLASS_MAP)
    annotated_rgb = cv2.cvtColor(results.plot(), cv2.COLOR_BGR2RGB)

    detections = []
    for b in results.boxes:
        detections.append({
            "class": CLASS_MAP[int(b.cls)],
            "conf": float(b.conf),
        })

    payload = evaluate_tile(detections, uploaded_file.name, latency_ms)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Detected Vehicles")
        st.image(annotated_rgb, use_container_width=True)
    with col2:
        st.subheader("Alert Telemetry (JSON)")
        st.json(payload)




st.divider()
st.header("Temporal Surge Comparison (t₀ → t₁)")

c1, c2 = st.columns(2)
with c1:
    file_t0 = st.file_uploader("Upload t₀ (Baseline)", type=["jpg", "jpeg", "png"], key="t0")
with c2:
    file_t1 = st.file_uploader("Upload t₁ (Follow-up)", type=["jpg", "jpeg", "png"], key="t1")

if file_t0 and file_t1:
    def run_tile(f):
        img = cv2.imdecode(np.frombuffer(f.read(), np.uint8), cv2.IMREAD_COLOR)
        t0 = time.time()
        res = model.predict(img, imgsz=640, conf=0.10, verbose=False)[0]
        ms = (time.time() - t0) * 1000.0
        res.names.update(CLASS_MAP)
        dets = [{"class": CLASS_MAP[int(b.cls)], "conf": float(b.conf)} for b in res.boxes]
        return cv2.cvtColor(res.plot(), cv2.COLOR_BGR2RGB), evaluate_tile(dets, f.name, ms)

    img0, res0 = run_tile(file_t0)
    img1, res1 = run_tile(file_t1)

    delta = res1["military_total"] - res0["military_total"]
    if delta >= 2:
        res1["alerts"].append("TEMPORAL_SURGE_ALERT")
        st.error(f"🚨 TEMPORAL_SURGE_ALERT: Military count jumped by +{delta} ({res0['military_total']} → {res1['military_total']})")
    else:
        st.success(f"No temporal surge (Δ = {delta:+d})")

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader(f"t₀ — {res0['military_total']} military")
        st.image(img0, use_container_width=True)
    with col_b:
        st.subheader(f"t₁ — {res1['military_total']} military")
        st.image(img1, use_container_width=True)
        st.json(res1)