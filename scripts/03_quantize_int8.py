#!/usr/bin/env python3
"""
INT8 quantization of ONNX model for Raspberry Pi 5.
Uses dynamic quantization which is compatible with OpenCV DNN.

Usage:
  python 03_quantize_int8.py --onnx best.onnx

Note: OpenCV 4.6.0 doesn't support QDQ format, so we use dynamic quantization.
"""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="INT8 Quantization (OpenCV DNN compatible)")
    parser.add_argument("--onnx", type=str, required=True,
                        help="Path to FP32 ONNX model")
    parser.add_argument("--output", type=str, default=None,
                        help="Output path (default: <model>_int8.onnx)")
    args = parser.parse_args()

    from onnxruntime.quantization import quantize_dynamic, QuantType

    onnx_path = Path(args.onnx)
    if args.output:
        out_path = Path(args.output)
    else:
        out_path = onnx_path.with_name(onnx_path.stem + "_int8.onnx")

    print(f"Quantizing {onnx_path} -> INT8 (OpenCV DNN compatible)...")

    # Dynamic quantization - OpenCV DNN uyumlu
    quantize_dynamic(
        model_input=str(onnx_path),
        model_output=str(out_path),
        weight_type=QuantType.QUInt8,
    )

    # Compare sizes
    orig_mb = onnx_path.stat().st_size / 1024 / 1024
    quant_mb = out_path.stat().st_size / 1024 / 1024
    print(f"\nQuantization complete!")
    print(f"  FP32:  {orig_mb:.1f} MB")
    print(f"  INT8:  {quant_mb:.1f} MB")
    print(f"  Ratio: {orig_mb/quant_mb:.1f}x smaller")
    print(f"  Output: {out_path}")


if __name__ == "__main__":
    main()
