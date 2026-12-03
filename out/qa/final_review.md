# Final independent QC — Day 19

**Scope:** 80 assigned images (50 train across rounds 0–2 and 30 locked test images), 275 boxes (167 train, 108 test). Each image was visually reviewed in a labeled overlay sheet; designated difficult cases, empty-label images, and all boxes with source-image height 16–<19 px were also inspected in enlarged views/crops. Coordinate order below is `(xtl, ytl, xbr, ybr)` in original 480 × 300 pixels. Local crops and full-image overlays are in `out/qa/sheets/` for inspection; those derived images are not included in the repository. The 43 small-box measurements are in `out/qa/boxes_16_to_19.csv`.

## Summary and disposition

| Classification | Findings | Disposition |
|---|---|---|
| Confirmed error | Duplicate `car` box in locked test `d19_115.jpg` | Do not edit `labels/test.xml` or `labels/test.sha256`. Ask Coach for the valid correction/evaluation path before changing the completed submission. |
| Suspected error | Possible omitted large service/tow vehicle in train images `d19_051.jpg` and `d19_060.jpg` | Needs human/Coach classification from source images; no training-label edit made. |
| Guideline / visual ambiguity | `d19_272.jpg` box labeled `truck` on a partly occluded large white vehicle | Rear view does not settle motorhome vs bus/shuttle vs cargo vehicle. Guideline says motorhome → `car`, bus/shuttle → omit; request Coach interpretation before altering locked test labels. |
| Valid annotation | Remaining reviewed boxes, including all 43 boxes 16–<19 px and all eight empty images | No additional confirmed defect from this visual pass. This does not certify independent human ground truth. |

## Findings requiring attention

| Image | Class and coordinates | Evidence | Category / proposed handling |
|---|---|---|---|
| `d19_115.jpg` (test) | `car` `(105,129,267,258)` and `car` `(213,128,261,163)` | The smaller second rectangle lies almost entirely over the windshield/upper body of the same silver sedan enclosed by the first rectangle. The guideline requires one box per object. This is a duplicate target, not a separate vehicle. | **Confirmed error.** This can count the same car twice in evaluation and affect metrics. Test is locked; seek Coach approval and instructions before any edit or re-evaluation. |
| `d19_051.jpg` (round1) | No box over apparent large vehicle; approximate visible region `(165,88,305,238)` | Overlay/crop shows a large dark, rear-facing vehicle-like structure centered in the lane, distinct from the three labeled cars. Similar structure appears in adjacent `d19_060.jpg`. Darkness and possible towed equipment obscure its exact body/class. | **Suspected error.** Ask a human/Coach to confirm whether this is an annotatable truck/vehicle or excluded trailer/load. No label change made. |
| `d19_060.jpg` (round1) | No box over apparent large vehicle; approximate visible region `(165,88,305,238)` | Same central structure is visible in the next frame. The pre-label file contains truck-like suggestions around `(111,125,147,154)` that overlap a different sedan/pickup region; the final label has no box on the central structure. | **Suspected error.** Review with `d19_051.jpg` as a neighboring frame; do not infer the box from the pre-label. No label change made. |
| `d19_272.jpg` (test) | `truck` `(153,118,222,193)` | Box covers a large white vehicle behind an occluding car. The rear view is insufficient to distinguish a motorhome (guideline `car`) from a bus/shuttle (omit) or cargo truck (`truck`). | **Guideline / visual ambiguity.** Request Coach interpretation before changing the locked test label. |

## Priority cases

- **Round 2 `d19_008.jpg`:** reviewed all eight boxes and enlarged overlay. The central dark SUV box `(133.80,124.46,264.78,218.08)` reaches the visible lower body/wheels; adjacent white passenger car is `car`. The white vehicle at `(43.68,129.84,104.13,165.34)` has a passenger-van appearance consistent with the guideline's windowed van → `car`. A small `pedestrian` box `(257.40,133.40,272.00,166.30)` is visually difficult to separate from nearby vehicles; retain as **suspected** until a reviewer checks the source at native resolution. No edit made.
- **Round 1 `d19_051.jpg` and `d19_060.jpg`:** see suspected central vehicle above. In `d19_051`, pre-label truck `(108.83,125.05,146.17,150.84)` overlaps the rear/side of a labeled car and is not a sound substitute for a box on the central structure. In `d19_060`, nearby suggestions also overlap the pickup/car cluster. No changes made.
- **Test `d19_115.jpg`:** a distant right-edge `car` box `(458,147,472,165)` is 18 px tall and encloses a small visible vehicle; it meets the stated 16 px threshold. The separate duplicate is the confirmed issue above.
- **Test `d19_266.jpg`:** four visible pedestrians are boxed separately; the smallest pedestrian box `(310,138,322,155)` is 17 px high and encloses a visible person. The other nearby pedestrian boxes track the visible people. No missed pedestrian was confirmed from the enlarged view.

