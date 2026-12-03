# Annotation correction proposals

These XML files are complete candidate copies of the current official train XML. They are not applied labels and must not be used to describe current metrics or model weights.

- `round1_review.xml`: adds a truck candidate to d19_051 and d19_060 at `(111,124,146,140)`. Each candidate is exactly 16 px high and needs Coach review. If accepted, retrain Round 1 with the fixed protocol, regenerate the Round 2 selection and prelabels, review the newly selected Round 2 images, then rebuild Round 2 and all dependent outputs.
- `round2_review.xml`: removes the current car box from d19_125 and d19_157 as a trailer-only proposal. If accepted without a Round 1 rebuild, retrain Round 2 and regenerate its metrics, predictions, preview, scores, Round 3 selection/prelabels, final model, and summary.
- `d19_*_round*.png` are overlays rendered from these proposal XMLs. Matching `.json` files record source image/XML SHA-256 and box count.

Current official labels, metrics, and model remain unchanged pending the required decision. Apply only entries explicitly marked `APPROVED` in `corrections_proposed.json`; `tools/apply_corrections.py --dry-run --round roundN` validates a candidate without changing official labels.
