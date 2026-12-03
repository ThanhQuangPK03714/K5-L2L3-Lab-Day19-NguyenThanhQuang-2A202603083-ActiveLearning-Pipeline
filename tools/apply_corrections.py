"""Safely apply Coach-approved annotation corrections from the QA manifest."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from core import CLASSES, HEIGHT, WIDTH, Box, read_xml  # noqa: E402

MANIFEST = ROOT / "docs/qa/corrections_proposed.json"


def numbers(value):
    return tuple(float(value[k]) for k in ("xtl", "ytl", "xbr", "ybr"))


def find_box(image, entry):
    boxes = image.findall("box")
    index = entry.get("current_box_index")
    if index is not None and 0 <= int(index) < len(boxes):
        candidate = boxes[int(index)]
        expected = entry.get("current_coordinates_xyxy")
        if expected and all(abs(float(candidate.get(k)) - v) < 0.02 for k, v in zip(("xtl", "ytl", "xbr", "ybr"), numbers(expected))):
            return candidate
    expected = entry.get("current_coordinates_xyxy")
    if expected:
        target = numbers(expected)
        for candidate in boxes:
            actual = tuple(float(candidate.get(k)) for k in ("xtl", "ytl", "xbr", "ybr"))
            if candidate.get("label") == entry.get("current_class") and all(abs(a-b) < 0.02 for a,b in zip(actual,target)):
                return candidate
    raise ValueError(f"Cannot uniquely locate current box: {entry.get('image_id')}")


def validate_xml(path):
    data = read_xml(path)
    errors = []
    for name, (_, boxes) in data.items():
        for index, box in enumerate(boxes, 1):
            if box.label not in CLASSES:
                errors.append(f"{name} box {index}: invalid class {box.label}")
            if not (0 <= box.x1 < box.x2 <= WIDTH and 0 <= box.y1 < box.y2 <= HEIGHT):
                errors.append(f"{name} box {index}: invalid coordinates")
            elif box.y2 - box.y1 < 16:
                errors.append(f"{name} box {index}: height below 16 px")
    if errors:
        raise ValueError("; ".join(errors))


def apply_entry(tree, entry):
    image = tree.getroot().find(f".//image[@name='{entry['image_id']}.jpg']")
    if image is None:
        raise ValueError(f"Image not found in XML: {entry['image_id']}")
    action = entry["action"]
    if action == "ADD_BOX":
        coords = numbers(entry["proposed_coordinates_xyxy"])
        if not entry.get("proposed_class"):
            raise ValueError("ADD_BOX requires proposed_class")
        attrs = dict(zip(("xtl", "ytl", "xbr", "ybr"), (f"{n:.2f}" for n in coords)))
        ET.SubElement(image, "box", label=entry["proposed_class"], **attrs, occluded="0", z_order="0")
    elif action == "REMOVE_BOX":
        image.remove(find_box(image, entry))
    elif action == "UPDATE_BOX":
        box = find_box(image, entry)
        coords = numbers(entry["proposed_coordinates_xyxy"])
        for key, value in zip(("xtl", "ytl", "xbr", "ybr"), coords):
            box.set(key, f"{value:.2f}")
    elif action == "CHANGE_CLASS":
        find_box(image, entry).set("label", entry["proposed_class"])
    else:
        raise ValueError(f"Unsupported correction action: {action}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="validate and preview only")
    mode.add_argument("--apply", action="store_true", help="apply APPROVED manifest entries")
    mode.add_argument("--rollback", type=Path, help="restore a backup XML")
    mode.add_argument("--validate", action="store_true", help="validate an XML without changes")
    parser.add_argument("--round", choices=("round0", "round1", "round2"))
    parser.add_argument("--xml", type=Path, help="XML override for --validate")
    parser.add_argument("--image-ids", nargs="*", help="limit to image IDs")
    args = parser.parse_args()
    if args.rollback:
        target = args.xml or ROOT / "labels/round2.xml"
        shutil.copy2(args.rollback, target)
        log = ROOT / ".agent-cache" / "correction_audit.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"timestamp_utc": datetime.now(timezone.utc).isoformat(), "action": "ROLLBACK",
                                     "target": str(target), "restored_from": str(args.rollback)}, ensure_ascii=False) + "\n")
        print(f"Restored {target} from {args.rollback}")
        return 0
    if args.validate:
        validate_xml(args.xml or ROOT / "labels/round2.xml")
        print("PASS: XML schema, classes, coordinates, and 16 px minimum")
        return 0
    if not args.round:
        parser.error("--round is required for --dry-run or --apply")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    selected = [e for e in manifest if e.get("round") == args.round
                and e.get("action") in {"ADD_BOX", "REMOVE_BOX", "UPDATE_BOX", "CHANGE_CLASS"}
                and e.get("status") in {"PROPOSED_PENDING_COACH", "APPROVED"}]
    if args.image_ids:
        selected = [e for e in selected if e.get("image_id") in set(args.image_ids)]
    if args.apply:
        unapproved = [e["image_id"] for e in selected if e.get("status") != "APPROVED" and e.get("approval_status") != "APPROVED"]
        if unapproved:
            raise SystemExit("Refusing to apply non-approved entries: " + ", ".join(unapproved))
    xml_path = ROOT / "labels" / f"{args.round}.xml"
    tree = ET.parse(xml_path)
    for entry in selected:
        apply_entry(tree, entry)
    if args.dry_run:
        temp = ROOT / ".agent-cache" / f"{args.round}-corrections-dry-run.xml"
        temp.parent.mkdir(parents=True, exist_ok=True)
        tree.write(temp, encoding="utf-8", xml_declaration=True)
        validate_xml(temp)
        print(f"PASS: {len(selected)} candidate corrections validate in {temp}; official labels unchanged")
        return 0
    backup = ROOT / ".agent-cache" / f"{args.round}-{datetime.now().strftime('%Y%m%d-%H%M%S')}.xml.bak"
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(xml_path, backup)
    manifest_backup = backup.with_suffix(".json.bak")
    shutil.copy2(MANIFEST, manifest_backup)
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)
    validate_xml(xml_path)
    for entry in selected:
        before = entry.get("current_coordinates_xyxy")
        entry["applied_coordinates_xyxy"] = entry.get("proposed_coordinates_xyxy")
        entry["status"] = "APPLIED"
        entry["applied_status"] = "APPLIED"
        entry.setdefault("history", []).append({"stage": "APPLIED", "action": entry["action"],
                                                "before": before,
                                                "after": entry.get("proposed_coordinates_xyxy")})
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log = ROOT / ".agent-cache" / "correction_audit.jsonl"
    with log.open("a", encoding="utf-8") as stream:
        for entry in selected:
            stream.write(json.dumps({"timestamp_utc": datetime.now(timezone.utc).isoformat(), "round": args.round,
                                     "image_id": entry["image_id"], "action": entry["action"],
                                     "manifest_status": entry.get("status"), "backup": str(backup)}, ensure_ascii=False) + "\n")
    print(f"Applied {len(selected)} corrections. XML backup: {backup}; manifest backup: {manifest_backup}; audit: {log}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
