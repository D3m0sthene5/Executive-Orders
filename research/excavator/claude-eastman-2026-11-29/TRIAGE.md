# Eastman triage: Bentham production.one_step_away (192 orders), 2026-11-29

Every count below comes from scripts (`/home/claude/scratch-eastman/triage.py`, `precheck.py`, `report.py`) run read-only on `/home/claude/eo-full` (branch claude/next-steps-1129); no model judged any legal question. Machine-readable detail per order is in `TRIAGE.json`.

## Counts

| Stratum | Orders |
|---|---|
| (a) report held at cited hash, dispatch pre-check passes, untouched on 2026-11-25 | 30 |
| (a) report held, pre-check passes, but in a Bracton batch on 2026-11-25 | 6 |
| (a) report held, but the order's own original is custody_record_only | 8 |
| (a/e) report held, attempted in Baldus-2 and not adopted | 12 |
| (b) report text held, PDF bytes only in the Pergamon store | 36 |
| (b) Taft-Hartley board of inquiry (no NMB report exists) | 2 |
| (b) RLA board, no NMB report cited or held | 7 |
| (d) non-board, sole blocker CLAIM_CHECK_FAILED:clause_inventory | 2 |
| (d) non-board, sole blocker CLAIM_INCOMPLETE:ending_or_current_basis | 14 |
| (d) non-board, sole blocker FIRST_END_UNRESOLVED | 42 |
| (d) non-board, sole blocker OPEN_SOURCE_AUDIT | 4 |
| (d) non-board, sole blocker OPUS_MEDIA_NONE_CITED | 5 |
| (d) non-board, sole blocker OPUS_MEDIA_ORIGINAL_NOT_KEPT | 1 |
| (d) non-board, sole blocker OPUS_MEDIA_PARTLY_RESOLVED | 5 |
| (d) non-board, sole blocker OPUS_MEDIA_REFETCH_NEEDED | 14 |
| (d) non-board, sole blocker QUARANTINED_RELATIONSHIP_CONFLICT | 4 |
| Total | 192 |

Top level: (a) held and not tried in Baldus-2 44; (a/e) held and tried in Baldus-2 12; (b) not held in this checkout 45; (d) non-board 91.

Every cited report PDF found in ptolemy raw or astra pdf re-hashed to the sha256 its dossier cites. No board order cites a report whose bytes are absent everywhere: the 36 (b) orders with a cited hash have the text in source-ladder and the bytes in the Pergamon release store (eumenes registry), which Olney and the claim kit can fetch and re-hash (`kit_supports_pergamon: true`), but which this checkout does not hold.

## Per-stratum order lists

**(a) report held at cited hash, dispatch pre-check passes, untouched on 2026-11-25** (30): 10109 (1950), 10114 (1950), 10117 (1950), 10203 (1951), 10285 (1951), 10303 (1951), 10306 (1951), 10314 (1951), 10319 (1952), 10371 (1952), 10406 (1952), 10643 (1955), 10693 (1956), 10709 (1957), 10749 (1958), 10750 (1958), 10811 (1959), 10923 (1961), 10926 (1961), 10933 (1961), 10963 (1961), 10965 (1961), 11042 (1962), 11101 (1963), 11115 (1963), 11121 (1963), 12132 (1979), 12182 (1979), 12207 (1980), 12370 (1982)

**(a) report held, pre-check passes, but in a Bracton batch on 2026-11-25** (6): 10372 (1952), 10760 (1958), 10944 (1961), 10969 (1961), 12085 (1978), 12095 (1978)

**(a) report held, but the order's own original is custody_record_only** (8): 10051 (1949), 10125 (1950), 10622 (1955), 10868 (1960), 10874 (1960), 10953 (1961), 10975 (1961), 11694 (1973)

**(a/e) report held, attempted in Baldus-2 and not adopted** (12): 10010 (1948), 10147 (1950), 10449 (1953), 10509 (1953), 10635 (1955), 10875 (1960), 10904 (1961), 11006 (1962), 11008 (1962), 11011 (1962), 11027 (1962), 11040 (1962)

