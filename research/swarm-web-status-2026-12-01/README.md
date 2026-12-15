# Web-search status calls for the 11,202 orders with no status (2026-12-01)

This folder holds AI status hypotheses, not source-backed dossiers. Nothing here changes a dossier, the ready count, or the human-certified count, which stays at 0. A row here is a lead for a reviewer, not a finding.

## What was asked and how it was run

The owner asked for a quick, unconstrained pass: for every numbered order with no status in the repository, decide whether it was in force on 2026-10-14 and, if not, what ended it and when. Forty-eight Sonnet workers each took a block of about 250 orders (`PROMPT.md` is the brief they all received). They used only WebSearch and WebFetch and worked by family of order instead of order by order. The main bulk sources were:

- Clifford Lord's 1944 list of orders 1–8030 on archive.org (5,948 rows cite it);
- the National Archives executive-order disposition tables, 1937 on (3,137 rows);
- the Federal Register's per-president order pages (837 rows);
- Wikipedia lists of presidential actions (692 rows), govinfo, and the UNT web archive.

The run used about 5.7 million worker tokens in all, roughly 490 tokens per order.

## Files

- `EO_STATUS_SWARM_2026-12-01.csv`: one row for each of the 11,202 gap orders. Columns: `instrument_id`, `date`, `president`, `title`, `in_force` (yes, no or unknown), `end_kind` (revoked, superseded, expired, executed, obsolete or other), `end_date`, `ending_instrument`, `source_url`, `confidence` (high, medium or low), `note`.
- `SCORING_SAMPLE.csv`: 560 orders whose status the repository already knew, mixed into the blocks at random (seed 20261201) without the workers being told which ones they were.
- `score.py`: reproduces the accuracy figures below.

## Results

| in_force | high | medium | low | total |
|---|---|---|---|---|
| no | 1,552 | 4,343 | 2,248 | 8,143 |
| yes | 59 | 623 | 509 | 1,191 |
| unknown | — | — | 1,868 | 1,868 |

Orders 1–7500 (roughly through 1936) make up 7,091 rows: 5,536 no, 174 yes, 1,381 unknown. Later orders make up 4,111 rows: 2,607 no, 1,017 yes, 487 unknown.

## Accuracy on the hidden sample, and what it does not show

On the 529 hidden known orders the workers answered, 520 calls were correct (98.3%); they said unknown on 31 more. Calling every order "not in force" would have scored 90.4% on the same sample, so the measured gain over that baseline is real but smaller than the headline suggests.

For orders from 7500 on, the workers scored 98.2% against an 86.7% baseline and found 44 of the 50 known in-force orders. This part of the result is reasonably well tested.

For orders before 7500, the sample contains no order known to be in force, so it cannot test the 174 pre-1937 "yes" calls or the 1,381 unknowns. Lord's list dates from 1944 and seldom records later revocations, so most pre-1937 "no" calls rest on reasoning about the kind of order (an appointment was carried out; a Canal Zone order lapsed with the 1979 treaty; a civil-service rule was replaced by a later codification), not on a found revoking instrument.

The known sample may also be easier than the gap orders, because those orders were known precisely because sources about them were easy to find.

## Known weaknesses, as the workers reported them

- Many "yes" rows rest on finding no revocation, which is weak evidence; about 500 of them are marked low confidence.
- Land withdrawals, reservations and administrative sites account for most unknowns. Settling them needs BLM public land order records, which no worker checked order by order.
- Several archives.gov disposition pages (including 1979, 1980, 1982, 1984, 1987, 1993, 1994 and 1997) and the 2025 Federal Register page did not load. Some workers filled those gaps from web-archive copies, which miss recent revocations, or from memory. Rows filled from memory say so in `note` where the worker recorded it.
- OCR in Lord's list garbles numbers in places (around EO 3345–3467, 3745–3770 and 4441–4456); workers mapped those by date order.
- Nine of the hidden-sample calls were wrong: EO 4601, 7212, 11238, 12977 and 13374 were called in force but are not; EO 12125, 12281, 13062 and 13350 were called not in force but are.
