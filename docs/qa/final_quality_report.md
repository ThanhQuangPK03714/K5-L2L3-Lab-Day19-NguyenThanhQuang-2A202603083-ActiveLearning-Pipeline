# Final quality report

## Results

- Initial local commit: `1faea013b622e1d1488f9e90cfd32237fd94462f` (`Repair report and add final QC evidence`).
- Final local commit: QA deliverables are committed on `main`; see the current Git `HEAD` for the resulting SHA (the commit cannot include its own hash without changing that hash).
- Remote URL: `https://github.com/ThanhQuangPK03714/K5-L2L3-Lab-Day19-NguyenThanhQuang-2A202603083-ActiveLearning-Pipeline`.
- Remote `main` was verified read-only at `1faea013b622e1d1488f9e90cfd32237fd94462f`. GitHub reports the repository is public. The URL contains the learner's name and student ID. `docs/AI_ASSISTANCE.md` records permission to keep the repository public, but the permission's scope for those identifiers is not recorded. `SUBMISSION.md` requires removing them from a public repository unless the Coach exception covers them. The new commit was not pushed to avoid further public disclosure until that scope is clear.
- Images visually screened: 80 (30 test + 50 train); boxes before/after: 275/275; official edits: 0.
- Findings: one confirmed test duplicate candidate; one suspected round 2 duplicate/localization issue; and unresolved cases listed in `issues.csv`. Proposed actions are pending confirmation; no labels were changed.
- Existing mAP50: baseline 0.648, round 0 0.746, round 1 0.768, round 2 0.738. No training was rerun.
- `python -X utf8 tools/al.py summary` and `python -X utf8 tools/al.py check` passed at audit start.
- Test XML SHA-256: da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776. `models/final.pt` SHA-256: `baa1d84707e945185e08d5d12913ad1ccc2649767385ad3036923740dc1f7dd8`.
- Attribution and source license files are present.

## Remaining decisions and limits

1. Coach direction is needed for the confirmed duplicate candidate in locked test image `d19_115`; do not change test labels or recompute test metrics without approval.
2. Resolve `d19_084`, `d19_125`, `d19_137`, `d19_156`, `d19_157`, `d19_189`, `d19_016`, `d19_237`, `d19_249`, and `d19_272` at native resolution. Any accepted train-label edit requires rebuilding the affected pipeline outputs.
3. The current remote ref is known, and the repository is public. Its URL contains identifying text; `SUBMISSION.md` requires removing identifying information unless the Coach exception covers it. Confirm exception scope or make the repository private before publishing this QA commit.
4. This AI-assisted visual pass is not independent human ground truth. No accuracy/completeness percentage or rubric score is claimed.
