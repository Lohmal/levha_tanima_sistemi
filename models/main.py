import cv2
from ultralytics import YOLO

# ==============================
# MODELİ YÜKLE
# ==============================
# Kendi modelin varsa bunu kullan:
# model = YOLO("runs/detect/train/weights/best.pt")

# Test için hazır YOLOv8 modeli:
model = YOLO("best.onnx")


# ==============================
# KAMERAYI AÇ
# ==============================
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Kamera açılamadı.")
    exit()

print("Kamera başlatıldı. Çıkmak için Q tuşuna bas.")


# ==============================
# CANLI GÖRÜNTÜ DÖNGÜSÜ
# ==============================
while True:
    ret, frame = cap.read()

    if not ret:
        print("Kameradan görüntü alınamadı.")
        break

    # Görüntüyü yeniden boyutlandır
    frame = cv2.resize(frame, (640, 480))

    # YOLO tahmini
    results = model(frame, conf=0.5)

    # Sonuçları frame üzerine çiz
    annotated_frame = results[0].plot()

    # Görüntüyü göster
    cv2.imshow("YOLO Kamera - Resize", annotated_frame)

    # Q tuşuna basılırsa çık
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


# ==============================
# TEMİZLEME
# ==============================
cap.release()
cv2.destroyAllWindows()