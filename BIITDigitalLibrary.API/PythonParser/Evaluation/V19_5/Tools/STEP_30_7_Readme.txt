BIIT V19.5 frozen holdout tools (Step 30.7 onward)
Run the check stage first; it will not execute either project parser.
Python 3.15.2 / PyMuPDF 1.28.2 are required on Windows.
The matching implementation is an exact byte copy of the previously frozen
V19.4 scorer. Only its pure matching, scoring and validation helpers are
used; the old checkpoint-specific CLI is not called.
Structural adapter adds explicit appendix namespace and index checks.
No changes to the original parser directory are required.
Do not run evaluate until local check and package fingerprint freeze pass.

python -B .\evaluate_v19_5.py self-test
python -B .\evaluate_v19_5.py check --root "D:\FYP"
python -B .\evaluate_v19_5.py evaluate --root "D:\FYP" --output "D:\FYP\FYP2_V19_5_Holdout_Evaluation"
python -B .\evaluate_v19_5.py score --root "D:\FYP" --output "D:\FYP\FYP2_V19_5_Formal_Scores"

Evaluation and scoring require new output folders; never delete earlier
results to force a rerun. Stop on integrity or structural failure. The
runner records individual receipts and SHA256 hashes of predictions/logs.
The score step independently revalidates structural results and hashes.
No inference occurs in check, self-test or score. Only evaluate invokes
the parsers. No database writes. Human-reviewed draft is project-team
review, not independently certified; this is an eight-page sample.
