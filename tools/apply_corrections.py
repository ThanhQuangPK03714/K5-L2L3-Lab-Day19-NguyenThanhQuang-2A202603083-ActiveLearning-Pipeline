"""Apply only explicitly approved train-label corrections, with hash and rollback guards."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from core import CLASSES, HEIGHT, WIDTH, read_xml  # noqa: E402

MANIFEST = ROOT / "docs/qa/corrections_proposed.json"
COORD_KEYS = ("xtl", "ytl", "xbr", "ybr")
ACTIONS = {"ADD_BOX", "REMOVE_BOX", "UPDATE_BOX", "CHANGE_CLASS"}
ROUND_ORDER = {"round0": 0, "round1": 1, "round2": 2}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def numbers(value):
    return tuple(float(value[k]) for k in COORD_KEYS)


def box_valid(coords):
    x1, y1, x2, y2 = coords
    return 0 <= x1 < x2 <= WIDTH and 0 <= y1 < y2 <= HEIGHT and y2 - y1 >= 16


def find_box(image, entry):
    matches = []
    expected = entry.get("current_coordinates_xyxy")
    for candidate in image.findall("box"):
        actual = tuple(float(candidate.get(k)) for k in COORD_KEYS)
        if (candidate.get("label") == entry.get("current_class") and expected
                and all(abs(a - b) < 0.02 for a, b in zip(actual, numbers(expected)))):
            matches.append(candidate)
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one current box for {entry['image_id']}; found {len(matches)}")
    return matches[0]


def validate_tree(tree):
    errors = []
    root = tree.getroot()
    for image in root.findall(".//image"):
        seen = []
        for index, node in enumerate(image.findall("box"), 1):
            label = node.get("label")
            coords = tuple(float(node.get(k)) for k in COORD_KEYS)
            if label not in CLASSES:
                errors.append(f"{image.get('name')} box {index}: invalid class {label}")
            if not box_valid(coords):
                errors.append(f"{image.get('name')} box {index}: invalid coordinates/height {coords}")
            for old_label, old_coords in seen:
                if label == old_label and all(abs(a - b) < 0.01 for a, b in zip(coords, old_coords)):
                    errors.append(f"{image.get('name')} box {index}: duplicate box {coords}")
            seen.append((label, coords))
    if errors:
        raise ValueError("; ".join(errors))


def image_node(tree, image_id):
    for image in tree.getroot().findall(".//image"):
        if image.get("name") == f"{image_id}.jpg":
            return image
    raise ValueError(f"Image not found in XML: {image_id}")


def apply_entry(tree, entry):
    image = image_node(tree, entry["image_id"])
    action = entry["action"]
    if action == "ADD_BOX":
        coords = numbers(entry["proposed_coordinates_xyxy"])
        if not box_valid(coords):
            raise ValueError(f"Invalid proposed box for {entry['image_id']}: {coords}")
        label = entry.get("proposed_class")
        for old in image.findall("box"):
            oldcoords = tuple(float(old.get(k)) for k in COORD_KEYS)
            if old.get("label") == label and all(abs(a - b) < 0.01 for a, b in zip(coords, oldcoords)):
                raise ValueError(f"Refusing duplicate box for {entry['image_id']}: {coords}")
        attrs = dict(zip(COORD_KEYS, (f"{n:.2f}" for n in coords)))
        ET.SubElement(image, "box", label=label, **attrs, occluded="0", z_order="0")
    elif action == "REMOVE_BOX":
        image.remove(find_box(image, entry))
    elif action == "UPDATE_BOX":
        box = find_box(image, entry)
        coords = numbers(entry["proposed_coordinates_xyxy"])
        if not box_valid(coords):
            raise ValueError(f"Invalid proposed box for {entry['image_id']}: {coords}")
        for key, value in zip(COORD_KEYS, coords):
            box.set(key, f"{value:.2f}")
    elif action == "CHANGE_CLASS":
        label = entry.get("proposed_class")
        if label not in CLASSES:
            raise ValueError(f"Invalid proposed class for {entry['image_id']}: {label}")
        find_box(image, entry).set("label", label)
    else:
        raise ValueError(f"Unsupported correction action: {action}")


def verified_approvals(manifest, decisions, round_name=None, image_ids=None):
    records = decisions.get("decisions", [])
    reviewer = decisions.get("reviewer", "").strip()
    authority = decisions.get("authority", "").strip()
    if not reviewer or not authority:
        raise ValueError("Decision export must identify reviewer and approval authority")
    approved = [d for d in records if d.get("decision") == "APPROVE"]
    selected = []
    selected_decisions = {}
    for decision in approved:
        image_id = decision.get("image_id")
        entry = next((e for e in manifest if e.get("image_id") == image_id
                      and e.get("action") in ACTIONS and e.get("round") in ROUND_ORDER), None)
        if not entry:
            # A review export also contains KEEP/REJECT decisions and locked-test cases.
            # They are recorded for review, but can never become correction operations.
            continue
        if round_name and entry["round"] != round_name:
            continue
        if image_ids and image_id not in image_ids:
            continue
        if decision.get("action") != entry.get("action") or decision.get("proposed_coordinates_xyxy") != entry.get("proposed_coordinates_xyxy"):
            raise ValueError(f"Approved decision does not match proposal for {image_id}")
        if not decision.get("decided_at"):
            raise ValueError(f"Approval timestamp missing for {image_id}")
        selected.append(entry)
        selected_decisions[image_id] = decision
    if not selected:
        raise ValueError("No APPROVE decisions matched train corrections")
    return selected, {"reviewer": reviewer, "authority": authority, "decisions": selected_decisions}


def atomic_write(tree, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    os.close(fd)
    temp = Path(temp_name)
    try:
        tree.write(temp, encoding="utf-8", xml_declaration=True)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def phase_to_retrain(rounds):
    return min(rounds, key=ROUND_ORDER.__getitem__)


def assert_not_locked_test(path):
    if path.resolve() == (ROOT / "labels/test.xml").resolve():
        raise ValueError("Refusing to modify locked test.xml")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--rollback", type=Path)
    mode.add_argument("--validate", action="store_true")
    parser.add_argument("--round", choices=tuple(ROUND_ORDER))
    parser.add_argument("--xml", type=Path)
    parser.add_argument("--decisions", type=Path, help="review JSON exported by docs/qa/review.html")
    parser.add_argument("--image-ids", nargs="*")
    args = parser.parse_args(argv)
    if args.rollback:
        target = args.xml or ROOT / "labels/round2.xml"
        try:
            assert_not_locked_test(target)
        except ValueError as error:
            raise SystemExit(str(error)) from error
        validate_tree(ET.parse(args.rollback))
        previous_hash = sha256(target) if target.exists() else None
        shutil.copy2(args.rollback, target)
        log = ROOT / ".agent-cache" / "correction_audit.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"timestamp_utc": datetime.now(timezone.utc).isoformat(), "action": "ROLLBACK",
                                     "target": str(target), "previous_sha256": previous_hash,
                                     "restored_from": str(args.rollback), "restored_sha256": sha256(target)}, ensure_ascii=False) + "\n")
        print(f"Restored {target} from {args.rollback}; verify using --validate --xml")
        return 0
    if args.validate:
        tree = ET.parse(args.xml or ROOT / "labels/round2.xml")
        validate_tree(tree)
        print("PASS: classes, coordinates, minimum heights, and duplicate checks")
        return 0
    if not args.round or not args.decisions:
        parser.error("--dry-run/--apply require --round and --decisions")
    xml_path = (args.xml or ROOT / "labels" / f"{args.round}.xml").resolve()
    try:
        assert_not_locked_test(xml_path)
    except ValueError as error:
        raise SystemExit(str(error)) from error
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    approvals = json.loads(args.decisions.read_text(encoding="utf-8"))
    selected, approval_info = verified_approvals(manifest, approvals, args.round, set(args.image_ids or []))
    phase_entries = [e for e in manifest if e.get("round") == args.round and e.get("action") in ACTIONS
                     and e.get("status") in {"PROPOSED_PENDING_COACH", "APPROVED", "APPLIED"}]
    hashes = {e.get("source_xml_sha256") for e in phase_entries}
    if not hashes or None in hashes:
        raise SystemExit(f"Manifest lacks source_xml_sha256 for {args.round}; refusing correction")
    if len(hashes) != 1:
        raise SystemExit(f"Inconsistent source_xml_sha256 values for {args.round}; refusing correction")
    expected = next(iter(hashes))
    actual = sha256(xml_path)
    if actual != expected:
        raise SystemExit(f"XML hash mismatch for {xml_path}: expected {expected}, got {actual}")
    tree = ET.parse(xml_path)
    for entry in selected:
        apply_entry(tree, entry)
    validate_tree(tree)
    rounds = {e["round"] for e in selected}
    earliest = phase_to_retrain(rounds)
    print(f"Approved corrections: {len(selected)}; phase to retrain: {earliest}")
    for entry in selected:
        print(f"  {entry['image_id']}: {entry['action']} {entry.get('current_coordinates_xyxy')} -> {entry.get('proposed_coordinates_xyxy')}")
    if args.dry_run:
        print("PASS: dry-run validated in memory; labels and manifest unchanged")
        return 0
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    audit_dir = ROOT / ".agent-cache" / "corrections" / stamp
    audit_dir.mkdir(parents=True, exist_ok=False)
    backup = audit_dir / xml_path.name
    shutil.copy2(xml_path, backup)
    manifest_backup = audit_dir / "corrections_proposed.json"
    shutil.copy2(MANIFEST, manifest_backup)
    atomic_write(tree, xml_path)
    after_hash = sha256(xml_path)
    for entry in phase_entries:
        entry["source_xml_sha256"] = after_hash
    for entry in selected:
        entry["status"] = "APPLIED"
        entry["applied_status"] = "APPLIED"
        entry["applied_coordinates_xyxy"] = entry.get("proposed_coordinates_xyxy")
        entry.setdefault("history", []).append({"stage": "APPLIED", "action": entry["action"],
                                                "reviewer": approval_info["reviewer"],
                                                "authority": approval_info["authority"],
                                                "decision_timestamp": approval_info["decisions"][entry["image_id"]].get("decided_at"),
                                                "reviewer_explanation": approval_info["decisions"][entry["image_id"]].get("explanation", ""),
                                                "before": entry.get("current_coordinates_xyxy"),
                                                "after": entry.get("proposed_coordinates_xyxy")})
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log_record = {"timestamp_utc": datetime.now(timezone.utc).isoformat(), "round": args.round,
                  "source_xml_sha256": actual, "result_xml_sha256": after_hash,
                  "backup_xml": str(backup.relative_to(ROOT)), "manifest_backup": str(manifest_backup.relative_to(ROOT)),
                  "reviewer": approval_info["reviewer"], "authority": approval_info["authority"],
                  "earliest_retrain_phase": earliest,
                  "corrections": [{"image_id": e["image_id"], "action": e["action"],
                                   "before": e.get("current_coordinates_xyxy"),
                                   "after": e.get("proposed_coordinates_xyxy"),
                                   "decision_timestamp": approval_info["decisions"][e["image_id"]].get("decided_at"),
                                   "reviewer_explanation": approval_info["decisions"][e["image_id"]].get("explanation", "")}
                                  for e in selected]}
    log = ROOT / ".agent-cache" / "correction_audit.jsonl"
    with log.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(log_record, ensure_ascii=False) + "\n")
    print(f"Applied corrections; XML backup: {backup}; provenance: {log}")
    print(f"Earliest dependent retrain phase: {earliest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
