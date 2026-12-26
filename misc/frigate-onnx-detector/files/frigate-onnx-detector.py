#!/usr/bin/env python3
"""DeepStack-compatible Frigate detector backed by CUDA ONNX Runtime.

Runs under the Linuxulator in the llama jail and serves the Frigate deepstack
detector plugin over HTTP.
"""

import cgi
import io
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import numpy as np
import onnxruntime as ort
from PIL import Image

MODEL_PATH = os.environ.get("FRIGATE_ONNX_MODEL", "/catalogue/yolov9t-640.onnx")
LABELS_PATH = os.environ.get("FRIGATE_ONNX_LABELS", "/catalogue/coco-80.txt")
BIND_HOST = os.environ.get("FRIGATE_ONNX_HOST", "127.0.0.1")
BIND_PORT = int(os.environ.get("FRIGATE_ONNX_PORT", "5556"))
INPUT_WIDTH = int(os.environ.get("FRIGATE_ONNX_WIDTH", "640"))
INPUT_HEIGHT = int(os.environ.get("FRIGATE_ONNX_HEIGHT", "640"))
SCORE_THRESHOLD = 0.4
NMS_THRESHOLD = 0.4
MAX_DETECTIONS = 20


def log(msg):
    print(f"[frigate-onnx-detector] {msg}", flush=True)


def load_labels(path):
    labels = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(None, 1)
            if len(parts) == 2:
                labels[int(parts[0])] = parts[1].strip()
    return labels


def nms_xyxy(boxes, scores, iou_threshold):
    if len(boxes) == 0:
        return np.empty((0,), dtype=np.int64)
    x1, y1, x2, y2 = boxes[:, 0], boxes[:, 1], boxes[:, 2], boxes[:, 3]
    areas = np.maximum(0.0, x2 - x1) * np.maximum(0.0, y2 - y1)
    order = scores.argsort()[::-1]
    keep = []
    while order.size > 0:
        i = int(order[0])
        keep.append(i)
        if order.size == 1:
            break
        rest = order[1:]
        xx1 = np.maximum(x1[i], x1[rest])
        yy1 = np.maximum(y1[i], y1[rest])
        xx2 = np.minimum(x2[i], x2[rest])
        yy2 = np.minimum(y2[i], y2[rest])
        inter = np.maximum(0.0, xx2 - xx1) * np.maximum(0.0, yy2 - yy1)
        union = areas[i] + areas[rest] - inter
        iou = np.where(union > 0, inter / union, 0.0)
        order = rest[iou <= iou_threshold]
    return np.array(keep, dtype=np.int64)


def postprocess(output, width, height, labels):
    predictions = []
    pred = np.squeeze(output)
    if pred.ndim != 2:
        return predictions
    if pred.shape[0] < pred.shape[1]:
        pred = pred.T
    scores = pred[:, 4:].max(axis=1)
    class_ids = pred[:, 4:].argmax(axis=1)
    mask = scores > SCORE_THRESHOLD
    if not np.any(mask):
        return predictions
    pred = pred[mask]
    scores = scores[mask]
    class_ids = class_ids[mask]
    cx, cy, bw, bh = pred[:, 0], pred[:, 1], pred[:, 2], pred[:, 3]
    boxes = np.stack(
        [cx - bw / 2.0, cy - bh / 2.0, cx + bw / 2.0, cy + bh / 2.0], axis=1
    )
    indices = nms_xyxy(boxes, scores, NMS_THRESHOLD)[:MAX_DETECTIONS]
    for idx in indices:
        b = boxes[idx]
        cls = int(class_ids[idx])
        label = labels.get(cls)
        if not label:
            continue
        predictions.append(
            {
                "confidence": float(scores[idx]),
                "label": label,
                "y_min": max(0, min(height, int(round(b[1] * height / INPUT_HEIGHT)))),
                "x_min": max(0, min(width, int(round(b[0] * width / INPUT_WIDTH)))),
                "y_max": max(0, min(height, int(round(b[3] * height / INPUT_HEIGHT)))),
                "x_max": max(0, min(width, int(round(b[2] * width / INPUT_WIDTH)))),
            }
        )
    return predictions


class Detector:
    def __init__(self):
        self.labels = load_labels(LABELS_PATH)
        so = ort.SessionOptions()
        so.intra_op_num_threads = int(os.environ.get("FRIGATE_ONNX_THREADS", "2"))
        so.inter_op_num_threads = 1
        so.log_severity_level = 3
        providers = ["CUDAExecutionProvider", "CPUExecutionProvider"]
        log(f"loading {MODEL_PATH}")
        self.session = ort.InferenceSession(MODEL_PATH, so, providers=providers)
        active = self.session.get_providers()
        log(f"providers={active}")
        if "CUDAExecutionProvider" not in active:
            raise RuntimeError("CUDAExecutionProvider is not active")
        self.input_name = self.session.get_inputs()[0].name
        self.output_names = [o.name for o in self.session.get_outputs()[:1]]
        log(f"input={self.input_name} {self.session.get_inputs()[0].type}")
        warm = np.zeros((1, 3, INPUT_HEIGHT, INPUT_WIDTH), dtype=np.float32)
        t0 = time.time()
        self.session.run(self.output_names, {self.input_name: warm})
        log(f"warmup={time.time() - t0:.3f}s")

    def infer(self, image_bytes):
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        width, height = img.size
        if (width, height) != (INPUT_WIDTH, INPUT_HEIGHT):
            img = img.resize((INPUT_WIDTH, INPUT_HEIGHT), Image.BILINEAR)
        arr = np.asarray(img, dtype=np.float32) / 255.0
        arr = np.transpose(arr, (2, 0, 1))[None, ...]
        output = self.session.run(self.output_names, {self.input_name: arr})[0]
        return postprocess(output, width, height, self.labels)


DETECTOR = None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        return

    def _json(self, payload, status=200):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        t0 = time.time()
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if self.path.rstrip("/") != "/v1/vision/detection":
                self._json({"success": False, "error": "not found"}, 404)
                return
            form = cgi.FieldStorage(
                fp=self.rfile,
                headers=self.headers,
                environ={
                    "REQUEST_METHOD": "POST",
                    "CONTENT_TYPE": self.headers.get("Content-Type", ""),
                    "CONTENT_LENGTH": str(length),
                },
            )
            if "image" not in form:
                self._json({"success": False, "error": "missing image"}, 400)
                return
            image_bytes = form["image"].file.read()
            predictions = DETECTOR.infer(image_bytes)
            self._json({"success": True, "predictions": predictions})
            if time.time() - getattr(self.server, "last_log", 0) > 60:
                log(f"inference {time.time() - t0:.3f}s predictions={len(predictions)}")
                self.server.last_log = time.time()
        except Exception as exc:
            log(f"request error: {exc!r}")
            self._json({"success": False, "error": str(exc)}, 500)


def main():
    global DETECTOR
    DETECTOR = Detector()
    server = HTTPServer((BIND_HOST, BIND_PORT), Handler)
    server.last_log = 0.0
    log(f"listening on http://{BIND_HOST}:{BIND_PORT}")
    server.serve_forever()


if __name__ == "__main__":
    sys.exit(main() or 0)
