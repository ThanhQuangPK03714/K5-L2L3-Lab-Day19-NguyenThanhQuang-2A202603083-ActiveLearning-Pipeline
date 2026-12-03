# Final quality report

## State and provenance

- **Disposition: TECHNICAL_SUBMISSION_READY; Coach scoring and any class-specific AI-use decision remain outside this audit.** The learner supplied the updated instruction that Coach requires a public fork and GitHub URL. Following that instruction, the existing repository is the requested fork, has the expected repository name, and GitHub displayed it as public on 2026-12-03. The source of the Coach instruction is the learner's statement in this task; no direct Coach message is represented as evidence.
- Instructor kit `main` fetched for comparison: `2e0c32371d6d77e12cd475309cb978637b7eb964`. At the start of this task, local `main` was seven commits ahead of `origin/main` (`e4a8aec42ee027a48e1cdba693aa8a53933aeede`). The verified delivery commit and remote state are recorded in the final delivery section below.
- GitHub displayed the existing repository as a public fork of the instructor repository. No visibility or repository-setting change was made by this audit.
- `RUBRIC.md` and `docs/GUIDELINE.md` match the instructor kit. Submission/setup/privacy language differs; the learner-provided updated Coach direction is followed for delivery. See `rubric_audit.md` for the comparison.

## Data, model, and locked test

- `tools/al.py check` passes over the kit's 288-image manifest/splits and local data. There are 258 pool and 30 test images; the source set remains 480 × 300. This audit did not edit source images or manifest.
- Test XML remains 30 images / 108 boxes and SHA-256 `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776`. Git history places its frozen commit `11d4118` before baseline/training outputs. Test labels were not modified or used for training or model selection.
- Current train labels are 20 / 15 / 15 images and 44 / 69 / 53 boxes for rounds 0 / 1 / 2 (166 total). Current round 2 XML SHA-256 is `4b13f4144ce1351a1c6c13633d1f1537f654a73f023314906b4ef949233fccff`.
- `models/final.pt` SHA-256 is `19334eceffaeb3401b75143d9befde1d62282eb7aa3231bd155f1a2e48d7706c`, matching the current Round 2 metric record. Train-label hashes, locked-test hash and phase provenance are recorded in `results/round2/metrics.json`.
- Saved mAP50 is baseline 0.648, Round 0 0.746, Round 1 0.768, Round 2 0.7402002262943154. No training was run in this audit because no new train correction is marked approved.

## Annotation QA and correction provenance

- Existing audit artifacts compare original frames and official XML overlays for all 80 labeled images (30 test, 20 Round 0, 15 Round 1, 15 Round 2). The 42 boxes with height 16 to under 19 px are enumerated in `boxes_16_to_19.csv` and enlarged review sheets. The committed status register and issue log identify per-image dispositions. This is AI-assisted QA, not independent human ground truth.
- For this completion pass, all 20 local full-frame sheets were reopened (80 original/overlay pairs), along with all four small-box review sheets (42 listed candidates). No new unambiguous correction was identified from these overview sheets. This does not establish ≤2 px edge accuracy for every box; ambiguous/crop-sensitive cases stay documented below, and test XML remains frozen.
- The current XML includes the previously applied Round 2 duplicate removal in `d19_016` and sedan-box adjustment in `d19_189`. Provenance records the removed box `(23.15,141.29,41.00,158.37)`, original sedan box `(169.96,130.37,314.58,231.61)`, and applied box `(160,127,311,232)`. Metrics and model reflect these existing corrections.
- Not applied: native-crop review supports Round 1 truck-box additions for `d19_051` and `d19_060` at `(111,124,146,140)` (35 px wide and 16 px high in both frames), and Round 2 box removals for the standalone trailer-like objects in `d19_125` and `d19_157`. Candidate XMLs and overlays are under `docs/qa/proposals/`; records are pending, not approved. If Round 1 is approved, rebuild Round 1 and dependent Round 2 selection/prelabels, review the new selections, then retrain Round 2. If only Round 2 corrections are approved, rebuild Round 2 and its dependent outputs.
- Resolved on native crops: `d19_237`'s existing edge-clipped `car` box covers the visible red vehicle fragment; `d19_137`'s orange object is a roadwork marker/sign, not a person; `d19_272`'s utility/cargo body and ladder rack are consistent with the current `truck` label under the guideline's van rule. `d19_084` still has an ambiguous person/vehicle overlap, and `d19_249` still has an uncertain pedestrian count in a clustered group. The locked test remains unchanged.
- `d19_115` historical duplicate-removal proposal was withdrawn after crop review; current test overlay is from the unchanged frozen XML. `d19_156` bus/shuttle remains excluded per guideline. No label was changed in this final audit.

## Results and interpretation

- `python -X utf8 tools/al.py summary` reproduces the stored results. Round 2 is below Round 1 by 0.028 mAP50; it remains above baseline. Car AP50 is 0.902, truck 0.611, pedestrian 0.708 in Round 2. The class mix of the 50 train images is 148 car, 7 truck, 11 pedestrian (89.2%, 4.2%, 6.6%).
- Class imbalance may limit rare-class coverage; uncertainty sampling ranks image uncertainty and does not guarantee rare-class balance. The small test support (7 trucks, 13 pedestrians), correlated frames, and stochastic training can contribute to metric movement. No controlled sampling experiment establishes the cause. No test-based tuning or additional test optimization was performed.
- `REPORT.md` ties a Round 2 pedestrian false positive to `d19_253` (cyclist excluded by guideline) and a pedestrian false negative to `d19_266`. Described visual/contextual causes are hypotheses, not causal findings.

