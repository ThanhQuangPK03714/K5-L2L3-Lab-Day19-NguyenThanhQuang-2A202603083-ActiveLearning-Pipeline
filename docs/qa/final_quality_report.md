# Final quality report

## Verified source state

- Source commit reviewed: `e4a8aec42ee027a48e1cdba693aa8a53933aeede`.
- Verified on 2026-12-03 with `git fetch origin`, `git rev-parse HEAD`, `git rev-parse origin/main`, and `git ls-remote origin refs/heads/main`; all three commit IDs matched at verification time.
- The current correction work is local and has not been pushed. The upstream repository is public and its URL contains identifying information; `SUBMISSION.md` requires a Coach exception for public repositories and removal of identifying information. That exception is not evidenced in this workspace.
- Pre-edit Git snapshot: `day19-pre-edit-e4a8aec.bundle` in the host temporary directory (not tracked in the repository).

## Data, model, and locked test

- The 288 source images pass the kit integrity checks. Test labels remain unchanged at 30 images and 108 boxes. Test XML SHA-256 is `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776`.
- Training labels remain at 20/15/15 images for rounds 0/1/2, totaling 166 boxes. Round 2 XML SHA-256 is `4b13f4144ce1351a1c6c13633d1f1537f654a73f023314906b4ef949233fccff`.
- Existing final model SHA-256 is `19334eceffaeb3401b75143d9befde1d62282eb7aa3231bd155f1a2e48d7706c` and matches the current Round 2 metrics record.
- Existing mAP50 values are baseline 0.648, round 0 0.746, round 1 0.768, and round 2 0.7402002262943154. These are the current recorded results; this QA pass did not retrain a model or change results.

## Annotation QA and correction provenance

- The 80 current images were reviewed using source/overlay overview sheets. The 42 boxes with heights from 16 to under 19 px were listed from current XML in `boxes_16_to_19.csv` and inspected in enlarged crops. Counts are test 10, round 0 9, round 1 14, round 2 9.
- Current XML was not changed in this QA pass. Existing applied Round 2 corrections remain: `d19_016` duplicate removal and `d19_189` sedan-box adjustment. Provenance now records the removed `d19_016` box `(23.15,141.29,41.00,158.37)` and the original `d19_189` sedan box `(169.96,130.37,314.58,231.61)` before its applied box `(160,127,311,232)`.
- Current evidence overlays are rendered from XML and include JSON sidecars with source image and XML SHA-256 values; all 23 sidecars were checked for source hashes and box counts. The withdrawn `d19_115` test proposal is kept as `HISTORICAL_REJECTED_PROPOSAL`; a separate current overlay reflects the unchanged locked test XML. Four crop sheets show the 42 small-box reviews.
- `d19_051` and `d19_060` have Round 1 `ADD_BOX truck` proposals at `(111,124,146,140)` (visible height 16 px). `d19_125` and `d19_157` have Round 2 `REMOVE_BOX` proposals because the native crops show a standalone open-frame object without an identifiable tow vehicle. Complete candidate XMLs and rendered overlays are under `proposals/`. These proposals are not applied; approval and the required rebuild decision remain open.
- `d19_237` remains unresolved: the corrected crop at x=0–80 shows a red clipped vehicle fragment behind the gray sedan, so containment alone is insufficient to call the narrow box a duplicate.
- `d19_156` is retained: the existing boxes cover a Prius and a distant passenger car; the dark articulated bus-like vehicle is excluded by the guideline.
- This review used AI and is not independent human ground truth. No 100% accuracy or rubric score is claimed.

## Validation and limits

- `python -X utf8 tools/al.py summary`: passed; phase table matches stored metrics.
- `python -X utf8 tools/al.py check`: passed.
- `python -X utf8 docs/qa/check_references.py`: passed after checker repair.
- `python -X utf8 -m unittest discover -s docs/qa -p 'test_*.py' -v`: 11 tests passed for links, JSON/CSV evidence, relative/root paths, URLs, nulls, historical files, traversal, and missing assets.
- `git diff --check` and staged-diff check: PASS.
- Attribution and source-license files are present. A pattern scan of tracked text for common GitHub/API/cloud tokens and private-key markers found no matches. Test data was not used to select corrections, hyperparameters, or a model.

## Remaining decisions

1. Coach must decide whether the proposed Round 1 changes may be applied. If applied, Round 1 must be retrained and Round 2 selection/prelabels regenerated; newly selected Round 2 images then need review before rebuilding Round 2.
2. Coach should review the proposed Round 2 trailer removals and whether to rebuild Round 2 only if those are accepted.
3. Coach must verify the public-repository privacy exception before any push. No repository visibility, name, or history was changed.
