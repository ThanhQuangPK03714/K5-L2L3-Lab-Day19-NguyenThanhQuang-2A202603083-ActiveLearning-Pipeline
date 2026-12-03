# Final quality report

## Current workspace

- Local branch: `main`; local `HEAD` at start of this QA pass: `2975eded79f4057532e70d20b74b77c4731766c9`.
- The correction package is committed locally as `a38e5c3c6b7862c5818e36bc29faca30fe180665`. A fresh fetch and `git ls-remote` verified GitHub `main` at `2975eded79f4057532e70d20b74b77c4731766c9`; local `main` also contains the follow-up remote-verification report update.
- Test annotations remain unchanged. Round 2 train annotations were corrected in `d19_016` (one duplicate removed) and `d19_189` (sedan box adjusted); total box count is now 274, down from 275.
- Round 2 was retrained from `yolo26n.pt` using the recorded 50-epoch configuration. The model, metrics, scores, round3 selection, round3 prelabels, summary, and final model were regenerated. mAP50 is baseline 0.648, round 0 0.746, round 1 0.768, and corrected round 2 0.740.
- Test XML SHA-256 remains `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776`; `models/final.pt` SHA-256 is `19334eceffaeb3401b75143d9befde1d62282eb7aa3231bd155f1a2e48d7706c`.
- Attribution and source-license files are present.

## Annotation findings

- `d19_115` test box `(213,128,261,163)` was previously misclassified as a confirmed duplicate. Native-resolution overlay review confirms it encloses a separate, partly occluded vehicle behind/right of the sedan, with its own roof/glazing and rear lamp. Keep the locked test label; do not change test metrics.
- `d19_189` small box `(168.09,139.99,189.92,159.87)` is retained as a separate vehicle behind the sedan. The larger sedan box was updated to `(160,127,311,232)` using the native 480×300 image.
- `d19_016` now has one box spanning the two visible portions of one tree-occluded vehicle; the nested duplicate was removed.
- `d19_084` remains a single `NEEDS_REVIEW` image status with an open overlapping car/pedestrian issue; the former contradictory generic `VALID` record has been removed.
- The annotation audit is AI-assisted and is not independent human ground truth. No accuracy/completeness percentage or rubric score is claimed.

## Evidence and encoding

- QA evidence references were normalized to existing files or explicit `null` values where no separate asset exists. Original image paths now resolve relative to `docs/qa/`.
- `docs/qa/check_references.py` checks local Markdown, JSON, and CSV references. Run `python -X utf8 docs/qa/check_references.py`.
- Known encoding substitutions in the QA CSV/JSON records were restored and files are written as UTF-8.

## Remaining constraints

1. Remaining semantic review cases are listed in `issues.csv`; AI-assisted review is not independent human ground truth.
2. `SUBMISSION.md` requires a Coach exception for a public repository and says public repos must remove identifying information. No exception covering the configured public URL has been verified. Do not push this QA update until the Coach resolves that submission requirement.
3. Fresh GitHub verification succeeded after approval to update read-only `.git` metadata. The local correction commit has not been pushed because public-repository identity handling still needs Coach direction under `SUBMISSION.md`.
