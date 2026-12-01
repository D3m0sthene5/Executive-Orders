# Lean dossiers job

Builds the lean status dossiers in `research/lean-dossiers/` (owner request 2026-12-01; see that folder's README for the definition, counts and weaknesses). `lean.py` subcommands:

- `tier-a`: script dossiers from `jobs/later-events` whole-order-end candidates. No tokens.
- `prep-b`: writes the model-pass batch files. Set `LEAN_WORK` to a folder outside the repository.
- `verify-b`: keeps model answers whose quote is verbatim in the held text and whose basis the text proves. Keeps the rest as leads.
- `tier-c`: for leads that name a later executive order, finds the acting sentence in that order's held text. No tokens.
- `build`: merges the tiers and writes `DOSSIERS.jsonl`, `REVIEW_QUEUE.csv`, `AUDIT_SAMPLE.csv` and `SUMMARY.json`.

`MODEL_BRIEF.md` is the brief the Sonnet workers received.
