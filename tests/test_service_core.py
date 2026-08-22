from io import BytesIO
import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from service_core import (
    MAX_IMAGE_BYTES,
    FileValidationError,
    analyze_text,
    build_result,
    deterministic_detections,
    validate_upload,
)


def jpeg_bytes(color=(180, 40, 20), size=(640, 480)):
    image = Image.new("RGB", size, color)
    output = BytesIO()
    image.save(output, format="JPEG")
    return output.getvalue()


def png_bytes():
    image = Image.new("RGB", (320, 240), "blue")
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def test_valid_jpeg_reports_metadata():
    metadata = validate_upload("capture.jpg", "image/jpeg", jpeg_bytes())
    assert metadata["format"] == "JPEG"
    assert metadata["dimensions"] == "640 x 480"


def test_rejects_empty_oversized_and_malformed_files():
    for filename, content_type, data in [
        ("empty.jpg", "image/jpeg", b""),
        ("large.jpg", "image/jpeg", b"\xff\xd8\xff" + b"0" * (MAX_IMAGE_BYTES + 1)),
        ("malformed.jpg", "image/jpeg", b"not-an-image"),
    ]:
        with pytest.raises(FileValidationError):
            validate_upload(filename, content_type, data)


def test_rejects_spoofed_extension_and_mime():
    with pytest.raises(FileValidationError, match="extension"):
        validate_upload("capture.png", "image/png", jpeg_bytes())
    with pytest.raises(FileValidationError, match="Reported"):
        validate_upload("capture.jpg", "image/gif", jpeg_bytes())


def test_deterministic_detections_stable_and_ranked():
    data = jpeg_bytes()
    assert deterministic_detections(data) == deterministic_detections(data)
    result = build_result(deterministic_detections(data))
    confidences = [item["confidence"] for item in result["detections"]]
    assert confidences == sorted(confidences, reverse=True)
    assert result["detections"][0]["checklist"]


def test_language_matching_normalizes_supported_parts():
    result = analyze_text("  SparkPlug!! replacement ")
    assert result["detections"][0]["part"] == "spark_plug"
    assert analyze_text("unrelated appliance")["success"] is False
