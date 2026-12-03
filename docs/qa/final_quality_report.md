# Final quality report

## State and provenance

- **Disposition: BLOCKED_PENDING_APPROVAL; not READY_FOR_SUBMISSION.** Technical verification is complete for the committed local artifact. The student's GitHub repository is public and its URL contains identifying information. The student copy of `SUBMISSION.md` requires a Coach exception for public use; no such evidence is present. The class AI-use allowance is also not independently documented here. Resolve both with the learner/Coach before treating this as submission-ready.
- Instructor kit `main` fetched for comparison: `2e0c32371d6d77e12cd475309cb978637b7eb964`. Student `origin/main` at verification: `e4a8aec42ee027a48e1cdba693aa8a53933aeede`. At audit start, local `HEAD` was `0dec9d8299ca784d06a195afb3aa63ef790ddb94`, two commits ahead of `origin/main`. This final report/audit is being recorded in one more local commit; none of these local commits will be pushed. No repository setting or visibility was changed.
- The public GitHub repository was checked on 2026-12-03; GitHub displayed it as public. The origin URL includes identifying information. This report does not reproduce that identity.
- `RUBRIC.md` and `docs/GUIDELINE.md` match the instructor kit. Submission/setup/privacy language differs; the stricter student-copy privacy instruction is followed. See `rubric_audit.md` for the comparison.

## Data, model, and locked test

- `tools/al.py check` passes over the kit's 288-image manifest/splits and local data. There are 258 pool and 30 test images; the source set remains 480 × 300. This audit did not edit source images or manifest.
- Test XML remains 30 images / 108 boxes and SHA-256 `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776`. Git history places its frozen commit `11d4118` before baseline/training outputs. Test labels were not modified or used for training or model selection.
- Current train labels are 20 / 15 / 15 images and 44 / 69 / 53 boxes for rounds 0 / 1 / 2 (166 total). Current round 2 XML SHA-256 is `4b13f4144ce1351a1c6c13633d1f1537f654a73f023314906b4ef949233fccff`.
- `models/final.pt` SHA-256 is `19334eceffaeb3401b75143d9befde1d62282eb7aa3231bd155f1a2e48d7706c`, matching the current Round 2 metric record. Train-label hashes, locked-test hash and phase provenance are recorded in `results/round2/metrics.json`.
- Saved mAP50 is baseline 0.648, Round 0 0.746, Round 1 0.768, Round 2 0.7402002262943154. No training was run in this audit because no new train correction is marked approved.

## Annotation QA and correction provenance

- Existing audit artifacts compare original frames and official XML overlays for all 80 labeled images (30 test, 20 Round 0, 15 Round 1, 15 Round 2). The 42 boxes with height 16 to under 19 px are enumerated in `boxes_16_to_19.csv` and enlarged review sheets. The committed status register and issue log identify per-image dispositions. This is AI-assisted QA, not independent human ground truth.
- The current XML includes the previously applied Round 2 duplicate removal in `d19_016` and sedan-box adjustment in `d19_189`. Provenance records the removed box `(23.15,141.29,41.00,158.37)`, original sedan box `(169.96,130.37,314.58,231.61)`, and applied box `(160,127,311,232)`. Metrics and model reflect these existing corrections.
- Not applied: Round 1 truck-box additions for `d19_051` and `d19_060` at `(111,124,146,140)`; Round 2 box removals for `d19_125` and `d19_157`. Candidate XMLs and overlays are under `docs/qa/proposals/`; records are marked pending, not approved. If Round 1 is approved, rebuild Round 1 and dependent Round 2 selection/prelabels, review the new selections, then retrain Round 2. If only Round 2 corrections are approved, rebuild Round 2 and its dependent outputs.
- Unresolved: `d19_237` may contain a distinct clipped red vehicle; `d19_084` has an ambiguous nested overlap; `d19_272` has a truck/service-vehicle subtype ambiguity under the guideline. `d19_137` and `d19_249` also retain uncertainty notes. Do not resolve by model agreement alone.
- `d19_115` historical duplicate-removal proposal was withdrawn after crop review; current test overlay is from the unchanged frozen XML. `d19_156` bus/shuttle remains excluded per guideline. No label was changed in this final audit.

## Results and interpretation

- `python -X utf8 tools/al.py summary` reproduces the stored results. Round 2 is below Round 1 by 0.028 mAP50; it remains above baseline. Car AP50 is 0.902, truck 0.611, pedestrian 0.708 in Round 2. The class mix of the 50 train images is 148 car, 7 truck, 11 pedestrian (89.2%, 4.2%, 6.6%).
- Class imbalance may limit rare-class coverage; uncertainty sampling ranks image uncertainty and does not guarantee rare-class balance. The small test support (7 trucks, 13 pedestrians), correlated frames, and stochastic training can contribute to metric movement. No controlled sampling experiment establishes the cause. No test-based tuning or additional test optimization was performed.
- `REPORT.md` ties a Round 2 pedestrian false positive to `d19_253` (cyclist excluded by guideline) and a pedestrian false negative to `d19_266`. Described visual/contextual causes are hypotheses, not causal findings.

## Verification performed

- Working tree: `python -X utf8 tools/al.py check` — PASS; `python -X utf8 docs/qa/check_references.py` — PASS, 138 references; `python -X utf8 -m unittest discover -s docs/qa -p 'test_*.py' -v` — PASS, 11 tests; `python -X utf8 tools/al.py summary` — PASS; `git diff --check` — PASS.
- A detached clean clone of the final audit commit was made under the system temp directory. The kit check, reference checker (148), unit tests (11), summary regeneration, UTF-8 decode, tracked-credential pattern scan, and `git diff --check` passed there. It was clean before checks.
- Hash/selection/XML/edit-count/model/result checks are included in `tools/al.py check`. Phase selection lists match their recorded score outputs, cross-round IDs do not leak, the test checkpoint predates results, and result summary values match metrics.
- Evidence references resolve (138). UTF-8 decoding was used for project text inspected. A limited scan for common credential/token and private-key patterns found no match; this is not a comprehensive secret scanner.
- Attribution and Udacity license files are present. `LICENSE-CODE.txt` remains a placeholder, so code/notebook licensing is unresolved.
- No retraining was run. No test XML, source image, manifest, checker, metrics, predictions, scores, or final model was altered.

## Remaining approvals

1. Learner/Coach: confirm the applicable AI-use rule and whether this AI-assisted work is permitted for the class.
2. Coach: decide whether the existing public repository/identity exception is authorized and confirm the correct submission destination. Do not push while this is unresolved.
3. Coach/learner: decide on the explicitly proposed annotation corrections; only train-correcting approvals trigger the documented dependency-aware retraining sequence.
4. Human reviewer: independently review annotations if required for submission. This report does not convert AI findings into human-review evidence.