## Box-height and empty-image review

All 43 boxes whose height is at least 16 px and below 19 px were enumerated and enlarged. They are listed with image, class, coordinates, and exact height in `out/qa/boxes_16_to_19.csv`. The boxes appear to cover distinguishable vehicles or a visible pedestrian and satisfy the minimum-height rule. At this scale, exact 1–2 px edge placement remains less certain than object presence/class; no adjustment is proposed without source-level reviewer confirmation.

All eight images listed below contain no visible target that clearly meets the guideline's class and 16 px threshold in the reviewed frame; their empty annotations are **valid** on this evidence:

- Train: `d19_039.jpg`, `d19_155.jpg`, `d19_195.jpg`, `d19_278.jpg`.
- Test: `d19_035.jpg`, `d19_068.jpg`, `d19_139.jpg`, `d19_267.jpg`.

## Pre-label quality and edit statistics

The saved edit records agree arithmetically with the pre-label/final label counts: round1 72 suggested boxes became 68 kept + 1 added and 4 deleted (69 final); round2 54 suggested became 52 kept + 2 added and 2 deleted (54 final boxes; the 52+2 accounting is as recorded). Neither round recorded coordinate adjustments or class changes. `tools/al.py` defines “kept” as an IoU match of at least 0.5 with the same class and maximum coordinate delta no greater than 1 px; a match outside that coordinate tolerance is “adjusted,” and a class change is “relabeled.” Thus zero adjusted/relabeled means none were recorded by that rule, not that every original proposal was correct. The visual pass found the train omissions suspected above despite the edit count; the test duplicate is separate from pre-label statistics.

## Reproducibility and submission checks

- `python -X utf8 tools/al.py summary` completed and printed the four-phase metrics table.
- `python -X utf8 tools/al.py check` completed with “Đạt.” It validates structure/consistency, not visual correctness of ground truth.
- SHA-256 of `labels/test.xml` is `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776`, matching `labels/test.sha256` and metrics. It also matches the test-lock value at commit `11d4118`.
- SHA-256 of `models/final.pt` is `baa1d84707e945185e08d5d12913ad1ccc2649767385ad3036923740dc1f7dd8`, matching round2 metrics.
- All 288 source-image hashes match `tools/frame_hashes.json`. Train-label SHA-256 values for rounds 0, 1, 2 match round2 metrics: `dad121b5de735dd49e805a25427cc4eeee40cdffb7786353768b91c3ce0d0f6c`, `69c23728630a660e2c65d4fd0687d36214dc2d4ad83025caac57fe067ec2d03d`, `871cd1802a5895edf045b0920386ca57df6c34a27e87b3108a7f3e3feecac74e`.
- Metrics have 30 test images, 108 GT boxes, and round2 totals of 89 TP / 18 FP / 19 FN. Pedestrian recall is 7/13 = 53.85%; truck AP50 falls from 0.752 (round1) to 0.615 (round2); round2 mAP50 0.738 is below round1 0.768 and above baseline 0.648.
- Chronology is baseline/test lock `11d4118`, round0 `a86889a`, round1 `4fbe444`, round2 `ff755b1`, final submission `9fa9bc3`; all commits follow the test-lock commit. Current workspace has no changes to test labels/model.
- Dependency versions observed locally: Python 3.11.9, Ultralytics 8.4.215, PyTorch 2.9.1+cu128, Pillow 11.3.0, NumPy 2.2.6, OpenCV 5.1.0.95, PyYAML 6.0.2. Metrics record Ultralytics and PyTorch only.
- Data attribution retains Udacity's MIT notice, while the exact Kaggle copy/uploader remains unverified per `data/ATTRIBUTION.md`. `LICENSE-CODE.txt` is a placeholder; code/notebook licensing is unresolved.
- A pattern scan found no token/private-key match. This limited local scan is not a complete secret audit.
- `docs/AI_ASSISTANCE.md` says Coach allowed public hosting, while `SUBMISSION.md` requires removal of real name/student ID for a public repo. The configured remote slug includes identifying details. Live repository visibility and Coach authorization to expose those identifiers were not independently verified; resolve with Coach before public submission.

## Change status and limits

No labels, test lock, model, predictions, metrics, selection files, or pipeline code were changed. The report correction and this QC report are the only changes intended for the submission; the 43-row measurement CSV is supporting evidence. Derived image sheets remain local under ignored `out/qa/sheets/` to avoid duplicating the source images. Because `d19_115.jpg` has a confirmed test-label duplication and other cases remain unresolved, this audit does not claim perfect ground truth or a 100/100 score. Do not modify the locked test or rerun official training/evaluation until Coach provides an authorized correction path.