**(b) report text held, PDF bytes only in the Pergamon store** (36): 9922 (1948), 9923 (1948), 9929 (1948), 9936 (1948), 9940 (1948), 9948 (1948), 9991 (1948), 10120 (1950), 10142 (1950), 10770 (1958), 10877 (1960), 11015 (1962), 11050 (1962), 11127 (1963), 11131 (1963), 11135 (1964), 11168 (1964), 11169 (1964), 11170 (1964), 11180 (1964), 11181 (1964), 11243 (1965), 11276 (1966), 11291 (1966), 11308 (1966), 11324 (1967), 11433 (1968), 11443 (1969), 11745 (1973), 11852 (1975), 11876 (1975), 12373 (1982), 12384 (1982), 12385 (1982), 12393 (1982), 12405 (1983)

**(b) Taft-Hartley board of inquiry (no NMB report exists)** (2): 10106 (1950), 11078 (1963)

**(b) RLA board, no NMB report cited or held** (7): 10078 (1949), 10971 (1961), 11033 (1962), 11356 (1967), 11444 (1969), 12386 (1982), 12414 (1983)

**(d) CLAIM_CHECK_FAILED:clause_inventory** (2): 10494 (1953), 12743 (1991)

**(d) CLAIM_INCOMPLETE:ending_or_current_basis** (14): 9303 (1943), 9591 (1945), 10440 (1953), 11262 (1965), 11293 (1966), 11849 (1975), 11941 (1976), 11971 (1977), 11973 (1977), 11998 (1977), 12439 (1983), 12487 (1984), 12499 (1985), 12502 (1985)

**(d) FIRST_END_UNRESOLVED** (42): 5825 (1932), 6331B (1933), 6370 (1933), 6437 (1933), 6530 (1933), 6743 (1934), 8179 (1939), 8300 (1939), 8705 (1941), 9301 (1943), 10415 (1952), 10951 (1961), 11054 (1962), 11195 (1965), 11206 (1965), 11213 (1965), 11284 (1966), 11321 (1966), 11417 (1968), 11436 (1968), 11650 (1972), 11706 (1973), 11771 (1974), 12121 (1979), 12187 (1979), 12189 (1980), 12209 (1980), 12285 (1981), 12442 (1983), 12449 (1983), 12686 (1989), 12792 (1992), 12946 (1995), 12964 (1995), 13032 (1996), 13038 (1997), 13075 (1998), 13090 (1998), 13168 (2000), 13210 (2001), 13227 (2001), 13997 (2021)

**(d) OPEN_SOURCE_AUDIT** (4): 9789 (1946), 13783 (2017), 13792 (2017), 13807 (2017)

**(d) OPUS_MEDIA_NONE_CITED** (5): 11446 (1969), 11623 (1971), 11997 (1977), 12432 (1983), 12572 (1986)

**(d) OPUS_MEDIA_ORIGINAL_NOT_KEPT** (1): 12411 (1983)

**(d) OPUS_MEDIA_PARTLY_RESOLVED** (5): 10145 (1950), 10367 (1952), 10957 (1961), 10991 (1962), 11238 (1965)

**(d) OPUS_MEDIA_REFETCH_NEEDED** (14): 7951 (1938), 8480 (1940), 10057 (1949), 10110 (1950), 10153 (1950), 10451 (1953), 10674 (1956), 10977 (1961), 11267 (1966), 11300 (1966), 11406 (1968), 11629 (1971), 11931 (1976), 12139 (1979)

**(d) QUARANTINED_RELATIONSHIP_CONFLICT** (4): 11708 (1973), 11812 (1974), 12076 (1978), 14006 (2021)

In a3, the pre-check reports `custody_record_only` on the ORIGINAL and CLAUSES evidence, the same block Bracton's dispatch check recorded for EO 10051, 10125, 10622, 10868, 10874, 10971 and 10975.

## (c) Olney exception reasons

Of the board orders in the stratum, 90 are Olney v3 exceptions; EO 9991 is Olney-selected but its original is custody_record_only, and it was run in Olney s3/s5 on 2026-11-25. Orders by reason family (an order counts once per family):

