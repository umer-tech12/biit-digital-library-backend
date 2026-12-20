BIIT V19.6 fresh holdout runner and scoring adapter
Date: 2026-12-20
Compare V19.5 and V19.6 on both complete frozen source PDFs, then score
eight predetermined pages against the human-reviewed team annotations.
No full source or fresh predictions were inspected during tool creation.
The matching module is an unchanged byte copy of the frozen V19.4 scorer.
Mixed-profile validation checks per-article accepted/rejected ownership;
a rejected local article must not expose references or citation markers.
A completed unsupported document incurs all its truth misses.
Five no-citation pages remain part of the primary scores. Table recall
is undefined because this sample contains no positive table citations.

PRE-INFERENCE: Run self-test and check; they never invoke project parsers.
Python 3.15.2 / PyMuPDF 1.28.2 and clean Git checkpoint 7dabb2e required.
python -B .\evaluate_v19_6.py self-test
python -B .\evaluate_v19_6.py check --root "D:\FYP"

Then fingerprint the five runner package files in a separate CSV at:
D:\FYP\V19_6_Evaluation_Tools_Freeze_SHA256.csv
Do not edit the package, protocol, sample, truth or parser after freeze.
Evaluation and score require this exact inventory and verified hashes.
Only after preflight and freeze pass:
python -B .\evaluate_v19_6.py evaluate --root "D:\FYP" --output "D:\FYP\FYP2_V19_6_Holdout_Evaluation"

Run score only after all four runs pass and receipts are available:
python -B .\evaluate_v19_6.py score --root "D:\FYP" --output "D:\FYP\FYP2_V19_6_Formal_Scores"

No overwrites or database writes. Separate evaluate and score commands.
Scoring checks frozen inputs and structural outputs but does not execute parsers.
If any execution crashes or structural check fails, do not score a partial
comparison or rerun on the same holdout after changing the parser.
Keep originals and diagnostic logs. The benchmark is not whole-library accuracy.
