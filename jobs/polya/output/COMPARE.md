# POLYA compare (generated; repo_head 18a189ca5b95178f5777c90c193b7048e7ee5fb1)

Pool: 15003 orders, 1407 ready, 13596 not ready (2394 decided, 11202 undecided). Reach is not yield.

| frame | units | orders reachable | % not-ready | Gini | max unit | top10 covers | top100 covers | greedy top10 | reached with <=2 open steps | median open steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| F0_order | 13596 | 13596 | 100.0% | 0.00 | 1 | 0.1% | 0.7% | 0.1% | 207 | 5 |
| F1_ending_instrument | 1729 | 2447 | 18.0% | 0.38 | 199 | 3.4% | 6.8% | 3.4% | 163 | 5 |
| F2_actor_provision_record | 1332 | 927 | 6.8% | 0.40 | 126 | 2.2% | 3.6% | 2.5% | 78 | 4 |
| F3_source_document | 11 | 31 | 0.2% | 0.45 | 10 | 0.2% | 0.2% | 0.2% | 1 | 5 |
| F4_legal_family_template | 1676 | 3169 | 23.3% | 0.66 | 866 | 11.9% | 16.0% | 12.6% | 163 | 4 |
| F5_owner_or_codebook_decision | 6 | 11745 | 86.4% | 0.79 | 11202 | 86.4% | 86.4% | 86.4% | 119 | 5 |
| F6_missing_input_type | 12 | 2394 | 17.6% | 0.50 | 1166 | 17.6% | 17.6% | 17.6% | 206 | 4 |
| F7_aux_current_predicate_table | 1726 | 210 | 1.5% | 0.20 | 13 | 0.4% | 0.8% | 0.5% | 0 | 3 |
| F8_work_backwards_reviewer | 430 | 290 | 2.1% | 0.49 | 141 | 1.6% | 1.8% | 1.7% | 207 | 1 |
| F9_single_blocker_frontier | 13 | 11193 | 82.3% | 0.92 | 11017 | 82.3% | 82.3% | 82.3% | 177 | 5 |

Distinct not-ready orders reached across nonbaseline frames: 13596 (deduplicated union).
Potential is conditional on completing all affected clauses. Realized readiness change is unmeasured. A single blocker category can require several research actions.
Input snapshot SHA-256: 941478b1db1906e34d4270e7295ea4096603adafa30ec3911f4179b29f285dc0

| step | open (not ready) | open (decided, not ready) | views reaching orders with it open |
|---|---:|---:|---|
| provisional_status | 11202 | 0 | F1/NO_hypothesis_for_undecided 1689 |
| original_text | 195 | 10 | F3/claim_kit_source_family 7 |
| clause_inventory | 13394 | 2193 | F4/x1_text_cluster 1577 |
| ending_or_current_basis | 13558 | 2357 | F4/claim_kit_family 1663, F2/actor_provision_record 927, F1/ending_of_decided_NO 758, F7/current_law_citation 210 |
| savings_residuals | 13407 | 2206 | NONE |
| counterevidence | 12103 | 902 | NONE |
| shared_sources | 24 | 24 | F3/tracker_shared_source 24 |
| opus_media | 638 | 638 | NONE |

Stack: 140 of 2394 decided not-ready orders have every open step reachable by some frame's unit; the rest need steps no frame covers.
- 676 orders: no frame reaches clause_inventory, savings_residuals
- 448 orders: no frame reaches clause_inventory, savings_residuals, opus_media
- 448 orders: no frame reaches clause_inventory, savings_residuals, counterevidence
- 211 orders: no frame reaches clause_inventory, ending_or_current_basis, savings_residuals, counterevidence
- 140 orders: no frame reaches (none)
- 89 orders: no frame reaches clause_inventory, ending_or_current_basis, savings_residuals, opus_media
