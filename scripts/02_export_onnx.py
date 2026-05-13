#!/usr/bin/env python3
"""
Export trained YOLO model to ONNX format optimized for Raspberry Pi 5.
Input size: 320x320 for speed.

Usage:
  python 02_export_onnx.py --weights runs/detect/train/weights/best.pt --imgsz 320
"""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Export YOLO → ONNX")
    parser.add_argument("--weights", type=str, required=True,
                        help="Path to best.pt weights")
    parser.add_argument("--imgsz", type=int, default=320,
                        help="Input image size (default: 320)")
    parser.add_argument("--opset", type=int, default=17,
                        help="ONNX opset version")
    parser.add_argument("--simplify", action="store_true", default=True,
                        help="Simplify ONNX graph")
    args = parser.parse_args()

    from ultralytics import YOLO

    print(f"Loading model from {args.weights}...")
    model = YOLO(args.weights)

    print(f"Exporting to ONNX (imgsz={args.imgsz}, opset={args.opset})...")
    out = model.export(
        format="onnx",
        imgsz=args.imgsz,
        opset=args.opset,
        simplify=args.simplify,
        dynamic=False,          # Static shape for RPi5 performance
        half=False,             # FP32 (quantize separately)
    )
    print(f"✓ ONNX exported → {out}")
    print(f"  Input shape: 1x3x{args.imgsz}x{args.imgsz}")
    print(f"  Next step: python 03_quantize_int8.py --onnx {out}")


if __name__ == "__main__":
    main()
