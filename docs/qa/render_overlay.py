"""Render annotation overlays directly from a source image and CVAT XML."""

from __future__ import annotations

import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
COLORS = {"car": "#00D4FF", "truck": "#FF9D00", "pedestrian": "#FF3B81"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render(image_path: Path, xml_path: Path, output_path: Path, image_id: str | None = None) -> dict:
    image = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(image)
    root = ET.parse(xml_path).getroot()
    found = 0
    for item in root.findall(".//image"):
        name = Path(item.attrib.get("name", "")).stem
        if image_id and name != image_id:
            continue
        if name != image_path.stem:
            continue
        for box in item.findall("box"):
            label = box.attrib["label"]
            xy = tuple(float(box.attrib[key]) for key in ("xtl", "ytl", "xbr", "ybr"))
            color = COLORS.get(label, "#FFFFFF")
            draw.rectangle(xy, outline=color, width=2)
            text = f"{label} ({xy[0]:.1f},{xy[1]:.1f},{xy[2]:.1f},{xy[3]:.1f})"
            bounds = draw.textbbox((0, 0), text)
            tw, th = bounds[2] - bounds[0], bounds[3] - bounds[1]
            tx, ty = max(0, xy[0]), max(0, xy[1] - th - 4)
            draw.rectangle((tx, ty, tx + tw + 4, ty + th + 3), fill=color)
            draw.text((tx + 2, ty + 1), text, fill="black")
            found += 1
        break
    if image_id and found == 0:
        # A selected image can legitimately have an empty label; verify its entry exists.
        if not any(Path(item.attrib.get("name", "")).stem == image_id for item in root.findall(".//image")):
            raise ValueError(f"{image_id} not found in {xml_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path)
    provenance = {
        "image_id": image_path.stem,
        "source_image": image_path.relative_to(ROOT).as_posix() if image_path.is_relative_to(ROOT) else str(image_path),
        "source_image_sha256": sha256(image_path),
        "source_xml": xml_path.relative_to(ROOT).as_posix() if xml_path.is_relative_to(ROOT) else str(xml_path),
        "source_xml_sha256": sha256(xml_path),
        "box_count": found,
        "rendered_overlay": output_path.name,
    }
    output_path.with_suffix(output_path.suffix + ".json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return provenance


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("xml", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--image-id")
    args = parser.parse_args()
    result = render(args.image, args.xml, args.output, args.image_id)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