## Verification performed

- Current working tree: `python -X utf8 tools/al.py check` — PASS; `python -X utf8 docs/qa/check_references.py` — PASS, 151 references; `python -X utf8 -m unittest discover -s docs/qa -p 'test_*.py' -v` — PASS, 18 tests; `python -X utf8 tools/al.py summary` — PASS; `python -X utf8 tools/apply_corrections.py --validate --round round2 --xml labels/round2.xml` — PASS; `git diff --check` — PASS.
- A detached clean clone of the previous final local commit had been verified. A clean clone of this delivery commit is part of the final delivery verification below.
- Hash/selection/XML/edit-count/model/result checks are included in `tools/al.py check`. Phase selection lists match their recorded score outputs, cross-round IDs do not leak, the test checkpoint predates results, and result summary values match metrics.
- Evidence references resolve (151). UTF-8 decoding was used for project text inspected. A limited scan for common credential/token and private-key patterns found no tracked-file match; this is not a comprehensive secret scanner.
- Attribution and Udacity license files are present. `LICENSE-CODE.txt` remains a placeholder, so code/notebook licensing is unresolved.
- No retraining was run. No test XML, source image, manifest, checker, metrics, predictions, scores, or final model was altered.

## Remaining limitations and decisions

1. The class-specific AI-use rule is not independently documented in the repository. AI assistance is disclosed in `docs/AI_ASSISTANCE.md`; this audit does not claim a separate Coach authorization.
2. Four train-label correction candidates remain proposals, not approvals. No retraining was run; apply only after a valid reviewer decision under the documented correction workflow.
3. `d19_084` (locked test) and `d19_249` retain semantic uncertainty. The test annotation remains frozen. Human review, if required by the course, is not represented by this AI-assisted audit.
4. `LICENSE-CODE.txt` remains a placeholder, so a code/notebook license is unresolved.

## Final completion gate (local work after `ccd5239`)

- `review.html` and `review_assets/` provide a decision-neutral local review page for the 6 remaining annotation decisions: the two train correction pairs (`d19_051`/`d19_060`, `d19_125`/`d19_157`), locked test overlap `d19_084`, and crowded pedestrian group `d19_249`. The original frame, current-label overlay, suggested-label overlay, enlarged crop, current boxes, coordinates/heights, guideline relevance, rationale, confidence, and three reviewer choices are included. The page exports JSON; every decision initially remains `NEEDS_REVIEW`.
- `tools/apply_corrections.py` requires an exported decision JSON naming a reviewer and authority, exact proposal matching, a per-round XML SHA-256 match, train-only scope, valid coordinates/classes/heights, and duplicate checks. It supports in-memory dry-run, backup/provenance logging, earliest-phase reporting, and rollback. It cannot target `test.xml`.
- No valid review decision was found or correction applied. `.agent-cache/simulated_decisions.json` is explicitly excluded as approval evidence and was not used to authorize changes. The current labels, model, and metrics therefore remain those recorded above.
- Gate verification: `tools/al.py check` passed; reference checker passed (151 local references); all 18 QA unit tests passed; `tools/al.py summary` reproduced saved metrics; correction XML validation passed. Clean-clone verification of the delivery commit is recorded below.

## Outstanding review and policy notes

1. The class-specific AI-use rule is not documented in this repository; confirm against class guidance if required.
2. The four train corrections remain proposals because this task does not contain independent evidence that AI may make and apply annotation decisions under the class rule. The correction workflow records reviewer and authority for any later decision.
3. `d19_084` and `d19_249` remain semantic-review cases. `d19_137`, `d19_237`, and `d19_272` were resolved from native crops and their current labels are retained.
4. The code/notebook license remains unresolved because `LICENSE-CODE.txt` is a placeholder.

**Delivery state:** Technical checks passed and the authorized public-fork delivery was pushed and verified. This report assigns no rubric score. The remaining annotation and policy limitations above are disclosed; they do not invalidate the already-completed phase artifacts.

## GitHub delivery verification

- The `origin` target is the requested student fork. `git push origin main` completed successfully on 2026-12-03; `git ls-remote origin refs/heads/main` matched the local delivery commit. GitHub displayed the repository as public and forked from the instructor kit.
- A clean clone of the pushed `main` was checked: `tools/al.py check` passed, all 151 evidence references resolved, all 18 unit tests passed, and `tools/al.py summary` reproduced the saved metrics. The clean clone remained clean after validation.
- `out/submission-7aeea63.zip` was regenerated from Git-tracked files and verified to contain exactly 474 tracked files, excluding ignored local QA/cache material. The final package for the current HEAD is regenerated after this report update.
- The public-fork instruction is documented from the learner's statement, not represented as a direct Coach artifact. The repository's identifying URL was not copied into this report.