| Reason family | Orders |
|---|---|
| report_or_letter_date | 58 |
| clause_inventory_or_wording | 41 |
| report_extension | 28 |
| procedural_event | 22 |
| identity_or_shared_report | 14 |
| savings_scan | 12 |

Per order (reasons as SELECTION.json writes them):

- 9922 [b1]: letter_date_line_status_uncertain; order_identity_not_in_span
- 9923 [b1]: letter_held_submission_not_found
- 9929 [b1]: board_creation_sentences:0; letter_held_submission_not_found
- 9936 [b1]: letter_held_submission_not_found
- 9940 [b1]: report_extension_approval_date_unparsed:p4; report_extension_outside_held_text:p25
- 9948 [b1]: report_extension_deadline_not_printed:p3
- 10010 [a0]: report_procedural_event_outside_held_text:stipulation:p27; report_shared_with_follow_on_order
- 10051 [a3]: letter_date_line_location_disagrees
- 10109 [a1]: board_creation_sentences:0; cover_date_differs_from_letter
- 10114 [a1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 10120 [b1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 10125 [a3]: report_date_not_corroborated:CONFLICT_IMAGE_CHECK_NEEDED; text_after_standstill:H arry  S. T r um an Chapter IV— Product
- 10142 [b1]: report_extension_deadline_not_printed:p4; report_extension_outside_held_text:p21; report_extension_outside_held_text:p25; report_extension_outside_held_text:p26; report_extension_outside_held_text:p27; report_procedural_event:stipulation:p4; report_procedural_event_outside_held_text:member_change:p34; report_procedural_event_outside_held_text:member_change:p35
- 10147 [a0]: report_extension_deadline_not_printed:p4; report_procedural_event:stipulation:p4
- 10203 [a1]: report_extension_multiple:p8; report_extension_outside_held_text:p65; report_extension_outside_held_text:p80; report_procedural_event:reconstitution:p7
- 10285 [a1]: other_command_wording:Executive Order No.  1; report_procedural_event:reconstitution:p3
- 10303 [a1]: dossier_inventory_not_single_clause:2; report_extension_multiple:p8; report_extension_outside_held_text:p40; report_extension_outside_held_text:p66
- 10306 [a1]: other_command_wording:Executive Order No.  1; report_extension_multiple:p6; report_extension_outside_held_text:p74; report_procedural_event_outside_held_text:stipulation:p54
- 10314 [a1]: cover_date_differs_from_letter; other_command_wording:section 502; report_extension_approval_date_not_printed:p5; report_extension_deadline_not_printed:p4; report_procedural_event:stipulation:p4
- 10319 [a1]: dossier_inventory_not_single_clause:17; report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 10371 [a1]: report_extension_approval_date_not_printed:p5; report_extension_approval_date_unparsed:p5; report_extension_outside_held_text:p12; report_procedural_event:stipulation:p6; text_after_standstill:In performing its functions under this  
- 10372 [a2]: letter_held_submission_not_found; text_after_standstill:In performing its functions under this  
- 10406 [a1]: report_extension_approval_date_unparsed:p5; report_extension_multiple:p5; report_procedural_event:reconvening:p5; report_procedural_event:stipulation:p5; text_after_standstill:In performing its functions under this  
- 10449 [a0]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED; text_after_standstill:(Continued on next page) CONTENTS   THE 
- 10509 [a0]: cover_date_differs_from_letter
- 10622 [a3]: dossier_inventory_not_single_clause:3; multi_clause_claim; report_extension_outside_held_text:p16
- 10635 [a0]: letter_address_not_located; standstill_sentence_ambiguous
- 10643 [a1]: letter_address_not_located
- 10693 [a1]: letter_date_line_reads_cleanly_but_lind_did_not
- 10709 [a1]: board_creation_sentences:0; letter_address_not_located
- 10749 [a1]: report_extension_multiple:p7; report_procedural_event_outside_held_text:stipulation:p17; standstill_sentence_ambiguous
- 10750 [a1]: report_extension_multiple:p7; report_procedural_event_outside_held_text:stipulation:p15; report_procedural_event_outside_held_text:stipulation:p16; standstill_sentence_ambiguous
- 10760 [a2]: report_procedural_event:reconstitution:p7; report_procedural_event:stipulation:p7
- 10770 [b1]: report_extension_outside_held_text:p14; report_extension_outside_held_text:p9
- 10811 [a1]: cover_date_differs_from_letter; other_command_wording:revoked
- 10868 [a3]: report_extension_multiple:p8; report_procedural_event:stipulation:p6; report_procedural_event:stipulation:p8
- 10874 [a3]: report_procedural_event:reconvening:p4
- 10875 [a0]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED; standstill_sentence_ambiguous
- 10877 [b1]: report_extension_outside_held_text:p10; report_extension_outside_held_text:p11; report_procedural_event_outside_held_text:stipulation:p10
- 10904 [a0]: report_extension_multiple:p6; report_procedural_event:reconvening:p6; report_procedural_event:stipulation:p6
- 10923 [a1]: report_extension_multiple:p7; report_shared_with_follow_on_order
- 10926 [a1]: board_creation_sentences:0; follow_on_order; letter_date_not_located:DAMAGED; other_command_wording:Executive Order No. 1; report_shared_with_follow_on_order
- 10933 [a1]: board_creation_sentences:0; follow_on_order; letter_date_ocr_damaged; report_shared_with_follow_on_order
- 10944 [a2]: report_extension_deadline_not_printed:p3; report_extension_outside_held_text:p33; report_extension_outside_held_text:p9; report_procedural_event:stipulation:p8; report_procedural_event_outside_held_text:stipulation:p33
- 10953 [a3]: report_extension_outside_held_text:p25; report_procedural_event_outside_held_text:stipulation:p25; standstill_sentence_lacks_no_change_or_agreement
- 10963 [a1]: letter_date_line_status_uncertain; report_extension_multiple:p5; report_extension_outside_held_text:p43
- 10965 [a1]: report_date_not_corroborated:CONFLICT_IMAGE_CHECK_NEEDED
- 10969 [a2]: report_extension_approval_date_not_printed:p4; report_procedural_event:member_change:p6
- 10975 [a3]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11006 [a0]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11008 [a0]: report_extension_outside_held_text:p33; report_procedural_event_outside_held_text:stipulation:p33
- 11011 [a0]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11015 [b1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11027 [a0]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED; standstill_sentence_ambiguous
- 11040 [a0]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11042 [a1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11050 [b1]: report_date_not_corroborated:CONFLICT_IMAGE_CHECK_NEEDED
- 11101 [a1]: congressional_action; nmb_lists_extra_documents; no_change_wording_without_standstill_pattern
- 11115 [a1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11121 [a1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11127 [b1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11131 [b1]: board_creation_sentences:0; report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11135 [b1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11168 [b1]: letter_date_not_located:OBSERVED_BODY_ONLY; report_shared_with_follow_on_order
- 11169 [b1]: letter_date_not_located:OBSERVED_BODY_ONLY; report_shared_with_follow_on_order
- 11170 [b1]: letter_date_not_located:OBSERVED_BODY_ONLY; report_shared_with_follow_on_order
- 11180 [b1]: no_change_wording_without_standstill_pattern; report_date_not_corroborated:CONFLICT_IMAGE_CHECK_NEEDED
- 11181 [b1]: letter_date_not_located:OBSERVED_BODY_ONLY; report_shared_with_follow_on_order
- 11243 [b1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED; standstill_sentence_lacks_no_change_or_agreement
- 11276 [b1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11291 [b1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11308 [b1]: report_date_not_corroborated:CONFLICT_IMAGE_CHECK_NEEDED
- 11324 [b1]: board_creation_sentences:0; congressional_action; nmb_lists_extra_documents; other_order_number_in_span:1132; report_extension_deadline_ambiguous:p5; report_extension_deadline_not_printed:p8; report_procedural_event:stipulation:p5
- 11433 [b1]: report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED
- 11443 [b1]: board_creation_sentences:0; report_date_not_corroborated:CONFLICT_IMAGE_CHECK_NEEDED
- 11694 [a3]: submission_sentence_not_found
- 11745 [b1]: report_extension_multiple:p5
- 11852 [b1]: report_date_not_corroborated:CONFLICT_IMAGE_CHECK_NEEDED
- 11876 [b1]: letter_date_not_located:OBSERVED_DATELINE_OCR_CORRECTED; nmb_lists_extra_documents; no_change_wording_without_standstill_pattern; reconvened_or_supplemental_report; savings_source_not_the_revoking_order
- 12085 [a2]: dossier_inventory_not_single_clause:3; report_extension_approval_date_not_printed:p3; savings_source_table_not_found
- 12095 [a2]: congressional_action; dossier_inventory_not_single_clause:2; report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED; savings_source_table_not_found
- 12132 [a1]: dossier_inventory_not_single_clause:4; letter_held_submission_not_found; savings_source_table_not_found
- 12182 [a1]: dossier_inventory_not_single_clause:3; report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED; savings_source_table_not_found
- 12207 [a1]: dossier_inventory_not_single_clause:3; savings_source_table_not_found; submission_sentence_not_found
- 12370 [a1]: congressional_action; dossier_inventory_not_single_clause:3; multi_clause_claim; nmb_lists_extra_documents; report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED; savings_source_not_the_revoking_order
- 12373 [b1]: dossier_inventory_not_single_clause:3; savings_source_not_the_revoking_order
- 12384 [b1]: dossier_inventory_not_single_clause:5; report_date_not_corroborated:UNREAD_IMAGE_CHECK_NEEDED; savings_source_not_the_revoking_order
- 12385 [b1]: dossier_inventory_not_single_clause:5; report_date_not_corroborated:CONFLICT_IMAGE_CHECK_NEEDED; savings_source_not_the_revoking_order
- 12393 [b1]: dossier_inventory_not_single_clause:4; report_extension_deadline_ambiguous:p10; report_procedural_event:stipulation:p10; savings_source_not_the_revoking_order
- 12405 [b1]: dossier_inventory_not_single_clause:3; report_extension_outside_held_text:p9; savings_source_not_the_revoking_order

## (d) Non-board orders by sole blocker

- CLAIM_CHECK_FAILED:clause_inventory (2): 10494, 12743
- CLAIM_INCOMPLETE:ending_or_current_basis (14): 9303, 9591, 10440, 11262, 11293, 11849, 11941, 11971, 11973, 11998, 12439, 12487, 12499, 12502
- FIRST_END_UNRESOLVED (42): 5825, 6331B, 6370, 6437, 6530, 6743, 8179, 8300, 8705, 9301, 10415, 10951, 11054, 11195, 11206, 11213, 11284, 11321, 11417, 11436, 11650, 11706, 11771, 12121, 12187, 12189, 12209, 12285, 12442, 12449, 12686, 12792, 12946, 12964, 13032, 13038, 13075, 13090, 13168, 13210, 13227, 13997
- OPEN_SOURCE_AUDIT (4): 9789, 13783, 13792, 13807
- OPUS_MEDIA_NONE_CITED (5): 11446, 11623, 11997, 12432, 12572
- OPUS_MEDIA_ORIGINAL_NOT_KEPT (1): 12411
- OPUS_MEDIA_PARTLY_RESOLVED (5): 10145, 10367, 10957, 10991, 11238
- OPUS_MEDIA_REFETCH_NEEDED (14): 7951, 8480, 10057, 10110, 10153, 10451, 10674, 10977, 11267, 11300, 11406, 11629, 11931, 12139
- QUARANTINED_RELATIONSHIP_CONFLICT (4): 11708, 11812, 12076, 14006

## (e) Orders attempted on 2026-11-25

Baldus-2 (m01 8, m02 8, m03 7 orders) adopted 11 of 23: m01 adopted 10029, 10038, 10048, 10130, 10138, 10139; m02 adopted 10165, 10511, 10862, 10888; m03 adopted 10919. Those 11 have left the stratum. The 12 still in it:

- 10010 (m01): submitted; rejected by both blind arms (earlier_end_check rationale defect)
- 10147 (m01): submitted; rejected by blind arm B (extension in held report not recorded as later event)
- 10449 (m02): blocked: no board constituted (parties agreed 1953-04-26)
- 10509 (m02): submitted; rejected by arm B after reveal (cover-date route: letter date line misread)
- 10635 (m02): blocked: FR printing splits the no-change sentence (page images needed)
- 10875 (m02): blocked: no-change sentence OCR-damaged in held 25 FR 3567 text
- 10904 (m03): blocked: two presidential report-time extensions, approval dates not held
- 11006 (m03): blocked: two report-time extensions, approval dates not held
- 11008 (m03): blocked: extension approval on PDF p33, outside held text (pages 1-8)
- 11011 (m03): blocked: report-time extension, approval date not held
- 11027 (m03): blocked: report-time extension, approval date not held
- 11040 (m03): blocked: several report-time extensions, approval dates not held

Bracton c01-c05 (45 orders, 9 per batch) submitted no claim: every member was blocked (report bytes missing from the producers' sparse checkouts, or no citable evidence span) or dispatch-blocked. Of those 45, the stratum still holds: 10010, 10051, 10125, 10142, 10147, 10415, 10440, 10449, 10494, 10509, 10622, 10635, 10868, 10874, 10875, 10877, 10904, 10971, 10975, 11006, 11008, 11011, 11015, 11027, 11033, 11040.

Orders touched by other 2026-11-25 Bracton batches (c06-c12, p02, p04, s01, Olney s0-s5 and x1), excluded from stage 0: 5825 (p04), 6437 (c11), 6530 (c11), 6743 (c11), 8179 (c11), 8300 (c11), 8705 (c11), 9301 (c11), 9303 (c11), 9591 (c11), 9936 (olney/s3), 9991 (c12/olney/s3/olney/s5), 10372 (olney/x1-extension-trial), 10760 (olney/s2/olney/s4), 10944 (olney/s1), 10969 (olney/s2/olney/s4), 11135 (c06), 11168 (c06), 11169 (c06), 11170 (c06), 11180 (c06), 11181 (c06), 11195 (c06), 11206 (c06), 11213 (c06), 11321 (p02), 11356 (c07), 11417 (c07), 11433 (c07), 11436 (c07), 11443 (c07), 11444 (c07), 11650 (c07), 11706 (p02), 11708 (p02), 11771 (p02), 11812 (p02), 11849 (p02), 11876 (c08), 11941 (c08), 11971 (c08), 11973 (c08), 11998 (c08), 12076 (c08), 12085 (c08), 12095 (c08), 12121 (c08), 12187 (p02), 12189 (p02), 12373 (c09), 12384 (c09), 12385 (c09), 12386 (c09), 12393 (c09), 12405 (c09), 12414 (c09), 12439 (c09), 12792 (p04), 12946 (p04), 12964 (c10), 13032 (c10), 13038 (c10), 13075 (c10), 13090 (c10), 13168 (c10), 13210 (c10), 13227 (p04), 13783 (p04), 13792 (p04), 13807 (p04), 13997 (p04), 14006 (p04).

## Report-time extension flag

`held_text`: the held source-ladder text (usually PDF pages 1-8) mentions an extension near "report", the case that blocked 6 of 7 in m03 when no approval date is printed. `outside_held_text_only`: only PDF pages outside the held text mention one (the EO 11008 block). The flag finds wording only; whether an approval date is printed needs a reader.

- a0_board_report_held_baldus2_attempted, held_text (10): 10010 p7, 10147 p4, 10509 p4, 10635 p5, 10875 p5,57,81,82, 10904 p6, 11006 p7,32, 11011 p9, 11027 p7, 11040 p5,6
- a0_board_report_held_baldus2_attempted, outside_held_text_only (1): 11008 p33
- a1_dispatchable_untouched, held_text (22): 10109 p7,14, 10203 p8,65,80, 10303 p8,40,66, 10306 p6,74, 10314 p4,5, 10319 p1, 10371 p5,12, 10406 p5, 10643 p7,55,56, 10749 p7, 10750 p7, 10811 p6, 10923 p7, 10926 p8,24,31,32, 10933 p7, 10963 p5,43, 11115 p7, 11121 p7,15, 12132, 12182, 12207, 12370 p8
- a1_dispatchable_untouched, outside_held_text_only (3): 10693 p9, 10709 p37, 11042 p9,18
- a2_dispatchable_touched_2026_11_25, held_text (5): 10372 p5,19, 10944 p3,9,33, 10969 p4, 12085 p3, 12095 p7
- a3_original_custody_blocked, held_text (2): 10051 p4, 10868 p8
- a3_original_custody_blocked, outside_held_text_only (3): 10622 p16, 10953 p5,25, 10975 p13
- b1_board_report_text_held_bytes_pergamon_only, held_text (18): 9929, 9940, 9948, 10120, 10142, 11015, 11050, 11135, 11168, 11169, 11170, 11181, 11276, 11324, 11443, 11745, 11876, 12384

Baldus-2 outcome by the same tiers: held_text: 7 of 17 adopted; none_found: 2 of 3 adopted; outside_held_text_only: 2 of 3 adopted. Three of the held_text adoptions (EO 10511, 10862, 10888, m02) rest on an extension passage with no printed approval date, recorded as a source note; Olney v3 and the m03 producer treat that case as a block, so the next wave must choose one rule before dispatch.

## Recommended stage-0 draw (30 orders, 1 lane)

Pool: a1 (30 orders: report PDF held at the cited hash, dispatch pre-check passes, no 2026-11-25 attempt). The draw rotates across decades and, within a decade, takes orders with no extension wording found before those with it. The pool holds exactly 30, so the draw is the whole pool.

| Order | Signed | PEB | Extension tier | Olney reasons |
|---|---|---|---|---|
| 10109 | 1950-02-10 | 80 | held_text | board_creation_sentences; cover_date_differs_from_letter |
| 10114 | 1950-03-03 | 82 | none_found | report_date_not_corroborated |
| 10117 | 1950-03-20 | 83 | none_found |  |
| 10203 | 1951-01-13 | 94 | held_text | report_extension_multiple; report_extension_outside_held_text; report_extension_outside_held_text; report_procedural_event |
| 10285 | 1951-09-06 | 95 | none_found | other_command_wording; report_procedural_event |
| 10303 | 1951-11-06 | 97 | held_text | dossier_inventory_not_single_clause; report_extension_multiple; report_extension_outside_held_text; report_extension_outside_held_text |
| 10306 | 1951-11-15 | 98 | held_text | other_command_wording; report_extension_multiple; report_extension_outside_held_text; report_procedural_event_outside_held_text |
| 10314 | 1951-12-17 | 99 | held_text | cover_date_differs_from_letter; other_command_wording; report_extension_approval_date_not_printed; report_extension_deadline_not_printed; report_procedural_event |
| 10319 | 1952-01-04 | 100 | held_text | dossier_inventory_not_single_clause; report_date_not_corroborated |
| 10371 | 1952-07-09 | 101 | held_text | report_extension_approval_date_not_printed; report_extension_approval_date_unparsed; report_extension_outside_held_text; report_procedural_event; text_after_standstill |
| 10406 | 1952-11-06 | 103 | held_text | report_extension_approval_date_unparsed; report_extension_multiple; report_procedural_event; report_procedural_event; text_after_standstill |
| 10643 | 1955-11-07 | 114 | held_text | letter_address_not_located |
| 10693 | 1956-12-22 | 116 | outside_held_text_only | letter_date_line_reads_cleanly_but_lind_did_not |
| 10709 | 1957-05-09 | 118 | outside_held_text_only | board_creation_sentences; letter_address_not_located |
| 10749 | 1958-01-21 | 120 | held_text | report_extension_multiple; report_procedural_event_outside_held_text; standstill_sentence_ambiguous |
| 10750 | 1958-01-28 | 121 | held_text | report_extension_multiple; report_procedural_event_outside_held_text; report_procedural_event_outside_held_text; standstill_sentence_ambiguous |
| 10811 | 1959-04-22 | 125 | held_text | cover_date_differs_from_letter; other_command_wording |
| 10923 | 1961-02-24 | 136 | held_text | report_extension_multiple; report_shared_with_follow_on_order |
| 10926 | 1961-03-18 | 135 | held_text | board_creation_sentences; follow_on_order; letter_date_not_located; other_command_wording; report_shared_with_follow_on_order |
| 10933 | 1961-04-12 | 136 | held_text | board_creation_sentences; follow_on_order; letter_date_ocr_damaged; report_shared_with_follow_on_order |
| 10963 | 1961-09-01 | 139 | held_text | letter_date_line_status_uncertain; report_extension_multiple; report_extension_outside_held_text |
| 10965 | 1961-10-05 | 140 | none_found | report_date_not_corroborated |
| 11042 | 1962-08-10 | 151 | outside_held_text_only | report_date_not_corroborated |
| 11101 | 1963-04-03 | 154 | none_found | congressional_action; nmb_lists_extra_documents; no_change_wording_without_standstill_pattern |
| 11115 | 1963-07-04 | 155 | held_text | report_date_not_corroborated |
| 11121 | 1963-10-09 | 156 | held_text | report_date_not_corroborated |
| 12132 | 1979-05-08 | 190 | held_text | dossier_inventory_not_single_clause; letter_held_submission_not_found; savings_source_table_not_found |
| 12182 | 1979-12-14 | 192 | held_text | dossier_inventory_not_single_clause; report_date_not_corroborated; savings_source_table_not_found |
| 12207 | 1980-04-12 | 193 | held_text | dossier_inventory_not_single_clause; savings_source_table_not_found; submission_sentence_not_found |
| 12370 | 1982-07-08 | 194 | held_text | congressional_action; dossier_inventory_not_single_clause; multi_clause_claim; nmb_lists_extra_documents; report_date_not_corroborated; savings_source_not_the_revoking_order |

Decades: 1950s 17, 1960s 9, 1970s 2, 1980s 2. Extension tiers: held_text 22, none_found 5, outside_held_text_only 3.

## Expected yield

Three models, each from Baldus-2's 23 measured outcomes, low end with the three m02 source-note adoptions counted as blocks (the Olney v3 and m03 rule), high end as adopted. Flat rate (8 or 11 of 23): 10.4 to 14.3. By signing period (1948-1950: 7-7 of 9; 1951-1960: 0-3 of 7; 1961-1963: 1-1 of 7; draw periods 1948-1950 3, 1951-1960 14, 1961-1963 9, after_1963 4): 5.0 to 11.5. By extension tier: see below. The period model fits the measured decline across m01-m03 and the draw is later than Baldus-2 (only 3 of 30 signed 1948-50), so the defensible range is 5 to 12 adopted of 30; the flat model's 14.3 is a ceiling. The a1 orders carry 2.8 Olney exception reasons each against 1.8 for the Baldus-2 orders, which also points to the lower half. The rule for an extension passage with no printed approval date moves the answer more than anything else: under the m02 rule the period model gives the high end, under the Olney v3 and m03 rule the low end.

Extension-tier model: Baldus-2's adoption rate per tier (held_text 7 of 17, none_found 2 of 3, outside_held_text_only 2 of 3) applied to the draw's mix gives 10.5 to 14.4; the tiers barely separate outcomes (17 of the 23 Baldus-2 orders fall in held_text), so this model adds little.

## Limits

- The dispatch pre-check runs on the committed dossiers, not on a prepared packet; kit prepare can still refuse on freshness, prior-research drift or reservations. No packet was prepared for this triage.
- Board detection is lexical. EO 10951 (extends a Taft-Hartley board of inquiry's time) is counted non-board; EO 10106 and 11078 are Taft-Hartley boards of inquiry, which have no NMB report.
- Four a1 orders (EO 10109, 10709, 10926, 10933) have Olney reason board_creation_sentences:0: their own text creates no board (EO 10926 extends the report time of the EO 10919 board; 10933 shares PEB 136 with 10923). They pass the pre-check but need the follow-on-order route, not the board rule.
- The extension screen finds wording; it does not read whether an approval date or new deadline is printed.
