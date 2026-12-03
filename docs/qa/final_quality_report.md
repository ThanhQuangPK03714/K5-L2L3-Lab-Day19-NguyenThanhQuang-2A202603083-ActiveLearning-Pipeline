# Final quality report

## Results

- Initial local commit: `1faea013b622e1d1488f9e90cfd32237fd94462f` (`Repair report and add final QC evidence`).
- Final local commit: not created; these tracked deliverables remain uncommitted.
- Remote URL: `https://github.com/ThanhQuangPK03714/K5-L2L3-Lab-Day19-NguyenThanhQuang-2A202603083-ActiveLearning-Pipeline`.
- Local branch began clean on `main`, with `HEAD` equal to the cached `origin/main` reference. Fetch failed because `.git/FETCH_HEAD` is not writable here; no live remote verification or push occurred.
- Images visually screened: 80 (30 test + 50 train); boxes before/after: 275/275; official edits: 0.
- Findings: one confirmed test duplicate candidate; one suspected round 2 duplicate/localization issue; and unresolved cases listed in `issues.csv`. Proposed actions are pending confirmation; no labels were changed.
- Existing mAP50: baseline 0.648, round 0 0.746, round 1 0.768, round 2 0.738. No training was rerun.
- `python -X utf8 tools/al.py summary` and `python -X utf8 tools/al.py check` passed at audit start.
- Test XML SHA-256: da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776. `models/final.pt` SHA-256: `baa1d84707e945185e08d5d12913ad1ccc2649767385ad3036923740dc1f7dd8`.
- Attribution and source license files are present.

## Remaining decisions and limits

1. Coach direction is needed for the confirmed duplicate candidate in locked test image `d19_115`; do not change test labels or recompute test metrics without approval.
2. Resolve `d19_084`, `d19_125`, `d19_137`, `d19_156`, `d19_157`, `d19_189`, `d19_016`, `d19_237`, `d19_249`, and `d19_272` at native resolution. Any accepted train-label edit requires rebuilding the affected pipeline outputs.
3. The current remote ref could not be fetched. The remote URL contains identifying text; `SUBMISSION.md` says public repos must remove identifying information unless the Coach exception covers it. Check current visibility and exception scope before publication.
4. This AI-assisted visual pass is not independent human ground truth. No accuracy/completeness percentage or rubric score is claimed.
