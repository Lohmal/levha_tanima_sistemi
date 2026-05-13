#!/usr/bin/env python3
"""
ONNX → Hailo HEF Conversion Script

Converts YOLO ONNX model to Hailo Executable Format (HEF) for AI HAT (Hailo-8L).
This script runs on the host PC (x86) with Hailo Dataflow Compiler installed,
or on RPi5 with the Hailo Model Zoo.

===== YÖNTEM 1: Hailo Model Zoo (RPi5 üzerinde, ÖNERİLEN) =====

  # RPi5'te Hailo Model Zoo kullanarak doğrudan dönüşüm:
  hailo optimize best.onnx --hw-arch hailo8l --input-shape 1 3 320 320
  hailo compile best_optimized.har --hw-arch hailo8l -o best.hef

===== YÖNTEM 2: Hailo DFC (PC üzerinde, Docker) =====

  # Docker container ile:
  docker run -v $(pwd):/data hailo/dfc:latest \\
    hailo optimize /data/best.onnx --hw-arch hailo8l --input-shape 1 3 320 320
  docker run -v $(pwd):/data hailo/dfc:latest \\
    hailo compile /data/best_optimized.har --hw-arch hailo8l -o /data/best.hef

===== YÖNTEM 3: Bu script (Hailo SDK gerekli) =====

Usage:
  python 04_convert_hef.py --onnx best.onnx --output best.hef

Gereksinimler:
  pip install hailo-sdk-client  (veya Hailo DFC Docker)
"""

import argparse
import subprocess
import sys
from pathlib import Path


def check_hailo_cli():
    """Check if Hailo CLI tools are available."""
    try:
        result = subprocess.run(
            ["hailo", "--version"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            print(f"  ✓ Hailo CLI: {result.stdout.strip()}")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return False


def optimize_model(onnx_path: str, input_size: int = 320):
    """Run hailo optimize to create HAR file."""
    har_path = Path(onnx_path).with_suffix(".har")

    cmd = [
        "hailo", "optimize",
        str(onnx_path),
        "--hw-arch", "hailo8l",        # Hailo-8L (AI HAT)
        "--input-shape", "1", "3", str(input_size), str(input_size),
        "--output", str(har_path),
    ]

    print(f"\n[Optimize] Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    if result.returncode != 0:
        raise RuntimeError("hailo optimize failed")

    print(f"  ✓ HAR created: {har_path}")
    return str(har_path)


def compile_model(har_path: str, output_path: str):
    """Run hailo compile to create HEF file."""
    cmd = [
        "hailo", "compile",
        str(har_path),
        "--hw-arch", "hailo8l",
        "-o", str(output_path),
    ]

    print(f"\n[Compile] Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    if result.returncode != 0:
        raise RuntimeError("hailo compile failed")

    size_mb = Path(output_path).stat().st_size / 1024 / 1024
    print(f"  ✓ HEF created: {output_path} ({size_mb:.1f} MB)")
    return output_path


def try_ultralytics_export(weights_path: str, input_size: int = 320):
    """
    Alternative: Use Ultralytics built-in Hailo export.
    Requires: pip install ultralytics hailo-sdk-client
    """
    try:
        from ultralytics import YOLO
        model = YOLO(weights_path)
        hef_path = model.export(format="hailo", imgsz=input_size)
        print(f"  ✓ Ultralytics → HEF: {hef_path}")
        return hef_path
    except Exception as e:
        print(f"  ✗ Ultralytics Hailo export failed: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Convert ONNX → Hailo HEF for AI HAT (Hailo-8L)"
    )
    parser.add_argument("--onnx", type=str, required=True,
                        help="Path to ONNX model")
    parser.add_argument("--output", type=str, default=None,
                        help="Output HEF path (default: <model>.hef)")
    parser.add_argument("--input-size", type=int, default=320,
                        help="Model input size (default: 320)")
    parser.add_argument("--weights", type=str, default=None,
                        help="PyTorch weights for Ultralytics export (alternative)")
    args = parser.parse_args()

    print("=" * 60)
    print("ONNX → Hailo HEF Converter")
    print("Target: Hailo-8L (AI HAT, 13 TOPS)")
    print("=" * 60)

    onnx_path = Path(args.onnx)
    if not onnx_path.exists():
        print(f"  ✗ ONNX model not found: {onnx_path}")
        sys.exit(1)

    output_path = args.output or str(onnx_path.with_suffix(".hef"))

    # Method 1: Try Hailo CLI
    if check_hailo_cli():
        print("\nUsing Hailo CLI...")
        har_path = optimize_model(str(onnx_path), args.input_size)
        compile_model(har_path, output_path)
        print(f"\n✓ Done! HEF model: {output_path}")
        print(f"  Copy to RPi5: scp {output_path} pi@raspberrypi:~/levha_tanima/model/")
        return

    # Method 2: Try Ultralytics export
    if args.weights:
        print("\nTrying Ultralytics Hailo export...")
        result = try_ultralytics_export(args.weights, args.input_size)
        if result:
            return

    # Fallback: Print manual instructions
    print("\n" + "=" * 60)
    print("Hailo CLI bulunamadı. Manuel dönüşüm talimatları:")
    print("=" * 60)
    print(f"""
YÖNTEM 1 — RPi5 üzerinde (önerilen):
  # Hailo SDK'yı kur (RPi5'te)
  sudo apt install hailo-all

  # Dönüştür
  hailo optimize {onnx_path} --hw-arch hailo8l --input-shape 1 3 {args.input_size} {args.input_size}
  hailo compile {onnx_path.with_suffix('.har')} --hw-arch hailo8l -o {output_path}

YÖNTEM 2 — Docker ile (PC'de):
  docker pull hailo/dfc:latest
  docker run -v $(pwd):/data hailo/dfc:latest \\
    bash -c "hailo optimize /data/{onnx_path.name} --hw-arch hailo8l \\
             --input-shape 1 3 {args.input_size} {args.input_size} && \\
             hailo compile /data/{onnx_path.stem}.har --hw-arch hailo8l \\
             -o /data/{Path(output_path).name}"

YÖNTEM 3 — Hailo Developer Zone:
  1. https://hailo.ai/developer-zone/ adresine gidin
  2. Model Zoo'dan YOLO modelini indirin
  3. Kendi ağırlıklarınızla kalibre edin
""")


if __name__ == "__main__":
    main()
