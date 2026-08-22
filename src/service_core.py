"""Pure inference and validation primitives for the automotive demo API."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from io import BytesIO
import re
from typing import Any, Dict, List

try:
    from PIL import Image
except ImportError:  # Pillow is required by the API but optional for pure tests.
    Image = None


class FileValidationError(ValueError):
    pass


MAX_IMAGE_BYTES = 12 * 1024 * 1024
ALLOWED_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
EXTENSION_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
PART_SYNONYMS = {
    "brake rotor": "brake_rotor", "brakes": "brake_rotor",
    "alternator": "alternator", "oil filter": "oil_filter",
    "spark plug": "spark_plug", "sparkplug": "spark_plug",
    "radiator": "radiator", "piston": "piston",
}
PART_GUIDANCE = {
    "brake_rotor": ("Replace in paired sets and measure runout.", ("Measure thickness", "Inspect hub face", "Torque in stages")),
    "alternator": ("Verify output before replacement.", ("Test charging voltage", "Check belt tension", "Inspect connectors")),
    "oil_filter": ("Use the vehicle-specified filter rating.", ("Confirm thread size", "Lubricate seal", "Record mileage")),
    "spark_plug": ("Match heat range and gap specification.", ("Check electrode wear", "Verify torque", "Inspect coil boot")),
    "radiator": ("Pressure-test after fitting.", ("Check coolant pH", "Inspect fins", "Verify fan operation")),
    "piston": ("Measure bore and ring end gap.", ("Check skirt wear", "Gap rings by cylinder", "Confirm deck height")),
}


@dataclass(frozen=True)
class Detection:
    part: str
    confidence: float
    bbox: List[int]
    source: str = "deterministic-demo"


def validate_upload(filename: str, content_type: str | None, data: bytes) -> Dict[str, str]:
    """Validate magic bytes first, with MIME/extension as secondary metadata."""
    if not data:
        raise FileValidationError("The selected file is empty.")
    if len(data) > MAX_IMAGE_BYTES:
        raise FileValidationError("Images must be 12 MB or smaller.")
    if data.startswith(b"\xff\xd8\xff"):
        detected = "image/jpeg"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        detected = "image/png"
    elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        detected = "image/webp"
    else:
        raise FileValidationError("Unsupported file. Upload a valid JPEG, PNG, or WebP image.")
    extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    expected_ext = ALLOWED_TYPES[detected]
    if extension and extension != expected_ext and not (detected == "image/jpeg" and extension == ".jpeg"):
        raise FileValidationError(f"File extension does not match image contents. Use {expected_ext}.")
    if content_type:
        media_type = content_type.split(";", 1)[0].lower()
        if media_type and media_type != "application/octet-stream":
            compatible = media_type == detected or (media_type, detected) == ("image/jpg", "image/jpeg")
            if not compatible:
                raise FileValidationError("Reported file type does not match image contents.")
    try:
        if Image is not None:
            with Image.open(BytesIO(data)) as image:
                image.verify()
                width, height = image.size
    except Exception as exc:
        raise FileValidationError("Image could not be decoded.") from exc
    else:
        if Image is None:
            width = height = 0
    return {"format": detected.split("/")[1].upper(), "bytes": str(len(data)), "dimensions": f"{width} x {height}"}


def normalize_part(text: str) -> str | None:
    cleaned = re.sub(r"[^a-z ]+", " ", text.lower()).strip()
    for phrase, part in PART_SYNONYMS.items():
        if phrase in cleaned:
            return part
    return None


def analyze_text(text: str) -> Dict[str, Any]:
    part = normalize_part(text or "")
    if not part:
        result = build_result([], text)
        result["message"] = "No supported automotive part recognized."
        return result
    confidence = min(0.97, 0.72 + len(part) / 100)
    return build_result([Detection(part, confidence, [48, 48, 416, 312], "language-match")], text)


def deterministic_detections(data: bytes) -> List[Detection]:
    seed = sum(data[index] * (index + 7) for index in range(0, min(len(data), 4096), 11))
    catalog = list(PART_GUIDANCE)
    primary = catalog[seed % len(catalog)]
    secondary = catalog[(seed // 7 + 1) % len(catalog)]
    confidence = 0.68 + (seed % 29) / 100
    second_confidence = max(0.42, confidence - ((seed % 17) / 100))
    return [
        Detection(primary, round(confidence, 4), [42, 38, 382, 306]),
        Detection(secondary, round(second_confidence, 4), [236, 178, 452, 372]),
    ]


def build_result(detections: List[Detection], query: str | None = None) -> Dict[str, Any]:
    ranked = sorted(detections, key=lambda item: item.confidence, reverse=True)
    payload = []
    for index, detection in enumerate(ranked):
        guidance, checklist = PART_GUIDANCE[detection.part]
        payload.append({
            **asdict(detection),
            "rank": index + 1,
            "guidance": guidance,
            "checklist": list(checklist),
            "estimated_service_minutes": 25 + index * 20 + int(detection.confidence * 30),
        })
    return {
        "success": bool(payload), "query": query,
        "detections": payload,
        "summary": {
            "count": len(payload),
            "top_confidence": round(max((item.confidence for item in ranked), default=0), 4),
            "inference_source": "trained-model-or-deterministic-fallback",
            "mode": "demo" if all(item.source == "deterministic-demo" for item in ranked) else "assisted",
        },
    }
