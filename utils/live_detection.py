"""Live fashion object detection for OUTFITIQ (balanced CPU optimization)."""
from __future__ import annotations

import threading
import time
from typing import Any

import av
import numpy as np
import streamlit as st
import torch
from PIL import Image, ImageDraw
from streamlit_webrtc import VideoProcessorBase
from transformers import AutoImageProcessor, AutoModelForObjectDetection

MODEL_ID = "baselefre/objectdetectionaugmentedclean"
INFERENCE_INTERVAL_SECONDS = 1.5
MAX_IMAGE_SIDE = 640

LABEL_TRANSLATIONS = {
    "top": "Atasan", "bottom": "Bawahan", "dress": "Dress",
    "outer": "Outer", "shoes": "Sepatu", "bag": "Tas",
    "accessory": "Aksesori", "hat": "Penutup kepala / topi",
}


@st.cache_resource(show_spinner=False)
def load_fashion_model():
    """Load the model once per Streamlit server process."""
    # Streamlit Cloud commonly runs CPU-only. Limit PyTorch worker threads
    # to reduce CPU contention with Streamlit and WebRTC.
    try:
        torch.set_num_threads(1)
    except RuntimeError:
        # PyTorch may reject changing thread count after parallel work starts.
        pass

    processor = AutoImageProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForObjectDetection.from_pretrained(MODEL_ID)
    model.eval()
    return processor, model


class OutfitVideoProcessor(VideoProcessorBase):
    """Run inference periodically; keep the latest boxes between inferences."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._inference_lock = threading.Lock()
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

        # Do not allow overlapping model inference if WebRTC delivers frames fast.
        should_infer = now - self._last_inference >= INFERENCE_INTERVAL_SECONDS
        if should_infer and self._inference_lock.acquire(blocking=False):
            self._last_inference = now
            try:
                height, width = arr.shape[:2]
                image = Image.fromarray(arr)
                image.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))

                inputs = self._processor(images=image, return_tensors="pt")
                with torch.inference_mode():
                    outputs = self._model(**inputs)

                target_sizes = torch.tensor([[image.height, image.width]])
                result = self._processor.post_process_object_detection(
                    outputs, threshold=0.55, target_sizes=target_sizes
                )[0]

                sx, sy = width / image.width, height / image.height
                best: dict[str, dict[str, Any]] = {}
                for score, label, box in zip(
                    result["scores"], result["labels"], result["boxes"]
                ):
                    raw_label = self._model.config.id2label[int(label.item())].lower().strip()
                    if raw_label not in LABEL_TRANSLATIONS:
                        continue

                    x1, y1, x2, y2 = [float(x) for x in box.tolist()]
                    item = {
                        "label_id": raw_label,
                        "label": LABEL_TRANSLATIONS[raw_label],
                        "confidence": float(score.item()),
                        "box": [x1 * sx, y1 * sy, x2 * sx, y2 * sy],
                    }
                    previous = best.get(raw_label)
                    if previous is None or item["confidence"] > previous["confidence"]:
                        best[raw_label] = item

                with self._lock:
                    self._detections = list(best.values())
                    self._last_error = ""

            except Exception as exc:
                with self._lock:
                    self._last_error = f"{type(exc).__name__}: {exc}"
            finally:
                self._inference_lock.release()

        with self._lock:
            current = list(self._detections)

        # Keep the camera preview live; draw only the latest inference result.
        canvas = Image.fromarray(arr)
        draw = ImageDraw.Draw(canvas)
        line_width = max(2, min(4, arr.shape[1] // 240))
        for item in current:
            x1, y1, x2, y2 = item["box"]
            text = f"{item['label']} {item['confidence']:.0%}"
            draw.rectangle((x1, y1, x2, y2), outline=(34, 139, 95), width=line_width)
            label_top = max(0, y1 - 24)
            label_right = min(arr.shape[1], x1 + max(120, len(text) * 8))
            draw.rectangle((x1, label_top, label_right, y1), fill=(34, 139, 95))
            draw.text((x1 + 4, max(0, y1 - 22)), text, fill=(255, 255, 255))

        return av.VideoFrame.from_ndarray(np.asarray(canvas), format="rgb24")
