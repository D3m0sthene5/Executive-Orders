# Lean status dossiers (owner request 2026-12-01)

This folder holds 3,901 lean status dossiers for numbered executive orders. Together with the tracker's 1,411 full-lifecycle ready orders, 4,907 of the 15,003 numbered orders now have one or the other. None is human-certified; that count stays at 0.

## What a lean dossier is

Each record in `DOSSIERS.jsonl` gives a reviewer what is needed to check one order's status on 2026-10-14 in a minute or two:

- a one-sentence claim (every dossier so far says the order was not in force, and why);
- a short verbatim quote that supports the claim, from a source the repository already holds and hashes;
- the source link and hash, and for revocations a link to the ending order's own text where it is held;
- a mechanical check that the quote really appears in that source.

A lean dossier is narrower than the tracker's full-lifecycle dossier. It does not inventory clauses, close savings clauses or record a counterevidence search. "Not in force" for an executed order means that its command was carried out, such as an appointment made or land restored. Effects of the act, such as a renamed forest, may still exist.

## How the dossiers were made

**Tier A, by script (1,833 dossiers, no model tokens).** These come from the `jobs/later-events` whole-order-end candidates: a revocation, supersession or similar ending printed in an Office of the Federal Register disposition note, or in a later order's own text. Candidates were dropped when the ending was:

- partial or qualified;
- flagged as conflicting;
- followed by a reinstatement;
- dated after the cutoff;
- dated inconsistently.

**Tier B, by model with a script check (2,019 dossiers).** Sonnet workers read the held text of 5,717 gap orders that had no tier-A dossier (`jobs/lean-dossiers/MODEL_BRIEF.md`). A record counts as a dossier only when two things hold:

- the order's own text proves the claim, either a single completed act (1,677, "executed") or a time limit that has passed (342, "expired");
- the quoted words appear verbatim in the held text.

The other model answers are kept apart and are not counted:

- 989 orders the model thought still in force. The text cannot prove an absence of revocation.
- 980 orders the model said a later instrument ended. The order's own text cannot show that.
- 1,729 orders the model left unresolved. Often the held "text" was a neighbouring order or a Federal Register contents page.

These are in `tier_b_leads.jsonl` and `tier_b_rejects.jsonl`.

**Tier C, by script (49 dossiers).** For tier-B leads that named a later executive order, a script searched that order's held text for a sentence printing the target's number next to an ending word.

## Files

- `DOSSIERS.jsonl`: one record per order with a lean dossier.
- `REVIEW_QUEUE.csv`: every dossier with an empty verdict column. Records whose claim disagrees with the earlier web-search call or with the tracker's provisional status sort first (34 disagree with the web call).
- `AUDIT_SAMPLE.csv`: 400 dossiers drawn at random (seed 20261201). If a person checks them, the result is a measured error rate of about ±2 to 5 points, depending on how many prove wrong. This is the step that turns the set into something a paper can cite.
- `SUMMARY.json`: the counts above. The readiness tracker reads it and reports it as a separate line.
- `tier_a.jsonl`, `tier_b.jsonl`, `tier_c.jsonl`: the tier outputs that `build` merges.
- `tier_b_leads.jsonl`, `tier_b_rejects.jsonl`: model answers that were not counted, and why.

Rebuild with `python3 -I jobs/lean-dossiers/lean.py tier-a`, then `tier-c` and `build`. Tier B needs the model pass again.

## Known weaknesses

- Tier A relies on Federal Register editorial notes and on the later-events job's extraction. A note can be wrong or can describe only part of an order.
- Some tier-B claims add facts beyond the quote. For example, they say a commission "ended after reporting" while quoting only the sentence that created it. The audit sample will measure how often this misleads.
- Some held Federal Register texts are the wrong page. Workers marked those unresolved, but a worker could have quoted a neighbouring order that looked right.
- No dossier yet says an order is in force. Proving that needs a recorded search for later revocations, which these records do not carry.
