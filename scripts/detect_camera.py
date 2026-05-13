#!/usr/bin/env python3
"""
Real-time traffic sign detection using libcamera + ONNX Runtime on RPi5.
Usage: python3 detect_camera.py
"""
import cv2
import numpy as np
import onnxruntime as ort
import time
from pathlib import Path

# Configuration
MODEL_PATH = "models/best.onnx"
LABELS_PATH = "models/labels.txt"
IMGSZ = 320
CONF_THRESH = 0.5

# Colors for each class (BGR)
COLORS = [
    (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255),
    (0, 255, 255), (128, 0, 0), (0, 128, 0), (0, 0, 128), (128, 128, 0),
    (128, 0, 128), (0, 128, 128), (64, 0, 0), (0, 64, 0), (0, 0, 64)
]


def load_labels(path: str) -> list:
    """Load class labels from file."""
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]


def preprocess(frame: np.ndarray) -> tuple:
    """Preprocess frame for YOLO inference."""
    h, w = frame.shape[:2]
    
    # Resize with letterbox
    scale = min(IMGSZ / h, IMGSZ / w)
    new_w, new_h = int(w * scale), int(h * scale)
    resized = cv2.resize(frame, (new_w, new_h))
    
    # Pad to square
    pad_w = (IMGSZ - new_w) // 2
    pad_h = (IMGSZ - new_h) // 2
    padded = cv2.copyMakeBorder(resized, pad_h, IMGSZ - new_h - pad_h,
                                 pad_w, IMGSZ - new_w - pad_w,
                                 cv2.BORDER_CONSTANT, value=(114, 114, 114))
    
    # Convert to blob
    blob = padded.astype(np.float32) / 255.0
    blob = blob.transpose(2, 0, 1)  # HWC -> CHW
    blob = np.expand_dims(blob, 0)  # Add batch
    
    return blob, scale, pad_w, pad_h


def postprocess(outputs: np.ndarray, scale: float, pad_w: int, pad_h: int,
                orig_w: int, orig_h: int) -> list:
    """Convert YOLO output to detections."""
    detections = []
    
    for det in outputs[0]:
        x1, y1, x2, y2, conf, cls_id = det
        if conf < CONF_THRESH:
            continue
        
        # Remove padding and scale back
        x1 = (x1 - pad_w) / scale
        y1 = (y1 - pad_h) / scale
        x2 = (x2 - pad_w) / scale
        y2 = (y2 - pad_h) / scale
        
        # Clip to image bounds
        x1 = max(0, min(x1, orig_w))
        y1 = max(0, min(y1, orig_h))
        x2 = max(0, min(x2, orig_w))
        y2 = max(0, min(y2, orig_h))
        
        detections.append({
            'bbox': (int(x1), int(y1), int(x2), int(y2)),
            'conf': float(conf),
            'class_id': int(cls_id)
        })
    
    return detections


def draw_detections(frame: np.ndarray, detections: list, labels: list) -> np.ndarray:
    """Draw bounding boxes and labels on frame."""
    for det in detections:
        x1, y1, x2, y2 = det['bbox']
        cls_id = det['class_id']
        conf = det['conf']
        
        color = COLORS[cls_id % len(COLORS)]
        label = f"{labels[cls_id]}: {conf:.2f}"
        
        # Draw box
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        
        # Draw label background
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
        cv2.rectangle(frame, (x1, y1 - th - 10), (x1 + tw + 4, y1), color, -1)
        cv2.putText(frame, label, (x1 + 2, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    
    return frame


def main():
    print("Levha Tanima - Traffic Sign Detection")
    print("=" * 40)
    
    # Load model
    print(f"Loading model: {MODEL_PATH}")
    sess = ort.InferenceSession(MODEL_PATH, providers=['CPUExecutionProvider'])
    input_name = sess.get_inputs()[0].name
    
    # Load labels
    labels = load_labels(LABELS_PATH)
    print(f"Loaded {len(labels)} classes: {labels}")
    
    # Open camera (libcamera for RPi5)
    print("Opening camera...")
    
    # Try libcamera first, then fallback to V4L2
    cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("ERROR: Cannot open camera!")
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    print("Camera opened. Press 'q' to quit.")
    print("-" * 40)
    
    fps_counter = 0
    fps_time = time.time()
    fps = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break
        
        orig_h, orig_w = frame.shape[:2]
        
        # Preprocess
        blob, scale, pad_w, pad_h = preprocess(frame)
        
        # Inference
        t0 = time.time()
        outputs = sess.run(None, {input_name: blob})
        inference_time = (time.time() - t0) * 1000
        
        # Postprocess
        detections = postprocess(outputs[0], scale, pad_w, pad_h, orig_w, orig_h)
        
        # Draw
        frame = draw_detections(frame, detections, labels)
        
        # FPS counter
        fps_counter += 1
        if time.time() - fps_time >= 1.0:
            fps = fps_counter
            fps_counter = 0
            fps_time = time.time()
        
        # Draw info
        info = f"FPS: {fps} | Inference: {inference_time:.1f}ms | Detections: {len(detections)}"
        cv2.putText(frame, info, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Show
        cv2.imshow("Levha Tanima", frame)
        
        # Print detections
        if detections:
            for det in detections:
                print(f"  [{labels[det['class_id']]}] conf={det['conf']:.2f} bbox={det['bbox']}")
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("Done.")


if __name__ == "__main__":
    main()
