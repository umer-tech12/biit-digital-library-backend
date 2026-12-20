BIIT V19.7 fresh holdout runner and scoring adapter
Date: 2026-12-20
Compare V19.6 and V19.7 on three complete frozen PDFs; evaluate all twelve
preregistered pages (21 markers, 22 mentions; seven zero-citation pages).
No fresh full-PDF predictions were inspected during tool creation.
The V19.4 matching module is byte-identical to the frozen version.
The V19.7 structural adapter checks any emitted boundary recovery audit.
Ground_Truth_Reviewed.json intentionally preserves the original annotation
bytes. The separately frozen Human_Review_Confirmation.txt is the evidence
of project-team review. The draft status inside the JSON is not rewritten.
A completed unsupported document incurs all truth misses. Failed or
structurally invalid executions preclude a complete formal comparison.
No positive table citations: table recall is undefined.
Do not infer bibliography identity, metadata accuracy or whole-library accuracy.

PRE-INFERENCE: run self-test and check; neither invokes project parsers.
Python 3.15.2 / PyMuPDF 1.28.2; clean Git checkpoint dc3ec17 required.
python -B .\evaluate_v19_7.py self-test
python -B .\evaluate_v19_7.py check --root "D:\FYP"
Fingerprint all five package files in separate CSV:
D:\FYP\V19_7_Evaluation_Tools_Freeze_SHA256.csv
Keep all frozen inputs unchanged. Only after checks and freeze:
python -B .\evaluate_v19_7.py evaluate --root "D:\FYP" --output "D:\FYP\FYP2_V19_7_Holdout_Evaluation"
After all six runs complete successfully:
python -B .\evaluate_v19_7.py score --root "D:\FYP" --output "D:\FYP\FYP2_V19_7_Formal_Scores"
No overwrites, no database writes. The score stage never invokes parsers.
Keep outputs, logs and receipts even on failure. Do not modify thresholds
after observing results. Any subsequent tuning must designate these PDFs
as diagnostic, not fresh independent holdout data.
