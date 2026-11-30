# Producer report: e02 (eastman), packet-sup

Start 2026-11-30T05:14:00Z. End 2026-11-30T05:28:00Z. Final applied directory: research/excavator/claude-eastman-2026-11-29/e02/packet-sup/applied-v1 (one apply, no corrections needed).

## Outcomes
Submitted 8, blocked 2.

- EO 10406 submit. Board ended 1953-01-02 (letter date), no-change sentence 1953-02-01, DPA 502 direction 1953-01-02; whole end 1953-02-01. Extension approved 1952-12-01 recorded as a later event.
- EO 10643 submit. Letter date line damaged; clean cover date 1955-12-12 used under D-20261125-board-cover-date (letter reads Dec 12, 1955 on the page image). Board 1955-12-12, no-change 1956-01-11. Extension to Dec 12 is a disclosed note (approval date only in Appendix C, PDF pp. 55-56, beyond held text).
- EO 10693 submit. Letter reads March 15,1957 (place line damaged); board 1957-03-15, no-change 1957-04-14. Extension passage is on PDF p. 9, beyond held text, described in prose without quotes.
- EO 10709 submit. It creates Board No. 118 itself (the coordinator note listing it as a follow-on is wrong for the held text). Letter damaged; cover 1957-06-07 used. Board 1957-06-07, no-change 1957-07-07. Order text spans a Federal Register page break; clause span covers the continuation.
- EO 10749 and EO 10750 submit. Both reports dated 1958-07-21; five 30-day extensions with no approval dates are a disclosed note (last deadline July 27, 1958, after the report date). Board 1958-07-21, no-change 1958-08-20. The Federal Register OCR of the no-change sentence is damaged; the APP mirror was read only to confirm the wording.
- EO 10811 submit. Letter June 12, 1959 (clean) differs from cover June 15, 1959 (the extended deadline); letter date used under D-20261108-board-rule and the difference disclosed. Board 1959-06-12, no-change 1959-07-12. Parties' extension with no approval printed is a note.
- EO 10926 submit (follow-on order, claimed on its own text only). Its sole sentence extends the EO 10919 board's reporting time until 1961-06-20; the board reported that day; end 1961-06-20 by own terms and performance (exclusive reading stated).
- EO 10923 blocked. EO 10933 (1961-04-12) says the thirty-day period after the report "shall be deemed to be included in the extension of time"; the report is dated 1961-05-24, the extended deadline, so no held source shows whether the standstill ended 1961-05-24 or 1961-06-23. The report also mentions two extensions and only EO 10933 is held.
- EO 10933 blocked. Same ambiguity; also a follow-on whose authorization ("any day prior to May 24, 1961") and report date coincide with the extended deadline.

## What took the time
10406: split inventory into three clauses, extension later event. 10643: damaged letter, page-image check, Appendix C. 10693: page 9 extension outside held text. 10709: page-break order text, clause span. 10749/10750: damaged Federal Register OCR, five extensions. 10811: cover/letter conflict. 10926: follow-on reading. 10923/10933: reading of EO 10933's second sentence.

## Checks
batch-check: 8 claims checked, 8 strict pass, 0 fail, actual checker 8 of 8 passed, 2 blocked. Geddes lint (including pre-review checks): 0 defect flags, coverage_gaps 14 (count only). GEDDES_RESOLUTIONS.json holds an empty list.

## Files opened beyond the views
research/excavator/claude-eastman-2026-11-29/TRIAGE.json (bounded script reads, coordinator-named), the held report PDFs and source-ladder texts, held fr-originals order texts (including the output/texts copies of EO 10749 and 10750, compared), APP mirror texts for EO 10749 and 10750 (grep), EO 12553 held text, packet-sup PACKET.json via batch.load_packet. PACKET.json, READ.md and LOOKUPS.details.json of the base packet were not opened. LOOKUPS.md was read.

## Tool defects
None blocking. The base packet's own-text boundary for EO 10709 and EO 10811 stops at the page break (EO 10709 reports order_boundary_clause_conflict); handled by inventory override of the continuation.

## Possible memory facts
None for the user.
