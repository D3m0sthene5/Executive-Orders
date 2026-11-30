# Producer report, e03 (eastman)

Start UTC 2026-11-30T05:35:04Z. End UTC 2026-11-30T05:48:52Z. Final applied directory: research/excavator/claude-eastman-2026-11-29/e03/packet-sup/applied-v1 (packet-sup built from DECL.json via source_supplement.py, verified).

## Outcomes
- Submitted (8): EO:10963, 11042, 11115, 11121, 12132, 12182, 12207, 12370. Board clause ends on the report date; no-change period ends 30 days later (inclusive, exclusive reading stated); EO 12553 / EO 12379 kept as formal disposition.
- Blocked (2): EO:10965 (report date conflict: letter, heading and signature 1961-11-01 versus cover and NMB inventory 1961-11-03, both clean on the page images; missing a held record of the delivery date or an owner ruling); EO:11101 (NMB inventory lists Congressional Action PL 88-108; its text is not held, so its effect on the no-change sentence cannot be excluded).
- Disclosed extensions as source notes under D-20261129-board-extension-note: 10963 (to 1961-12-15), 11115 (to 1963-11-02), 11121 (to 1963-11-18); 11042's extension is on PDF page 9, outside the held extracted text, described in prose only; 12370's extension has a printed approval date (1982-07-26) and is a later event; PL 97-262 (1982-09-22) is a later event from a held report note.
- Date reads: letter clean for 10963 and 12207; cover route (D-20261125-board-cover-date) with page-image check of the letter for 11042, 11115, 11121, 12132, 12182, 12370. 12182's report is dated one day after the thirtieth day of the order, with no held extension; disclosed.

## What took the time
10963 extension passage and letter order; 10965 conflict reading; 11042 outside-text extension; 11101 PL 88-108; 11115 and 11121 extension wording; 12132 four-clause inventory and garbled letter date; 12182 deadline vs report date; 12207 noisy OCR letter; 12370 extension, PL 97-262 and EO 12553 table alignment; mis-keyed EO 11022/11256/11829 chain entries for the EO 12379 orders.

## Batch-check
claims_checked 8, strict_claim_pass 8, strict_claim_fail 0, blocked 2, actual checker 8/8 all checks passed, actionable_failures none.

## Geddes
0 defect flags (see applied-v1/GEDDES_LINT.json, GEDDES_RESOLUTIONS.json with no flags to resolve).

## Full-packet files opened beyond the views
packet/LOOKUPS.md (read); PACKET.json once, with a key search only; no READ.md, no LOOKUPS.details.json. Also read: TRIAGE.json, Lind CANDIDATES.json, jobs/olney-board-route/olney.py (rows template), held report PDFs and texts, EO 12553 and EO 12379 texts.

## Tool defects
None blocking. source_supplement prepare was run as the coordinator note directed. Page-image checks used pdftoppm.

## Repair applied-v2

Start 2026-11-30 06:05 UTC; end 2026-11-30 06:07 UTC.

Fixed EO:10963, EO:11042 and EO:11115 (defect 1): in clauses.csv, the judgment_reason of each #standstill clause no longer contains the parenthetical "(and 'for 30 days' in this order's wording)". The remaining quoted phrase, 'for thirty days after the board has made its report to the President', is the wording of each order's held original (ORIGINAL:EO:xxxxx), which is already cited in the claim. No other field or row was changed. Output: applied-v2/. Batch-check: 8 claims passed the gate, 0 failures, 0 Geddes flags.

Left unchanged: no named order. The same parenthetical remains in the other five standstill rows, which were not named for repair.
