# Levha Tanıma

Trafik levhalarını gerçek zamanlı tanıyan YOLOv8 tabanlı bir uygulama. Kamera akışı ve video dosyası üzerinden tespit yapabiliyor; sonuçları Next.js tabanlı bir web arayüzünde gösteriyor.

## Mimarisi

```
levha_tanima/
├── backend/          # FastAPI sunucusu (YOLO çıkarımı, WebSocket, video işleme)
├── frontend/         # Next.js web arayüzü
├── models/           # Eğitilmiş model dosyaları (.pt, .onnx)
├── scripts/          # Veri hazırlama ve model dönüştürme scriptleri
├── dataset/          # Ham veri seti
├── yolo_dataset/     # YOLO formatında etiketlenmiş veri seti
└── colab_train.ipynb # Google Colab eğitim notebook'u
```

## Tanınan Levhalar (15 Sınıf)

`20`, `30`, `50` (hız limiti) · `dur` · `durak` · `duz` · `girisyok` · `ilerisag` · `ilerisol` · `sag` · `sagadonulmez` · `sol` · `soladonulmez` · `tehlikeli_saga_donus` · `tehlikeli_sola_donus`

## Kurulum

### Gereksinimler

- Python 3.10+
- Node.js 18+

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Tarayıcıda [http://localhost:3000](http://localhost:3000) adresini aç.

## Kullanım

- **Kamera modu:** Tarayıcı kamerasını kullanarak gerçek zamanlı tespit yapar (WebSocket üzerinden).
- **Video modu:** Video dosyası yükle; kare kare işlenerek sonuçlar ve özet istatistikler gösterilir.

## Model Eğitimi

`colab_train.ipynb` notebook'unu Google Colab'da aç, `data.yaml` yolunu güncelle ve çalıştır.

### Dönüşüm Scriptleri

| Script                        | Açıklama                                 |
| ----------------------------- | ---------------------------------------- |
| `scripts/01_coco_to_yolo.py`  | COCO etiketlerini YOLO formatına çevirir |
| `scripts/02_export_onnx.py`   | `.pt` modeli ONNX'e dışa aktarır         |
| `scripts/03_quantize_int8.py` | ONNX modelini INT8 quantize eder         |
| `scripts/04_convert_hef.py`   | Hailo HEF formatına dönüştürür           |

## API Uç Noktaları

| Uç Nokta              | Açıklama                                   |
| --------------------- | ------------------------------------------ |
| `GET /labels`         | Tanınan sınıf listesini döner              |
| `WS /ws/camera`       | Gerçek zamanlı kamera tespiti (WebSocket)  |
| `POST /process-video` | Video dosyası yükle, SSE ile kare akışı al |
