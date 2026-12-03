# Final annotation audit

## Scope and method

Reviewed all 30 test, 20 round 0, 15 round 1, and 15 round 2 images against the official XML. Original and official annotation overlays were compared for all 80 at overview scale. The 42 boxes with heights from 16 to under 19 px were enumerated from current XML and inspected in enlarged crops. The issue log gives detailed findings for priority cases, with selected native-resolution crops and overlays. XML, class, geometry, split, selection, and hash checks were run. Model proposals were treated as candidates only. This AI-assisted review is not an independent human ground-truth audit and cannot prove 100% completeness or localization accuracy.

In the final completion pass, all 20 local full-frame sheets (80 original/overlay pairs) and all four small-box sheets (42 candidates) were reopened. No new unambiguous correction was identified in this overview pass. It did not include native-resolution edge measurements for every one of the 274 boxes; ambiguous objects and edge-sensitive cases remain explicitly listed, and the locked test is unchanged.

## Counts and hashes

| Split | Images | Car | Truck | Pedestrian | Boxes | XML SHA-256 |
|---|---:|---:|---:|---:|---:|---|
| test | 30 | 88 | 7 | 13 | 108 | `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776` |
| round0 | 20 | 35 | 4 | 5 | 44 | `dad121b5de735dd49e805a25427cc4eeee40cdffb7786353768b91c3ce0d0f6c` |
| round1 | 15 | 62 | 2 | 5 | 69 | `69c23728630a660e2c65d4fd0687d36214dc2d4ad83025caac57fe067ec2d03d` |
| round2 | 15 | 51 | 1 | 1 | 53 | `4b13f4144ce1351a1c6c13633d1f1537f654a73f023314906b4ef949233fccff` |
| **Total** | 80 | 236 | 14 | 24 | 274 | — |

## Disposition

- Official train annotations changed: **one duplicate box removed and one box adjusted** (275 boxes before; 274 after). Test annotation and SHA-256 remain unchanged. Round 2 model/results, final model, round3 selection, and round3 prelabels were regenerated from the corrected Round 2 labels.
- Resolved review: test image `d19_115`, box index 2 `car` `(213,128,261,163)`. A native-resolution overlay confirms a separate partly occluded vehicle behind/right of the sedan, with its own roof/glazing and rear lamp. Retain the locked test annotation; no metrics were recalculated.
- Round 2 correction: in `d19_016`, one nested duplicate was removed while retaining the outer box around the single tree-occluded vehicle. In `d19_189`, the separate small background-car box was retained and the sedan box was adjusted to `(160,127,311,232)` to include the visible body while excluding shadow.
- Proposed train-label actions not applied: `d19_051` and `d19_060` show the same white, windowless box truck in nearby frames. The visible portion is 35 px wide and exactly 16 px tall in both; it is recognizable above the sedan and meets the inclusive minimum-height rule. Add `truck` boxes at `(111,124,146,140)` in both frames. These remain proposals requiring reviewer approval. `d19_125` and `d19_157` each show a dark open-frame wheeled object, with no separately identifiable tow vehicle; remove the current `car` boxes under the standalone-trailer exclusion. These remain proposals requiring reviewer approval. Complete proposal XML and overlays are in `proposals/`; accepting any Round 1 change requires rebuilding Round 1 and all dependent Round 2 outputs.
- Resolved on native crops: `d19_137`'s orange shape is a roadwork marker/sign, not a pedestrian; no box is warranted. `d19_237`'s existing narrow `car` box at `(0,141.27,9.75,173.96)` covers the visible red tail/body fragment of a separate clipped car and meets the 16 px rule; retain it. In test image `d19_272`, the white vehicle has a utility/cargo body and ladder rack with no visible passenger-side glazing, consistent with `truck`; retain the locked test label under the written van rule.
- Still unresolved after native-crop review: `d19_084` has an overlapping pedestrian/car region at the right edge where the visible pixels do not establish whether the person is outside the car. `d19_249` has closely clustered people beside a truck; several separate pedestrians are boxed, but the silhouettes do not support a confident complete count. Both remain unchanged; `d19_084` is in the locked test set.
- `d19_156` was reviewed and the existing passenger-car labels were retained; the articulated bus/shuttle is excluded by guideline. `d19_230` was inspected at native crop scale and the current car box was retained; no trailer-only vehicle was confirmed.
- No additional high-confidence corrections were made from overview-only review. Overlap scores and model agreement are not semantic proof.

## Evidence

`image_review_status.csv` lists all 80 images. `evidence/` contains selected issue crops and proposals. Full overview sheets and detector outputs remain local under ignored `out/qa/`.
