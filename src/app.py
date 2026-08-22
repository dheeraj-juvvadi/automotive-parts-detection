"""Industrial inspection API for the Automotive Parts Detection project."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

try:
    from ultralytics import YOLO
except Exception:
    YOLO = None

from service_core import (
    Detection,
    FileValidationError,
    analyze_text,
    build_result,
    deterministic_detections,
    validate_upload,
)

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
MODEL_PATH = Path("/app/models/best.pt") if Path("/app/models/best.pt").exists() else BASE_DIR / "models" / "best.pt"
CLASS_MAP_PATH = BASE_DIR / "configs" / "fixed_class_mapping.json"

model = None
if YOLO and MODEL_PATH.exists():
    try:
        model = YOLO(str(MODEL_PATH))
    except Exception:
        model = None


def model_detections(image_bytes: bytes) -> list[Detection]:
    if model is None:
        return deterministic_detections(image_bytes)
    results = model.predict(image_bytes, imgsz=640, conf=0.25, verbose=False)
    detections: list[Detection] = []
    for result in results:
        names = getattr(result, "names", {})
        for box in getattr(result, "boxes", []):
            class_id = int(box.cls.item())
            label = str(names.get(class_id, class_id)).lower().replace(" ", "_")
            confidence = float(box.conf.item())
            coordinates = [int(value) for value in box.xyxy[0].tolist()]
            if label in PART_LABELS and confidence >= 0.2:
                detections.append(Detection(label, round(confidence, 4), coordinates, "trained-model"))
    return detections or deterministic_detections(image_bytes)


def api_error(message: str, status: int):
    return jsonify({"success": False, "error": message}), status


app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 13 * 1024 * 1024
CORS(app, resources={r"/api/*": {"origins": "*"}})

with CLASS_MAP_PATH.open(encoding="utf-8") as class_file:
    class_mapping = json.load(class_file)
PART_LABELS = {str(value).lower().replace(" ", "_") for value in class_mapping.get("class_mapping", {}).values()}


@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/assets/<path:filename>")
def assets(filename: str):
    return send_from_directory(FRONTEND_DIR / "assets", filename)


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "model_loaded": model is not None,
        "inference_mode": "trained-model" if model else "deterministic-demo",
        "supported_parts": len(PART_LABELS),
        "max_upload_mb": 12,
    })


@app.post("/api/detect")
def detect():
    uploaded = request.files.get("image")
    if uploaded is None or not uploaded.filename:
        return api_error("Select an image before running inspection.", 400)
    image_bytes = uploaded.read()
    try:
        metadata = validate_upload(uploaded.filename, uploaded.mimetype, image_bytes)
        detections = model_detections(image_bytes)
        result = build_result(detections, request.form.get("notes"))
        result["metadata"] = metadata
        return jsonify(result)
    except FileValidationError as exc:
        return api_error(str(exc), 400)
    except Exception:
        app.logger.exception("Inspection failed")
        return api_error("Inspection service could not process this image. Try another capture.", 503)


@app.post("/api/text")
def text_lookup():
    payload = request.get_json(silent=True) or {}
    query = str(payload.get("query", "")).strip()
    if not query:
        return api_error("Enter a part name or fault description.", 400)
    if len(query) > 500:
        return api_error("Keep descriptions under 500 characters.", 400)
    result = analyze_text(query)
    if not result["success"]:
        return api_error(result["message"], 422)
    return jsonify(result)


@app.errorhandler(413)
def too_large(_error):
    return api_error("Images must be 12 MB or smaller.", 413)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
