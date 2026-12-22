# Daily research digest

New York date: 2026-12-22. Generated mechanically; all findings remain provisional.

## Tracker headline

# Readiness tracker

**Numbered series: ready for human review 1,410 of 15,003 orders (9.4%)**

Unnumbered series (class catalogued_unnumbered, a separate denominator, no readiness count): 1,816 identities observed, a lower bound. Not part of the numbered-series proportion above.

Generation: `51147000793-1:74b0f74efe96443e95f91bddaaea1165a93372d85d99ee607f6c42fa08d99383` (the same id is in SUMMARY.json, READINESS_BY_ORDER.csv and STATUS.json).

An order is ready when the machines have finished every step it needs: each step is backed by a saved
source or a claim that passes the Stage 19 claim gate, or is recorded as searched to the end in
`research/readiness/EXHAUSTED.jsonl`. Human verification is a later, separate count.

Orders with a provisional YES/NO status: 3,801. The other 11,202 have not been researched yet.

Ready by text evidence: {'original_supported': 858, 'transcription_dependent': 551, 'custody_text_only': 1}. Provisional working texts do not authenticate originals.
Outstanding original replacement obligations: 850; quotation rechecks: 850. These remain work after readiness.

Text step provisional on a confirmed working text (separate from `done`, never an original; owner ruling 2026-10-31): 255. Confirmations rejected: {'grade_not_a_working_text_grade': 1, 'not_confirmed': 177}.

## Changes since the previous day

Comparison snapshot: 2026-12-21; intervening runs may be absent.
- claim-checker: claims_all_checks_passed: 1904 → 1909; claims_mechanical_fail: 82 → 77; claims_mechanical_pass: 1990 → 1995; held_distinct_sha256: 61412 → 60357
- family-rules: saved_texts_scanned: 92931 → 92993
- gessner-cards: one_step_from_ready: 176 → 177; ready_for_human_review: 1407 → 1410
- lachmann: assessed: 955 → 956; complete_text_confirmed: 860 → 830; confirmed: 809 → 778; in_scope: 955 → 956
- lambertini: pool_LAMBC: 588 → 586
- readiness-tracker: original_replacement_obligations: 884 → 850; quotation_recheck_obligations: 884 → 850; ready_for_human_review: 1407 → 1410; text_step_provisional_working_text: 284 → 255
- selden-fr-citers: bytes_downloaded: 0 → 855827; requests: 0 → 75; targets_total: 13045 → 13041
- shepard-citations: land_targets: 3558 → 3560; land_targets_with_any_edge: 1079 → 1080
- source-ladder: http_requests: 62 → 59; pool_network_requests: 61 → 58; retained_prior_attempt_records: 6995 → 7121
- theophilus-sources: failures_total: 51 → 726; orders_named_in_notices: 162 → 0
- tischendorf-originals: bytes_downloaded: 854021390 → 744317842; leads: 184 → 185; replacement_strong: 39 → 71; replacement_targets: 702 → 736
- tsiolkovsky-trajectory: W_hours: 7074.0 → 7076.5; a_hours_per_day2_latest: 0.75 → 1.16; days: 65 → 67; generations: 360 → 381
- x1-class-engine: modern_families_5_plus: 211 → 212

## Top shared unlocks

- orders_unblocked: 431; kind: machine_job; action: Re-fetch the PDFs Opus downloaded but left out of its release: add their URLs to research/readiness/FETCH_QUEUE.jsonl; blocker: OPUS_MEDIA_REFETCH_NEEDED
- orders_unblocked: 166; kind: machine_job; action: Fetch an official original for orders held only as a compiled transcription (Richardson, APP): orders from 1936 on were printed in the Federal Register (fr-originals / source-ladder route); earlier ones need an official compilation or archival copy; blocker: ONLY_COMPILED_TRANSCRIPTION_FOUND
- orders_unblocked: 73; kind: agent_check; action: Check the page location of fr-originals and official-compilation finds marked medium/low confidence; blocker: ORIGINAL_FOUND_NEEDS_PAGE_CHECK
- orders_unblocked: 17; kind: agent_check; action: Compare the ProQuest replica scan's pages with the order (pinakes-proquest-ingest ORDERS.csv, texts/) and use the scan as provisional working text under the 2026-10-21 owner rulings (proquest-request, transcription-as-text), disclosed and rechecked against an original when one is held; blocker: ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK
- orders_unblocked: 10; kind: one_source; action: Retrieve shared source EO::4314; blocker: SHARED_SOURCE_NOT_RETRIEVED:EO::4314
- orders_unblocked: 6; kind: one_source; action: Retrieve shared source EO::6868; blocker: SHARED_SOURCE_NOT_RETRIEVED:EO::6868
- orders_unblocked: 3; kind: one_source; action: Retrieve shared source EO::6964; blocker: SHARED_SOURCE_NOT_RETRIEVED:EO::6964

