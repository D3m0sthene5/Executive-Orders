# POLYA compare (generated; repo_head 23bcc05d74b878cc7b732c321942cb27f1213906)

Pool: 15003 orders, 1411 ready, 13592 not ready (2390 decided, 11202 undecided). Reach is not yield.

| frame | units | orders reachable | % not-ready | Gini | max unit | top10 covers | top100 covers | greedy top10 | reached with <=2 open steps | median open steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| F0_order | 13592 | 13592 | 100.0% | 0.00 | 1 | 0.1% | 0.7% | 0.1% | 208 | 5 |
| F1_ending_instrument | 1728 | 2443 | 18.0% | 0.38 | 199 | 3.4% | 6.8% | 3.4% | 164 | 5 |
| F2_actor_provision_record | 1333 | 926 | 6.8% | 0.40 | 126 | 2.2% | 3.6% | 2.5% | 78 | 4 |
| F3_source_document | 23 | 43 | 0.3% | 0.40 | 10 | 0.2% | 0.3% | 0.2% | 1 | 5 |
| F4_legal_family_template | 1675 | 3177 | 23.4% | 0.66 | 865 | 11.9% | 16.0% | 12.6% | 164 | 4 |
| F5_owner_or_codebook_decision | 6 | 11750 | 86.5% | 0.78 | 11202 | 86.5% | 86.5% | 86.5% | 119 | 5 |
| F6_missing_input_type | 12 | 2390 | 17.6% | 0.50 | 1166 | 17.6% | 17.6% | 17.6% | 207 | 4 |
| F7_aux_current_predicate_table | 1726 | 210 | 1.6% | 0.20 | 13 | 0.4% | 0.8% | 0.5% | 0 | 3 |
| F8_work_backwards_reviewer | 425 | 286 | 2.1% | 0.49 | 142 | 1.6% | 1.8% | 1.7% | 208 | 1 |
| F9_single_blocker_frontier | 13 | 11158 | 82.1% | 0.92 | 10981 | 82.1% | 82.1% | 82.1% | 178 | 5 |

Distinct not-ready orders reached across nonbaseline frames: 13592 (deduplicated union).
Potential is conditional on completing all affected clauses. Realized readiness change is unmeasured. A single blocker category can require several research actions.
Input snapshot SHA-256: cad2eb9c82079e2227eae2b5e2b6f4845df0a1060d6969c0945f8c39fbfdd717

| step | open (not ready) | open (decided, not ready) | views reaching orders with it open |
|---|---:|---:|---|
| provisional_status | 11202 | 0 | F1/NO_hypothesis_for_undecided 1689 |
| original_text | 243 | 22 | F3/claim_kit_source_family 19 |
| clause_inventory | 13389 | 2188 | F4/x1_text_cluster 1589 |
| ending_or_current_basis | 13554 | 2353 | F4/claim_kit_family 1659, F2/actor_provision_record 926, F1/ending_of_decided_NO 754, F7/current_law_citation 210 |
| savings_residuals | 13402 | 2201 | NONE |
| counterevidence | 12103 | 902 | NONE |
| shared_sources | 24 | 24 | F3/tracker_shared_source 24 |
| opus_media | 638 | 638 | NONE |

Stack: 141 of 2390 decided not-ready orders have every open step reachable by some frame's unit; the rest need steps no frame covers.
- 671 orders: no frame reaches clause_inventory, savings_residuals
- 448 orders: no frame reaches clause_inventory, savings_residuals, counterevidence
- 448 orders: no frame reaches clause_inventory, savings_residuals, opus_media
- 211 orders: no frame reaches clause_inventory, ending_or_current_basis, savings_residuals, counterevidence
- 141 orders: no frame reaches (none)
- 89 orders: no frame reaches clause_inventory, ending_or_current_basis, savings_residuals, opus_media
