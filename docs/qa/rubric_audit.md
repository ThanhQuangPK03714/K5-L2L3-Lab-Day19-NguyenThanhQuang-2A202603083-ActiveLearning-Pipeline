# Rubric evidence audit (no score assigned)

| Official rubric area | Max | Evidence | Audit result | Remaining limitation |
|---|---:|---|---|---|
| Test set completeness, hash, freeze-before-results, annotation quality | 25 | `labels/test.xml`, `labels/test.sha256`, commit `11d4118`, `final_annotation_audit.md` | 30 images; frozen hash matches; one confirmed duplicate candidate and one unresolved overlap case logged | Test changes require Coach direction; semantic quality needs human review |
| Round 0 selection and annotation | 15 | `selections/round0.txt`, `labels/round0.xml`, `tools/al.py check` | 20 images; coverage and selection checks pass | No official corrections; AI visual review is not independent human verification |
| Round 1 selection, annotation, edit statistics | 15 | `selections/round1.txt`, `labels/round1.xml`, `labels/round1.edits.json` | 15 selected; edit statistics match XML-derived counts | Same semantic-review limitation |
| Round 2 selection, annotation, edit statistics | 15 | `selections/round2.txt`, `labels/round2.xml`, `labels/round2.edits.json` | 15 selected; edit statistics match XML-derived counts | `d19_189`, `d19_016`, `d19_237`, `d19_125`, `d19_157` unresolved |
| Results by phase | 10 | `results/*/metrics.json`, `results/summary.md`, `models/final.pt` | Four phases present; frozen test, model, and train-label hashes checked by local audit | Results were not rebuilt in this audit |
| Report analysis | 15 | `REPORT.md`, `docs/AI_ASSISTANCE.md`, QA reports | Per-class metrics, error examples, AL and dataset limitations, AI disclosure present | Scores do not prove ground truth; open cases may affect claims |
| Repository and provenance | 5 | Git history, attribution/license, secret scan notes, `final_quality_report.md` | Phase commits exist; attribution/license retained; prior pattern scan found no known credentials | Live remote state could not be fetched; public visibility/URL privacy need Coach review |

The rubric is evidence for Coach assessment. No points or 100/100 claim are assigned.
