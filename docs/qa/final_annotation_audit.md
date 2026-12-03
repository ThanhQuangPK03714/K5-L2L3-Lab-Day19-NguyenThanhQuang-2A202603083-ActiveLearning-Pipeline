# Final annotation audit

## Scope and method

Reviewed all 30 test, 20 round 0, 15 round 1, and 15 round 2 images against the official XML. Original and official annotation overlays were compared for all 80 at overview scale. The issue log gives detailed findings for priority cases, with selected native-resolution crops and overlays. XML, class, geometry, split, selection, and hash checks were run. Model proposals were treated as candidates only. This AI-assisted review is not an independent human ground-truth audit and cannot prove 100% completeness or localization accuracy.

## Counts and hashes

| Split | Images | Car | Truck | Pedestrian | Boxes | XML SHA-256 |
|---|---:|---:|---:|---:|---:|---|
| test | 30 | 88 | 7 | 13 | 108 | `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776` |
| round0 | 20 | 35 | 4 | 5 | 44 | `dad121b5de735dd49e805a25427cc4eeee40cdffb7786353768b91c3ce0d0f6c` |
| round1 | 15 | 62 | 2 | 5 | 69 | `69c23728630a660e2c65d4fd0687d36214dc2d4ad83025caac57fe067ec2d03d` |
| round2 | 15 | 52 | 1 | 1 | 54 | `871cd1802a5895edf045b0920386ca57df6c34a27e87b3108a7f3e3feecac74e` |
| **Total** | 80 | 237 | 14 | 24 | 275 | — |

## Disposition

- Official labels changed: **0 boxes**. The frozen test XML, hash, model weights, metrics, selections, and prelabels match the pre-audit snapshot.
- Confirmed error candidate: test image `d19_115`, box index 2 `car` `(213,128,261,163)` overlaps the sedan in box index 0 `(105,129,267,258)`. Removal is proposed only; the locked test and metrics remain unchanged.
- Suspected training issue: `d19_189` has a small box mostly inside the large sedan box. A second vehicle fragment may be visible at the sedan's left edge, so removal remains pending human confirmation. The sedan lower edge may also be short; no replacement coordinate was measured.
- Other cases needing review: `d19_016`, `d19_084`, `d19_125`, `d19_137`, `d19_156`, `d19_157`, `d19_237`, `d19_249`, and `d19_272`. See `issues.csv` and `corrections_proposed.json`.
- No additional high-confidence corrections were made from overview-only review. Overlap scores and model agreement are not semantic proof.

## Evidence

`image_review_status.csv` lists all 80 images. `evidence/` contains selected issue overlays and crops. Full overview sheets and detector outputs remain local under ignored `out/qa/`.
