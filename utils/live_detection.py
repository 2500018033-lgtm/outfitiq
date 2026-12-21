"""Live fashion object detection for OUTFITIQ."""
from __future__ import annotations

import threading
import time
from typing import Any

import numpy as np
import streamlit as st
import torch
from PIL import Image, ImageDraw
from streamlit_webrtc import VideoProcessorBase
from transformers import AutoImageProcessor, AutoModelForObjectDetection

MODEL_ID = "baselefre/objectdetectionaugmentedclean"
LABEL_TRANSLATIONS = {
    "top": "Atasan", "bottom": "Bawahan", "dress": "Dress",
    "outer": "Outer", "shoes": "Sepatu", "bag": "Tas",
    "accessory": "Aksesori", "hat": "Penutup kepala / topi",
}


@st.cache_resource(show_spinner=False)
def load_fashion_model():
    """Download and cache the fashion detector on first use."""
    processor = AutoImageProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForObjectDetection.from_pretrained(MODEL_ID)
    model.eval()
    return processor, model


class OutfitVideoProcessor(VideoProcessorBase):
    """Analyze one frame per second and draw fashion-category detections."""
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._detections: list[dict[str, Any]] = []
        self._last_error = ""
        self._last_inference = 0.0
        self._processor, self._model = load_fashion_model()

    def get_latest(self):
        with self._lock:
            return list(self._detections), self._last_error

    def recv(self, frame):
        arr = frame.to_ndarray(format="rgb24")
        now = time.monotonic()
        if now - self._last_inference >= 1.0:
            self._last_inference = now
            try:
                height, width = arr.shape[:2]
                # Downscale for more responsive CPU inference while preserving aspect ratio.
                image = Image.fromarray(arr)
                image.thumbnail((640, 640))
                inputs = self._processor(images=image, return_tensors="pt")
                with torch.inference_mode():
                    outputs = self._model(**inputs)
                target_sizes = torch.tensor([[image.height, image.width]])
                result = self._processor.post_process_object_detection(
                    outputs, threshold=0.55, target_sizes=target_sizes
                )[0]
                detections = []
                for score, label, box in zip(result["scores"], result["labels"], result["boxes"]):
                    raw_label = self._model.config.id2label[int(label.item())].lower().strip()
                    if raw_label not in LABEL_TRANSLATIONS:
                        continue
                    x1, y1, x2, y2 = [float(x) for x in box.tolist()]
                    # Scale boxes from thumbnail back to the live frame.
                    sx, sy = width / image.width, height / image.height
                    detections.append({
                        "label_id": raw_label,
                        "label": LABEL_TRANSLATIONS[raw_label],
                        "confidence": float(score.item()),
                        "box": [x1 * sx, y1 * sy, x2 * sx, y2 * sy],
                    })
                # Keep highest-confidence instance per category to avoid noisy speech.
                best = {}
                for item in detections:
                    if item["label_id"] not in best or item["confidence"] > best[item["label_id"]]["confidence"]:
                        best[item["label_id"]] = item
                with self._lock:
                    self._detections = list(best.values())
                    self._last_error = ""
            except Exception as exc:
                with self._lock:
                    self._last_error = str(exc)

        # Draw most recently detected boxes on every outgoing frame.
        with self._lock:
            current = list(self._detections)
        canvas = Image.fromarray(arr)
        draw = ImageDraw.Draw(canvas)
        for item in current:
            x1, y1, x2, y2 = item["box"]
            text = f"{item['label']} {item['confidence']:.0%}"
            draw.rectangle((x1, y1, x2, y2), outline=(34, 139, 95), width=4)
            draw.rectangle((x1, max(0, y1 - 24), x1 + max(120, len(text) * 8), y1), fill=(34, 139, 95))
            draw.text((x1 + 4, max(0, y1 - 22)), text, fill=(255, 255, 255))
        import av
        return av.VideoFrame.from_ndarray(np.asarray(canvas), format="rgb24")
