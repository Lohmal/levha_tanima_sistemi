import asyncio
import base64
import json
import os
import tempfile

import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from ultralytics import YOLO

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "..", "models", "best.pt")
LABELS_PATH = os.path.join(BASE_DIR, "..", "models", "labels.txt")

app = FastAPI(title="Levha Tanıma API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Model yükleniyor...")
model = YOLO(MODEL_PATH)

with open(LABELS_PATH) as f:
    labels = [line.strip() for line in f if line.strip()]

print(f"Model hazır. {len(labels)} sınıf yüklendi.")


def infer(frame: np.ndarray):
    results = model(frame, conf=0.5, verbose=False)
    annotated = results[0].plot()
    detections = []
    for box in results[0].boxes:
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        label = labels[cls_id] if cls_id < len(labels) else str(cls_id)
        detections.append({"label": label, "confidence": round(conf * 100, 1)})
    return annotated, detections


@app.get("/labels")
def get_labels():
    return {"labels": labels}


@app.websocket("/ws/camera")
async def camera_websocket(websocket: WebSocket):
    await websocket.accept()
    loop = asyncio.get_event_loop()
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)

            img_bytes = base64.b64decode(msg["frame"])
            arr = np.frombuffer(img_bytes, np.uint8)
            frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if frame is None:
                continue

            frame = cv2.resize(frame, (640, 480))
            annotated, detections = await loop.run_in_executor(None, infer, frame)

            _, buf = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 80])
            frame_b64 = base64.b64encode(buf).decode("utf-8")

            await websocket.send_text(json.dumps({"frame": frame_b64, "detections": detections}))
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"Camera WS error: {e}")


@app.post("/process-video")
async def process_video(file: UploadFile = File(...)):
    loop = asyncio.get_event_loop()

    async def generate():
        tmp_path = None
        try:
            ext = os.path.splitext(file.filename or ".mp4")[1] or ".mp4"
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
                tmp.write(await file.read())
                tmp_path = tmp.name

            cap = cv2.VideoCapture(tmp_path)
            total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            count = 0
            summary: dict[str, int] = {}

            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                count += 1
                frame = cv2.resize(frame, (640, 480))

                annotated, detections = await loop.run_in_executor(None, infer, frame)

                for d in detections:
                    summary[d["label"]] = summary.get(d["label"], 0) + 1

                _, buf = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 75])
                frame_b64 = base64.b64encode(buf).decode("utf-8")

                progress = round(count / total * 100, 1) if total > 0 else 0
                payload = json.dumps({
                    "type": "frame",
                    "frame": frame_b64,
                    "frame_number": count,
                    "total_frames": total,
                    "progress": progress,
                    "detections": detections,
                })
                yield f"data: {payload}\n\n"
                await asyncio.sleep(0)

            cap.release()
            yield f"data: {json.dumps({'type': 'done', 'total_frames': count, 'summary': summary})}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
