# Rubric evidence audit (no score assigned)

The official criteria and weights are in `RUBRIC.md`. This table records evidence and remaining work for the finer audit requested in the completion directive. Coach assigns the score; mAP50 is not a rubric score.

| Criterion | Points | Evidence | Current status and verification | Remaining defect / corrective action |
|---|---:|---|---|---|
| Test image count and SHA-256 | 5 | `labels/test.xml`, `labels/test.sha256` | 30 images; frozen XML hash matches `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776`; `al.py check` passes | No data defect found; test remains read-only |
| Test committed before results | 5 | Git history; `labels/test.xml` | Test checkpoint precedes baseline/training result commits | Coach may verify history; no history rewrite |
| Test annotation quality | 15 | `labels/test.xml`, `docs/qa/evidence/`, `docs/qa/final_annotation_audit.md` | 108 boxes; test untouched; d19_084 overlap is unresolved | Coach/human review needed for semantic certainty; no test correction applied |
| Round 0 selection and rationale | 3 | `selections/round0.txt`, `REPORT.md` | 20 selected; generated with seed 42 and valid spacing checks | Rationale is described by protocol; no extra defect identified |
| Round 0 annotation quality | 12 | `labels/round0.xml`, `docs/qa/image_review_status.csv` | 20 images, 44 boxes; checker passes | No confirmed error; visual review remains AI-assisted |
| Round 1 selection | 3 | `selections/round1.txt`, `results/round0/scores.csv` | 15 selections correspond to recorded Round 0 outputs | No mismatch found; verify again if Round 0 is ever rebuilt |
| Round 1 annotation quality | 9 | `labels/round1.xml`, `labels/round1.edits.json` | 15 images, 69 boxes; edit statistics match | d19_051 and d19_060 have proposed truck boxes at the 16 px threshold; pending Coach review |
| Round 1 commit and edit statistics | 3 | Git commit `4fbe444`, `labels/round1.edits.json` | Separate phase commit exists; edit counts are 68 kept, 0 adjusted, 0 relabeled, 1 added, 4 deleted | A Round 1 correction would invalidate dependent Round 2 selection/prelabels and require rebuild/review |
| Round 2 selection | 3 | `selections/round2.txt`, `results/round1/scores.csv` | 15 selections correspond to recorded Round 1 outputs | No mismatch found against current scores; must rebuild if Round 1 changes |
| Round 2 annotation quality | 9 | `labels/round2.xml`, `docs/qa/corrections_proposed.json` | 15 images, 53 boxes; applied corrections are in current XML | d19_125 and d19_157 trailer-only boxes proposed for removal; d19_237 remains uncertain; Coach decision pending |
| Round 2 commit and edit statistics | 3 | Git commit `a38e5c3`, `labels/round2.edits.json` | Separate phase commit; 50 kept, 1 adjusted, 0 relabeled, 2 added, 3 deleted | If a proposal is accepted, rerun official Round 2 training and dependent outputs |
| Results from each phase | 10 | `results/{baseline,round0,round1,round2}/`, `results/summary.md`, `models/final.pt` | Four phases present; summary/check passes; hashes are consistent | Proposed label changes are not reflected in current metrics/model |
| Class-wise comparison | 5 | `REPORT.md`, metrics JSON files | Per-class AP50 and class counts by phase are reported | Small test support for truck/pedestrian limits interpretation; no defect to alter metrics |
| FP/FN examples by image ID | 5 | `REPORT.md`, `results/round2/test_predictions.csv` | FP pedestrian d19_253 and FN pedestrian d19_266 are tied to predictions/ground truth | Remains valid for current model; recheck if Round 2 is rebuilt |
| Active learning analysis and limits | 5 | `REPORT.md`, `docs/AI_ASSISTANCE.md` | Sampling rationale, class imbalance, sequence correlation, and ground-truth limits are disclosed | No control sampling experiment; causal claims are explicitly avoided |
| Repository, privacy, and attribution | 5 | `SUBMISSION.md`, `data/ATTRIBUTION.md`, license files, Git history | Phase history and licenses present; source repo currently public; fetch verified source commit | Coach exception for public identity is not evidenced; do not push until resolved |

## Verification record

- Source HEAD and `origin/main` both matched `e4a8aec42ee027a48e1cdba693aa8a53933aeede` when checked on 2026-12-03.
- `python -X utf8 tools/al.py check`: PASS.
- `python -X utf8 tools/al.py summary`: PASS; stored values match the report.
- `python -X utf8 docs/qa/check_references.py`: PASS after the Markdown-link and path-containment fix.
- `python -X utf8 -m unittest discover -s docs/qa -p 'test_*.py' -v`: 11 tests PASS.
- No score is assigned here. The remaining annotation and privacy decisions are explicitly identified for Coach review.
