"""Check local file references in QA Markdown, JSON, and CSV records."""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[2]
QA = Path(__file__).resolve().parent
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
PATH_RE = re.compile(
    r"(?:\.\.?/|(?:docs|data|labels|results|selections|prelabels|tools|models|evidence|proposals)/)"
    r"[^\s`'\"]+?\.(?:md|json|csv|jpg|jpeg|png|xml|txt|pt|py)"
)
ROOT_PREFIXES = (
    "docs/", "data/", "labels/", "results/", "selections/", "prelabels/", "tools/", "models/"
)


class UnsafeReference(ValueError):
    """A local reference resolves outside the repository."""


def resolve_reference(source: Path, raw: str, root: Path = ROOT) -> Path | None:
    value = unquote(raw.strip().strip("<>"))
    parsed = urlsplit(value)
    if parsed.scheme or value.startswith("#"):
        return None
    value = parsed.path
    if not value:
        return None
    candidate = (root / value) if value.startswith(ROOT_PREFIXES) else (source.parent / value)
    resolved = candidate.resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise UnsafeReference(raw) from exc
    return resolved


def references(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    found: list[str] = []
    if path.suffix.lower() == ".md":
        for target in LINK_RE.findall(text):
            target = target.split()[0].strip("<>")
            if target:
                found.append(target)
        found.extend(PATH_RE.findall(text))
    elif path.suffix.lower() == ".json":
        def walk(value):
            if isinstance(value, dict):
                for item in value.values():
                    yield from walk(item)
            elif isinstance(value, list):
                for item in value:
                    yield from walk(item)
            elif isinstance(value, str):
                yield from PATH_RE.findall(value)
        found.extend(walk(json.loads(text)))
    elif path.suffix.lower() == ".csv":
        for row in csv.DictReader(text.splitlines()):
            for value in row.values():
                if value:
                    found.extend(PATH_RE.findall(value))
    # Preserve order while avoiding double checks for Markdown links also matched as paths.
    return list(dict.fromkeys(found))


def check_file_references(path: Path, root: Path = ROOT):
    checked = 0
    broken: list[str] = []
    unsafe: list[str] = []
    for raw in references(path):
        try:
            target = resolve_reference(path, raw, root)
        except UnsafeReference:
            unsafe.append(raw)
            continue
        if target is None:
            continue
        checked += 1
        if not target.is_file():
            broken.append(raw)
    return checked, broken, unsafe


def main() -> int:
    checked = 0
    broken: list[str] = []
    unsafe: list[str] = []
    for path in sorted(QA.iterdir()):
        if path.suffix.lower() not in {".md", ".json", ".csv"}:
            continue
        file_checked, file_broken, file_unsafe = check_file_references(path)
        checked += file_checked
        broken.extend(f"{path.relative_to(ROOT).as_posix()}: {raw}" for raw in file_broken)
        unsafe.extend(f"{path.relative_to(ROOT).as_posix()}: {raw}" for raw in file_unsafe)
    if broken or unsafe:
        print(f"FAIL: {len(broken)} missing, {len(unsafe)} unsafe references (checked {checked})")
        print("\n".join([*(f"MISSING {item}" for item in broken), *(f"UNSAFE {item}" for item in unsafe)]))
        return 1
    print(f"PASS: {checked} local references resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
