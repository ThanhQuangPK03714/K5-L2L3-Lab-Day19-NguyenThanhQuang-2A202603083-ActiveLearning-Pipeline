"""Check local file references in the QA Markdown, JSON, and CSV records."""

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
    r"(?:\.\.?/|(?:docs|data|labels|results|selections|prelabels|tools|models|evidence)/)"
    r"[^\s`'\"]+?\.(?:md|json|csv|jpg|jpeg|png|xml|txt|pt|py)"
)


def resolve_reference(source: Path, raw: str) -> Path | None:
    value = unquote(raw.strip().strip("<>"))
    parsed = urlsplit(value)
    if parsed.scheme or value.startswith("#"):
        return None
    value = parsed.path
    if not value:
        return None
    root_prefixes = ("docs/", "data/", "labels/", "results/", "selections/", "prelabels/", "tools/", "models/")
    candidate = (ROOT / value) if value.startswith(root_prefixes) else (source.parent / value)
    return candidate.resolve()


def references(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".md":
        for (target,) in LINK_RE.findall(text):
            yield target.split()[0]
        # QA notes also use bare relative paths in prose and code spans.
        for target in PATH_RE.findall(text):
            target = target.rstrip(".,:;)]}")
            if Path(target).suffix:
                yield target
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
        yield from walk(json.loads(text))
    elif path.suffix.lower() == ".csv":
        for row in csv.DictReader(text.splitlines()):
            for value in row.values():
                if value:
                    for match in PATH_RE.findall(value):
                        match = match.rstrip(".,:;)]}")
                        if Path(match).suffix:
                            yield match


def main() -> int:
    checked = 0
    broken: list[str] = []
    for path in sorted(QA.iterdir()):
        if path.suffix.lower() not in {".md", ".json", ".csv"}:
            continue
        for raw in references(path):
            target = resolve_reference(path, raw)
            if target is None:
                continue
            checked += 1
            if not target.is_file():
                broken.append(f"{path.relative_to(ROOT).as_posix()}: {raw}")
    if broken:
        print(f"FAIL: {len(broken)} broken references (checked {checked})")
        print("\n".join(broken))
        return 1
    print(f"PASS: {checked} local references resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
