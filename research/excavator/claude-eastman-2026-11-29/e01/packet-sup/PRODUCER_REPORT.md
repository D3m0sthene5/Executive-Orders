# Producer report, e01 (eastman, 2026-11-29 batch)

Start UTC 2026-11-30T04:39:50Z. End UTC 2026-11-30T04:55Z (second supplement/apply cycle included).
Final applied directory: research/excavator/claude-eastman-2026-11-29/e01/packet-sup/applied-v1

## Outcomes (5 submitted, 5 blocked)
- EO 10109 submit: board ends 1950-03-09 (completion_of_task, cover date line, letter read from image), no-change ends 1950-04-08.
- EO 10114 submit: 1950-04-01 / 1950-05-01.
- EO 10203 submit: 1951-05-25 / 1951-06-24; four presidential extensions (approvals Feb 13, Mar 13, Apr 13, May 13, year inferred 1951) recorded as a later event dated by the first approval plus a source note.
- EO 10314 submit: 1952-02-16 / 1952-03-17; letter has no date line in the held text (image shows Feb 16, 1952), cover-date rule used; extension to Feb 18 1952 approved by the President with no printed date, disclosed source note.
- EO 10371 submit: 1952-08-29 / 1952-09-28; extension to Sept 7 with no printed approval date, disclosed source note.
- EO 10117 blocked: PEB-083 PDF held (astra) but its source-ladder text is empty on all 16 pages; no citable span. Needed: held OCR text of PEB-083 pp 1-8.
- EO 10285 blocked: no no-change sentence; Army-authority clause (EO 10155) has no held end (instrument ending Army possession not held); shares FR page with EO 10286.
- EO 10303 blocked: same Army-authority clause gap (report letter Jan 25, 1952 on PDF page 5 read; extensions on report p8 read).
- EO 10306 blocked: same gap; also letter prints Feb 14, 1951 against cover 1952 and order date 1951-11-15.
- EO 10319 blocked: held NMB item is a two-page roster note (report none made, agreement April 24, 1952, three 30-day extensions, no members named); no primary source.

Each submitted order has two clauses (board; no-change sentence) via inventory override of the single dossier clause. EO 12553 (1986-02-25) is a later event on both clauses and the formal disposition. For EO 10109 the board scope is the continuation fragment of the order (FR contents page splits it); Geddes reports own_order_body_unverified (order_heading_unresolved) as a coverage gap for it.

## Time
10109: split-page order text. 10114: letter year OCR check. 10203: extensions and OCR. 10314: no letter date line, extension. 10371: OCR and extension. Blocks: reading orders, 10155 search (long output), roster note. Supplement was rebuilt once (cover alias with order actor added so the end source quotes a clean date); the first packet-sup, applied-v1..v3 and its -source-dossiers folder were moved to /home/claude/eastman-scr/work/e01.

## Checks
batch-check: 5 claims, strict pass 5, actual checker 5/5 all checks passed, 0 actionable failures. Geddes: 0 defect flags, 7 coverage gaps (citing_corpus_incomplete x5; own_order_body_unverified and citing_own_body_unverified for 10109). GEDDES_RESOLUTIONS.json has no entries (no flags).

## Files opened beyond views
READ-only: sources of held texts (reports, EO_*.txt, EO_12553.txt), SELECTION.json, TRIAGE.json, LOOKUPS.md, report PDFs (pdftotext/pdftoppm). No PACKET.json/READ.md.

## Defects and notes
- The owner rule file D-20261129-board-extension-note (research/readiness/owner_rulings/2026-11-29-board-report-extensions.md) is not in the checkout; applied as described in the brief.
- EO 10117 is absent from Olney SELECTION.json lists.
- A cruden search for 10155 printed far more than needed (context cost).
- CLAUDE.md asks for HANDOFF reads/writes and Kean records; not done because the brief forbids writing outside the packet and scratch.
- Letter OCR years (1960, 1961, 19523) are damaged; dates were checked against page images (PDF pages: 10109 p2, 10114 p2, 10203 p3, 10303 p5, 10306 p3, 10314 p2, 10371 p2). The cover date is the cited source; the letter is cited as a source note.
