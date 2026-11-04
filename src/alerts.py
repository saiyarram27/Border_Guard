MILITARY_CLASSES = set(["SMV", "LMV", "AFV", "MCV"])
HEAVY_CLASSES = set(["AFV", "LMV"])


def evaluate_tile(detections, tile_id, latency_ms):
    confirmed = {"SMV": 0, "LMV": 0, "AFV": 0, "MCV": 0, "CV": 0}
    review_needed = 0

    for det in detections:
        conf = float(det["conf"])
        cls = det["class"]
        if conf >= 0.65:
            confirmed[cls] = confirmed.get(cls, 0) + 1
        elif conf >= 0.35:
            review_needed += 1

    mil_count = sum(confirmed[c] for c in MILITARY_CLASSES)
    heavy_count = sum(confirmed[c] for c in HEAVY_CLASSES)
    alerts = []

    if review_needed > 0:
        alerts.append("OPERATOR_REVIEW_NEEDED")
    if mil_count >= 3:
        alerts.append("CONVOY_ALERT")
    if heavy_count >= 1 and confirmed["CV"] >= 2:
        alerts.append("CIVILIAN_PROXIMITY_WARNING")

    return {
        "tile_id": tile_id,
        "confirmed_counts": confirmed,
        "military_total": mil_count,
        "review_queue_count": review_needed,
        "alerts": alerts,
        "latency_ms": round(latency_ms, 2),
    }


def evaluate_temporal_surge(t0_result, t1_result):
    delta = t1_result["military_total"] - t0_result["military_total"]
    return {
        "t0_tile": t0_result["tile_id"],
        "t1_tile": t1_result["tile_id"],
        "t0_military": t0_result["military_total"],
        "t1_military": t1_result["military_total"],
        "delta": delta,
        "alert": "TEMPORAL_SURGE_ALERT" if delta >= 2 else None,
    }