## Open asks for the owner (Kean register)

- A-20261108-lean-main (2026-11-08, claude): Should bulk job outputs, data and attempt receipts (~163,000 of main's 194,167 files) be packed into fewer files or moved out of main's tree, accepting that path-based pins and citations must then be re-issued?
- A-20261110-ulpian-named-war (2026-11-10, Claude): Count service in a named war as a dated fact? Eight returned L1R orders (EO 437, 444, 453, 411 and four others; list in research/ulpian/jacquard-l1r-correction/COORDINATOR.jsonl) say the person is a veteran of the Civil War (1861-1865) or the Spanish war (1898) but print no date. RULE.md v2 section 
- A-20261111-film709-count (2026-11-11, Claude): NYU Film 709 (11 reels, EO 1-7403) is free to scan yourself at Bobst on the ScanPro stations, and NARA New York is closed. Count your own Film 709 scans as the R38 microfilm witness, like M1118? Bytes stay private (owner inbox, as with Hein); only hashes and page facts go public. Counting starts onl
- A-20261112-generate-verify-comparison (2026-11-12, Claude): Approve one bounded comparison, generate-then-verify (Nalimov script drafts) against the current producer route, on the same 10 prescreened orders (EO 10302, 10779, 10918, 11056, 11232, 11352, 11361, 11512, 12737, 13765), with the same sources, the same blind two-arm Opus review with planted control
- A-20261112-lind-repair-12437-11943 (2026-11-12, Claude): Optional: may Claude spend up to $8 list-price allowance (all-in) to repair EO 12437 and EO 11943, the two stage-0 claims each rejected by one blind arm for a single sentence (a false search statement; an imprecise effective date)? Steps: one producer correction of those sentences, overlay-check wit
- A-20261113-lind-12753-reconfirm (2026-11-13, Claude): EO 12753's lifecycle approval was reconfirmed by script, which D-20261110-no-mechanical-reconfirmation-for-models does not allow for model producers. Choose: (a) one fresh Sonnet producer session reconfirms the working sheet as a producer (about $0.5 cap), then re-assemble, re-check and re-complete;
- A-20261124-3 (2026-11-24, Claude (Opus 5.5)): Which kinds of ProQuest unnumbered presidential document should the census count as executive orders? The 3,941 missing candidates are land orders and operative orders by title. Should any of these also count: letters of instruction (806 signed), personal actions such as passes and discharges (583),
- A-20261124-stateless-gauge (2026-11-24, Claude (Opus 5.5)): Run the stateless gauge on your PC (install Claude Code with 'irm https://claude.ai/install.ps1 | iex', log in, then the commands in jobs/maudslay-conveyor/README.md 'Stateless mode and the gauge'; dry-run forecast 24.24 USD against a 25 USD cap). Also: the gauge's disagreement threshold was given a

## Published output status

A failed attempt preserves the prior successful output. Newer failure receipts are retained under jobs/_attempts; the current workflow status is authoritative for this execution.
- hathi-gpo-orders: unknown (no run link)
- photius-csc-printings: unknown (no run link)
- photius-free-printings: unknown (no run link)
- photius-gpo-volumes: unknown (no run link)
- photius-replica-check: unknown (no run link)
[Current workflow status and retained attempt artifacts](https://github.com/D3m0sthene5/Executive-Orders/actions/runs/51147000793)
