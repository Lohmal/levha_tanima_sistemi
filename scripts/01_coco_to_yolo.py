#!/usr/bin/env python3
"""
COCO → YOLO format converter.
Creates yolo_dataset/{train,val,test}/{images,labels} from dataset/{train,val,test}.

YOLO label format per line:  class_id  x_center  y_center  width  height
All values normalized [0,1].  class_id is 0-indexed.
"""
import json, shutil, os, sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
COCO_DIR = ROOT / "dataset"
YOLO_DIR = ROOT / "yolo_dataset"
SPLITS = ["train", "val", "test"]


def convert_split(split: str) -> dict:
    src = COCO_DIR / split
    ann_file = src / "_annotations.coco.json"
    if not ann_file.exists():
        print(f"  [SKIP] {ann_file} not found")
        return {}

    with open(ann_file, "r", encoding="utf-8") as f:
        coco = json.load(f)

    # Build lookup: image_id -> image info
    id2img = {img["id"]: img for img in coco["images"]}

    # Category mapping: COCO id (1-based) -> YOLO id (0-based)
    cat_map = {cat["id"]: idx for idx, cat in enumerate(
        sorted(coco["categories"], key=lambda c: c["id"])
    )}
    cat_names = [cat["name"] for cat in sorted(coco["categories"], key=lambda c: c["id"])]

    # Output dirs
    img_out = YOLO_DIR / split / "images"
    lbl_out = YOLO_DIR / split / "labels"
    img_out.mkdir(parents=True, exist_ok=True)
    lbl_out.mkdir(parents=True, exist_ok=True)

    # Group annotations by image_id
    from collections import defaultdict
    img_anns = defaultdict(list)
    for ann in coco["annotations"]:
        img_anns[ann["image_id"]].append(ann)

    stats = Counter()
    copied = 0

    for img_id, img_info in id2img.items():
        fname = img_info["file_name"]
        img_w = img_info["width"]
        img_h = img_info["height"]
        src_path = src / fname

        if not src_path.exists():
            stats["missing_image"] += 1
            continue

        # Copy image
        dst_img = img_out / fname
        if not dst_img.exists():
            shutil.copy2(src_path, dst_img)
        copied += 1

        # Write label file
        stem = Path(fname).stem
        lbl_file = lbl_out / f"{stem}.txt"
        lines = []
        for ann in img_anns.get(img_id, []):
            cid = cat_map[ann["category_id"]]
            # COCO bbox: [x_min, y_min, box_w, box_h]
            bx, by, bw, bh = [float(v) for v in ann["bbox"]]
            # Convert to YOLO: center_x, center_y, w, h (normalized)
            cx = (bx + bw / 2.0) / img_w
            cy = (by + bh / 2.0) / img_h
            nw = bw / img_w
            nh = bh / img_h
            # Clamp to [0, 1]
            cx = max(0.0, min(1.0, cx))
            cy = max(0.0, min(1.0, cy))
            nw = max(0.0, min(1.0, nw))
            nh = max(0.0, min(1.0, nh))
            lines.append(f"{cid} {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}")
            stats[cat_names[cid]] += 1

        with open(lbl_file, "w") as f:
            f.write("\n".join(lines))
        if not lines:
            stats["no_annotation"] += 1

    print(f"  {split}: {copied} images, {sum(v for k,v in stats.items() if k not in ('missing_image','no_annotation'))} boxes")
    if stats["missing_image"]:
        print(f"    WARNING: {stats['missing_image']} missing images")
    if stats["no_annotation"]:
        print(f"    INFO: {stats['no_annotation']} images with no annotations (background)")

    return {"cat_names": cat_names, "cat_map": cat_map, "stats": dict(stats)}


def write_data_yaml(cat_names: list):
    """Write YOLO data.yaml config."""
    yaml_path = ROOT / "data.yaml"
    lines = [
        f"path: {YOLO_DIR.as_posix()}",
        f"train: train/images",
        f"val: val/images",
        f"test: test/images",
        "",
        f"nc: {len(cat_names)}",
        f"names: {cat_names}",
    ]
    yaml_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n  data.yaml written → {yaml_path}")


def main():
    print("=" * 60)
    print("COCO → YOLO Format Converter")
    print("=" * 60)

    if YOLO_DIR.exists():
        print(f"  Removing existing {YOLO_DIR}...")
        shutil.rmtree(YOLO_DIR)

    cat_names = None
    for split in SPLITS:
        print(f"\nConverting {split}...")
        result = convert_split(split)
        if result and cat_names is None:
            cat_names = result["cat_names"]

    if cat_names:
        write_data_yaml(cat_names)

    print("\n✓ Done! YOLO dataset ready at:", YOLO_DIR)
    print("  Classes:", cat_names)


if __name__ == "__main__":
    main()
