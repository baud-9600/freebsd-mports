#!/usr/bin/env python3
"""Frigate ZMQ detector sidecar backed by CUDA ONNX Runtime (Linuxulator).

Protocol matches frigate/detectors/plugins/zmq_ipc.py:
  request  [header_json, tensor_bytes]
  response [header_json, detections_20x6_float32_bytes]
"""

import json
import os
import sys
import time

import numpy as np
import onnxruntime as ort
import zmq

MODEL_PATH = os.environ.get("FRIGATE_ONNX_MODEL", "/catalogue/yolov9t-640.onnx")
BIND_ENDPOINT = os.environ.get("FRIGATE_ONNX_BIND", "tcp://127.0.0.1:5555")
SCORE_THRESHOLD = 0.4
NMS_THRESHOLD = 0.4
MAX_DETECTIONS = 20


def log(msg):
    print(f"[frigate-onnx-detector] {msg}", flush=True)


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


def postprocess(output, width, height):
    detections = np.zeros((MAX_DETECTIONS, 6), dtype=np.float32)
    pred = np.squeeze(output)
    if pred.ndim != 2:
        return detections
    if pred.shape[0] < pred.shape[1]:
        pred = pred.T
    scores = pred[:, 4:].max(axis=1)
    class_ids = pred[:, 4:].argmax(axis=1)
    mask = scores > SCORE_THRESHOLD
    if not np.any(mask):
        return detections
    pred = pred[mask]
    scores = scores[mask]
    class_ids = class_ids[mask]
    cx, cy, bw, bh = pred[:, 0], pred[:, 1], pred[:, 2], pred[:, 3]
    boxes = np.stack(
        [cx - bw / 2.0, cy - bh / 2.0, cx + bw / 2.0, cy + bh / 2.0], axis=1
    )
    indices = nms_xyxy(boxes, scores, NMS_THRESHOLD)[:MAX_DETECTIONS]
    for n, idx in enumerate(indices):
        b = boxes[idx]
        detections[n] = [
            float(class_ids[idx]),
            float(scores[idx]),
            max(0.0, min(1.0, b[1] / height)),
            max(0.0, min(1.0, b[0] / width)),
            max(0.0, min(1.0, b[3] / height)),
            max(0.0, min(1.0, b[2] / width)),
        ]
    return detections


def main():
    so = ort.SessionOptions()
    so.intra_op_num_threads = int(os.environ.get("FRIGATE_ONNX_THREADS", "2"))
    so.inter_op_num_threads = 1
    so.log_severity_level = 3
    providers = ["CUDAExecutionProvider", "CPUExecutionProvider"]
    log(f"loading {MODEL_PATH}")
    session = ort.InferenceSession(MODEL_PATH, so, providers=providers)
    active = session.get_providers()
    log(f"providers={active}")
    if "CUDAExecutionProvider" not in active:
        log("CUDAExecutionProvider is not active; refusing CPU fallback")
        return 1
    input_name = session.get_inputs()[0].name
    input_type = session.get_inputs()[0].type
    log(f"input={input_name} {input_type} outputs={len(session.get_outputs())}")
    warm = np.zeros((1, 3, 640, 640), dtype=np.float32)
    t0 = time.time()
    session.run([session.get_outputs()[0].name], {input_name: warm})
    log(f"warmup={time.time() - t0:.3f}s")

    ctx = zmq.Context()
    sock = ctx.socket(zmq.REP)
    sock.bind(BIND_ENDPOINT)
    log(f"listening on {BIND_ENDPOINT}")
    zero = json.dumps({"shape": [MAX_DETECTIONS, 6], "dtype": "float32"}).encode()
    last_log = 0.0
    while True:
        frames = sock.recv_multipart()
        if not frames:
            sock.send_multipart([zero, np.zeros((MAX_DETECTIONS, 6), dtype=np.float32).tobytes()])
            continue
        try:
            header = json.loads(frames[0].decode("utf-8"))
        except Exception as exc:
            log(f"bad header: {exc}")
            sock.send_multipart([zero, np.zeros((MAX_DETECTIONS, 6), dtype=np.float32).tobytes()])
            continue
        if header.get("model_request"):
            reply = json.dumps({"model_available": True, "model_loaded": True}).encode()
            sock.send(reply)
            log(f"model_request {header.get('model_name')} -> available/loaded")
            continue
        if header.get("model_data"):
            reply = json.dumps({"model_saved": True, "model_loaded": True}).encode()
            sock.send(reply)
            log("model_data -> saved/loaded")
            continue
        if len(frames) < 2 or "shape" not in header:
            sock.send_multipart([zero, np.zeros((MAX_DETECTIONS, 6), dtype=np.float32).tobytes()])
            continue
        try:
            dtype = np.dtype(header.get("dtype", "float32"))
            shape = tuple(header["shape"])
            tensor = np.frombuffer(frames[1], dtype=dtype).reshape(shape)
            if tensor.dtype != np.float32:
                tensor = tensor.astype(np.float32)
            output = session.run([session.get_outputs()[0].name], {input_name: tensor})[0]
            if shape[-1] == 3 and shape[1] != 3:
                height, width = shape[1], shape[2]
            else:
                height, width = shape[2], shape[3]
            detections = postprocess(output, width, height)
            reply_header = json.dumps({"shape": [MAX_DETECTIONS, 6], "dtype": "float32"}).encode()
            sock.send_multipart([reply_header, detections.tobytes()])
            now = time.time()
            if now - last_log > 60:
                log(f"inference ok shape={shape} max_score={float(detections[0][1]):.3f}")
                last_log = now
        except Exception as exc:
            log(f"inference error: {exc!r}")
            sock.send_multipart([zero, np.zeros((MAX_DETECTIONS, 6), dtype=np.float32).tobytes()])


if __name__ == "__main__":
    sys.exit(main() or 0)
