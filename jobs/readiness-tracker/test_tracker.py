"""Tests for tracker.py on a tiny made-up repo, using the project's real claim gate."""

import copy
import hashlib
import io
import csv
import json
import os
import pathlib
import shutil
import sys
import tempfile
import unittest

import tracker

W_NOTE = tracker.W.NOTE
REAL_ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = {"url": "https://www.govinfo.gov/x.pdf", "sha256": "a" * 64, "page_or_item": "p. 1"}

COMPLETE_NO_CLAIM = {
    "schema": "eo-lifecycle-claim/v1",
    "instrument_id": "EO:2",
    "whole_order_status": "no",
    "original_representation": SRC,
    "operative_clauses": [{
        "scope_id": "s1",
        "original_operative_text": "The board shall report by June 30, 1950.",
        "original_source": SRC,
        "state_at_cutoff": "terminated",
        "first_end": {"date": "1950-06-30", "actor": "board", "mechanism": "own end date", "source": SRC},
        "later_events": [],
    }],
    "whole_order_end": {"date": "1950-06-30", "actor": "board", "mechanism": "own end date", "source": SRC},
    "savings_residuals": {"state": "none_after_bounded_search", "reason": "No savings clause.", "source": SRC},
    "later_source_search": [{"repository": "govinfo", "query_or_scope": "EO 2 citations", "checked_on": "2026-10-17"}],
    "unresolved_material_gaps": [],
    "research_rationale": "The order's only clause ended by its own terms on June 30, 1950.",
}


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        r = self.root
        shutil.copytree(REAL_ROOT / "research/stage19/code", r / "research/stage19/code",
                        ignore=shutil.ignore_patterns("test_*", "__pycache__"))
        write_csv(r / tracker.P["universe"], [{"id": f"EO:{n}", "included_in_bibliography": "1"} for n in (1, 2, 3, 4)])
        write_csv(r / tracker.P["decided"], [
            {"instrument_id": "EO:1", "provisional_substantive_status": "yes", "decision_origin": "inherited_legacy_v2"},
            {"instrument_id": "EO:2", "provisional_substantive_status": "no", "decision_origin": "inherited_legacy_v2"},
            {"instrument_id": "EO:3", "provisional_substantive_status": "no", "decision_origin": "opus_checkpoint2"},
        ])
        write_csv(r / tracker.P["causal"], [
            {"instrument_id": "EO:1", "locally_preserved_primary_representation": "0", "quarantined_relationship_count": "0"},
            {"instrument_id": "EO:2", "locally_preserved_primary_representation": "1", "quarantined_relationship_count": "0"},
            {"instrument_id": "EO:3", "locally_preserved_primary_representation": "0", "quarantined_relationship_count": "2"},
        ])
        write_csv(r / tracker.P["crosswalk"], [
            {"instrument_id": "EO:1", "selected_literal_URL": "https://www.govinfo.gov/eo1.pdf"},
            {"instrument_id": "EO:3", "selected_literal_URL": ""},
        ])
        write_csv(r / tracker.P["custody"], [{"instrument_id": "EO:9", "custody_state": "not_attempted"}])
        write_csv(r / tracker.P["shared"], [
            {"authority": "STAT::1 Stat. 1", "cited_in": "EO:1", "source_already_retrieved": "no"},
            {"authority": "STAT::1 Stat. 1", "cited_in": "EO:3", "source_already_retrieved": "no"},
            {"authority": "STAT::2 Stat. 2", "cited_in": "EO:3", "source_already_retrieved": "no"},
        ])
        write_csv(r / tracker.P["statute"], [{"source_key": "STAT::2 Stat. 2", "instrument_id": "EO:3", "acquired_pdf_bytes": "yes"}])
        write_csv(r / tracker.P["media"], [{"association_grade": "no_case_specific_evidence", "example_case_ids": "EO:3"}])
        (r / "research/readiness/claims").mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.root)

    def run_tracker(self, claims=(), exhausted=(), checked="all", files=None):
        """checked: "all" = claim-checker passed every step of every claim;
        None = claim-checker has not run; a dict {step: bool} applies to every claim."""
        r = self.root
        with open(r / "research/readiness/claims/test.jsonl", "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(c) + "\n" for c in claims)
        with open(r / tracker.P["exhausted"], "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(e) + "\n" for e in exhausted)
        if checked is not None:
            sys.path.insert(0, str(r / "research/stage19/code"))
            import claim_gate  # the project's real gate (copied into the fixture)
            steps = checked if isinstance(checked, dict) else {}
            by = {c["instrument_id"]: {"claim_sha256": claim_gate.claim_sha(c),
                                       "steps_checker_passed": {s: steps.get(s, checked == "all") for s in tracker.STEP_NAMES}}
                  for c in claims}
            self.write(tracker.J["checker"], json.dumps({"by_instrument": by}))
        for path, text in (files or {}).items():
            self.write(path, text)
        orders, problems = tracker.build(str(r))
        return {o["instrument_id"]: o for o in orders}, tracker.summarise(orders, problems)

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_without_claims_nothing_is_ready_and_blockers_are_specific(self):
        orders, s = self.run_tracker()
        self.assertEqual(s["ready_for_human_review"], 0)
        self.assertEqual(s["orders_with_provisional_status"], 3)
        self.assertIn("OFFICIAL_URL_KNOWN_NOT_DOWNLOADED", orders["EO:1"]["blockers"])
        self.assertIn("NO_OFFICIAL_SOURCE_LOCATED", orders["EO:3"]["blockers"])
        self.assertEqual(orders["EO:2"]["step_original_text"], "done")
        self.assertIn("CURRENT_BASIS_UNPROVED", orders["EO:1"]["blockers"])
        self.assertIn("QUARANTINED_RELATIONSHIP_CONFLICT", orders["EO:3"]["blockers"])
        self.assertEqual(orders["EO:3"]["step_opus_media"], "open")
        self.assertEqual(orders["EO:1"]["step_opus_media"], "n/a")
        self.assertEqual(orders["EO:4"]["blockers"], "NO_PROVISIONAL_STATUS|NO_OFFICIAL_SOURCE_LOCATED")
        self.assertEqual(s["decided_orders_blocked_by"]["FIRST_END_UNPROVED"], 2)

    def test_two_denominators_numbered_unchanged_unnumbered_read_from_domesday(self):
        orders, s = self.run_tracker()
        before = {k: s[k] for k in ("orders_total", "ready_for_human_review", "orders_with_provisional_status")}
        # Absent domesday output: fields exist and say so; the numbered count is the existing universe.
        f = tracker.unnumbered_fields(str(self.root), s["orders_total"])
        self.assertEqual(f, {"numbered_series_orders": 4, "unnumbered_series_observed": None,
                             "unnumbered_series_estimate_95": None})
        out = self.root / "_out"
        tracker.write_outputs(str(out), list(orders.values()), {**s, **f}, {})
        md = (out / "TRACKER.md").read_text(encoding="utf-8")
        self.assertIn("**Numbered series: ready for human review 0 of 4 orders (0.0%)**", md)
        self.assertIn("not measured yet", md)
        # Present: observed count and the interval are carried; the proportion is still on the numbered universe.
        self.write(tracker.UNNUMBERED_SUMMARY, json.dumps({"unnumbered_series_observed": 2334,
                                                           "unnumbered_series_estimate_95": [4101, 5095]}))
        f = tracker.unnumbered_fields(str(self.root), s["orders_total"])
        self.assertEqual((f["numbered_series_orders"], f["unnumbered_series_observed"], f["unnumbered_series_estimate_95"]),
                         (4, 2334, [4101, 5095]))
        tracker.write_outputs(str(out), list(orders.values()), {**s, **f}, {})
        md = (out / "TRACKER.md").read_text(encoding="utf-8")
        self.assertIn("2,334 identities observed, a lower bound; estimated total 4,101 to 5,095 (95% interval)", md)
        self.assertIn("0 of 4 orders", md)
        summary = json.loads((out / "SUMMARY.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["numbered_series_orders"], summary["orders_total"])
        self.assertEqual({k: s[k] for k in before}, before)
        # A malformed file is ignored, never a crash or a changed count.
        self.write(tracker.UNNUMBERED_SUMMARY, "not json")
        self.assertIsNone(tracker.unnumbered_fields(str(self.root), 4)["unnumbered_series_observed"])

    def test_shared_sources_group_into_one_unlock_and_retrieved_statutes_count(self):
        orders, s = self.run_tracker()
        unlock = {u["blocker"]: u["orders_unblocked"] for u in s["shared_unlocks"]}
        self.assertEqual(unlock["SHARED_SOURCE_NOT_RETRIEVED:STAT::1 Stat. 1"], 2)
        self.assertNotIn("SHARED_SOURCE_NOT_RETRIEVED:STAT::2 Stat. 2", unlock)
        self.assertEqual(orders["EO:2"]["step_shared_sources"], "n/a")

    def test_complete_claim_makes_an_order_ready(self):
        orders, s = self.run_tracker([COMPLETE_NO_CLAIM])
        self.assertEqual(orders["EO:2"]["ready_for_human_review"], "yes", orders["EO:2"])
        self.assertEqual(orders["EO:2"]["ready_tier"], "complete_claim")
        self.assertEqual(s["ready_for_human_review"], 1)

    def test_partial_claim_lights_up_only_the_steps_it_satisfies(self):
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        del claim["savings_residuals"]
        orders, _ = self.run_tracker([claim])
        o = orders["EO:2"]
        self.assertEqual(o["step_clause_inventory"], "done")
        self.assertEqual(o["step_ending_or_current_basis"], "done")
        self.assertEqual(o["step_savings_residuals"], "open")
        self.assertIn("CLAIM_INCOMPLETE:savings_residuals", o["blockers"])
        self.assertEqual(o["ready_for_human_review"], "no")

    def test_exhausted_step_counts_as_machine_finished(self):
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        del claim["savings_residuals"]
        claim["unresolved_material_gaps"] = ["savings: no later source found"]
        record = {"instrument_id": "EO:2", "step": "savings_residuals", "searched": ["govinfo: EO 2"],
                  "recorded_by": "Opus", "recorded_on": "2026-10-17"}
        orders, s = self.run_tracker([claim], [record])
        self.assertEqual(orders["EO:2"]["ready_tier"], "machine_exhausted")
        self.assertEqual(s["ready_by_tier"], {"machine_exhausted": 1})

    def test_claim_steps_need_claim_checker(self):
        orders, _ = self.run_tracker([COMPLETE_NO_CLAIM], checked=None)
        self.assertEqual(orders["EO:2"]["step_clause_inventory"], "open")
        self.assertIn("CLAIM_NOT_YET_CHECKED", orders["EO:2"]["blockers"])
        self.assertEqual(orders["EO:2"]["ready_for_human_review"], "no")

    def test_claim_checker_failure_and_stale_check_keep_steps_open(self):
        orders, _ = self.run_tracker([COMPLETE_NO_CLAIM], checked={"savings_residuals": False, **{
            s: True for s in ("original_text", "clause_inventory", "ending_or_current_basis", "counterevidence")}})
        self.assertEqual(orders["EO:2"]["step_savings_residuals"], "open")
        self.assertIn("CLAIM_CHECK_FAILED:savings_residuals", orders["EO:2"]["blockers"])
        self.assertEqual(orders["EO:2"]["step_clause_inventory"], "done")
        # A claim edited after the last check (different sha) does not count.
        edited = copy.deepcopy(COMPLETE_NO_CLAIM)
        edited["research_rationale"] += " Edited after the check."
        self.write(tracker.J["checker"], json.dumps({"by_instrument": {"EO:2": {
            "claim_sha256": "0" * 64, "steps_checker_passed": {s: True for s in tracker.STEP_NAMES}}}}))
        with open(self.root / "research/readiness/claims/test.jsonl", "w", encoding="utf-8") as fh:
            fh.write(json.dumps(edited) + "\n")
        orders = {o["instrument_id"]: o for o in tracker.build(str(self.root))[0]}
        self.assertIn("CLAIM_NOT_YET_CHECKED", orders["EO:2"]["blockers"])

    def test_fr_originals_high_confidence_counts_and_low_needs_page_check(self):
        frag = lambda i, check: json.dumps({"instrument_id": i, "kind": "original_representation",
                                            "data": {"url": "https://www.govinfo.gov/x.pdf", "needs_page_check": check}})
        orders, s = self.run_tracker(files={tracker.J["fr_fragments"][1]: frag("EO:1", False) + "\n" + frag("EO:3", True) + "\n"})
        self.assertEqual(orders["EO:1"]["step_original_text"], "done")
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertIn("ORIGINAL_FOUND_NEEDS_PAGE_CHECK", orders["EO:3"]["blockers"])
        self.assertNotIn("NO_OFFICIAL_SOURCE_LOCATED", orders["EO:3"]["blockers"])

    def test_official_compilation_counts_like_fr_originals(self):
        def frag(i, check, conf):
            return json.dumps({"instrument_id": i, "kind": "original_representation", "produced_by": "ofr-compilations",
                               "data": {"url": "https://hdl.handle.net/2027/uc1.c025504761", "sha256": "e" * 64,
                                        "page_or_item": "printed page 1", "location_confidence": conf,
                                        "needs_page_check": check}})
        files = {tracker.J["official_compilation_fragments"][0]: frag("EO:1", False, "high") + "\n"
                 + frag("EO:3", True, "medium") + "\n",
                 # a second printing of EO:3 in another volume, also flagged: still not counted
                 tracker.J["official_compilation_fragments"][2]: frag("EO:3", True, "medium") + "\n"}
        orders, s = self.run_tracker(files=files)
        self.assertEqual(orders["EO:1"]["step_original_text"], "done")
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertIn("ORIGINAL_FOUND_NEEDS_PAGE_CHECK", orders["EO:3"]["blockers"])
        self.assertNotIn("NO_OFFICIAL_SOURCE_LOCATED", orders["EO:3"]["blockers"])
        used = tracker.build.job_outputs_used
        self.assertEqual(used["ofr-compilations"], 2)
        self.assertEqual(used["indian-reservations-1912"], 1)
        self.assertIsNone(used["isthmian-canal-1911"])  # that job has not run in this fixture

    def test_official_compilation_without_needs_page_check_flag_does_not_count(self):
        # The fr-originals rule: only needs_page_check exactly False counts; a missing flag is not a pass.
        rec = json.dumps({"instrument_id": "EO:3", "kind": "original_representation",
                          "data": {"url": "https://hdl.handle.net/2027/x", "location_confidence": "high"}})
        orders, _ = self.run_tracker(files={tracker.J["official_compilation_fragments"][1]: rec + "\n"})
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertIn("ORIGINAL_FOUND_NEEDS_PAGE_CHECK", orders["EO:3"]["blockers"])

    def test_checked_proquest_replica_credits_the_text_step_with_a_flag(self):
        # Photius P4 (2026-11-06): a replica a worker read and found to be the order counts for the text step; the row
        # carries REPLICA_CHECKED_PROQUEST_BYTES; an unchecked or failed replica stays a lead.
        def frag(i, check, grade):
            return json.dumps({"instrument_id": i, "kind": "original_representation", "produced_by": "photius-replica-check",
                               "grade": grade, "acceptable_as_original": False,
                               "data": {"url": "https://congressional.proquest.com/x", "sha256": "a" * 64,
                                        "page_or_item": "ProQuest replica", "needs_page_check": check, "grade": grade}})
        pq = json.dumps({"instrument_id": "EO:3", "kind": "original_representation", "produced_by": "pinakes-proquest-ingest",
                         "data": {"url": "https://congressional.proquest.com/x", "needs_page_check": True}})
        nl = chr(10)
        files = {tracker.J["checked_replica_fragments"][0]: frag("EO:1", False, "archival_replica_checked") + nl
                 + frag("EO:3", True, "archival_replica_check_failed_or_pending") + nl,
                 tracker.J["archival_replica_fragments"][0]: pq + nl}
        orders, s = self.run_tracker(files=files)
        self.assertEqual(orders["EO:1"]["step_original_text"], "done")
        self.assertEqual(orders["EO:1"]["informational_flags"], "REPLICA_CHECKED_PROQUEST_BYTES")
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertIn("ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK", orders["EO:3"]["blockers"])
        self.assertEqual(s["text_step_from_checked_replica"], 1)
        # an official printing outranks the replica credit: no flag when the step was already satisfied
        fr = json.dumps({"instrument_id": "EO:1", "kind": "original_representation",
                         "data": {"url": "https://www.govinfo.gov/x.pdf", "needs_page_check": False}})
        orders, s = self.run_tracker(files={**files, tracker.J["fr_fragments"][1]: fr + nl})
        self.assertEqual(orders["EO:1"]["informational_flags"], "")
        self.assertEqual(s["text_step_from_checked_replica"], 0)

    def test_richardson_transcription_is_a_lead_never_the_original(self):
        rec = json.dumps({"instrument_id": "EO:3", "kind": "original_representation", "produced_by": "richardson-volumes",
                          "data": {"url": "https://hdl.handle.net/2027/ufl.31262091102953", "sha256": "f" * 64,
                                   "page_or_item": "Richardson vol. VI, printed page 1", "location_confidence": "high",
                                   "needs_page_check": False,
                                   "source_kind": "printed compilation, not the signed original"}})
        files = {tracker.J["compiled_transcription_fragments"][0]: rec + "\n"}
        orders, s = self.run_tracker(files=files)
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertIn("NO_OFFICIAL_SOURCE_LOCATED", orders["EO:3"]["blockers"])
        self.assertIn("ONLY_COMPILED_TRANSCRIPTION_FOUND", orders["EO:3"]["blockers"])
        self.assertEqual(s["decided_orders_blocked_by"]["ONLY_COMPILED_TRANSCRIPTION_FOUND"], 1)
        # Once an official original counts, the transcription lead is no longer reported.
        fr = json.dumps({"instrument_id": "EO:3", "kind": "original_representation",
                         "data": {"url": "https://www.govinfo.gov/x.pdf", "needs_page_check": False}})
        orders, _ = self.run_tracker(files={**files, tracker.J["fr_fragments"][1]: fr + "\n"})
        self.assertEqual(orders["EO:3"]["step_original_text"], "done")
        self.assertNotIn("ONLY_COMPILED_TRANSCRIPTION_FOUND", orders["EO:3"]["blockers"])

    def test_proquest_replica_scan_is_a_lead_that_needs_a_page_check(self):
        rec = json.dumps({"instrument_id": "EO:3", "kind": "original_representation", "produced_by": "pinakes-proquest-ingest",
                          "acceptable_as_original": False, "grade": "archival_replica_scan_pending_codebook",
                          "data": {"url": "https://congressional.proquest.com/congressional/docview/t67.d72.1865-eo-3",
                                   "sha256": "a" * 64, "needs_page_check": True, "text_source": "ocr"}})
        files = {tracker.J["archival_replica_fragments"][0]: rec + "\n"}
        orders, s = self.run_tracker(files=files)
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertIn("ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK", orders["EO:3"]["blockers"])
        self.assertEqual(s["decided_orders_blocked_by"]["ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK"], 1)
        self.assertTrue(any(u["blocker"] == "ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK" and u["kind"] == "agent_check"
                            for u in s["shared_unlocks"]))
        # even a record claiming original-like flags stays a lead
        rec2 = json.dumps({"instrument_id": "EO:3", "kind": "original_representation", "produced_by": "pinakes-proquest-ingest",
                           "data": {"needs_page_check": False, "location_confidence": "high", "acceptable_as_original": True}})
        orders, _ = self.run_tracker(files={tracker.J["archival_replica_fragments"][0]: rec2 + "\n"})
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        # once an official original counts, the replica lead is no longer reported
        fr = json.dumps({"instrument_id": "EO:3", "kind": "original_representation",
                         "data": {"url": "https://www.govinfo.gov/x.pdf", "needs_page_check": False}})
        orders, _ = self.run_tracker(files={**files, tracker.J["fr_fragments"][1]: fr + "\n"})
        self.assertEqual(orders["EO:3"]["step_original_text"], "done")
        self.assertNotIn("ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK", orders["EO:3"]["blockers"])

    def test_new_acquisition_feeds_remain_leads_even_with_original_like_flags(self):
        for path in tracker.J["compiled_transcription_fragments"][3:]:
            with self.subTest(path=path):
                rec = json.dumps({'instrument_id':'EO:3', 'kind':'original_representation',
                                  'data':{'needs_page_check':False, 'location_confidence':'high'}})
                orders, _ = self.run_tracker(files={path:rec+'\n'})
                self.assertEqual(orders['EO:3']['step_original_text'],'open')
                self.assertIn('ONLY_COMPILED_TRANSCRIPTION_FOUND',orders['EO:3']['blockers'])

    def test_csc_report_is_a_consumed_lead_never_original_custody(self):
        path = "jobs/csc-annual-reports/output/FRAGMENTS.jsonl"
        self.assertIn(path, tracker.J["compiled_transcription_fragments"])
        record = {"instrument_id": "EO:3", "kind": "original_representation",
                  "produced_by": "csc-annual-reports", "grade": "compiled_transcription_lead",
                  "data": {"needs_page_check": False, "location_confidence": "high"}}
        orders, _ = self.run_tracker(files={path: json.dumps(record) + "\n"})
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertEqual(orders["EO:3"]["ready_for_human_review"], "no")
        self.assertIn("ONLY_COMPILED_TRANSCRIPTION_FOUND", orders["EO:3"]["blockers"])
        self.assertEqual(tracker.build.job_outputs_used[
            "csc-annual-reports (lead only, never counted as the original)"], 1)

    def test_app_transcription_live_and_archive_is_a_lead_never_the_original(self):
        # APP pages, read live or from a web-archive capture, are the same lead-only class as Richardson,
        # even when the record carries needs_page_check=False or a high location confidence.
        def rec(iid, lane):
            return json.dumps({"instrument_id": iid, "kind": "original_representation",
                               "produced_by": "app-executive-orders", "grade": "mirror_transcription",
                               "representation_type": "secondary_compilation_transcription",
                               "acceptable_as_original": False,
                               "data": {"url": "https://www.presidency.ucsb.edu/documents/x", "sha256": "e" * 64,
                                        "route": lane, "needs_page_check": False, "location_confidence": "high",
                                        "acceptable_as_original": False}})
        live, mirror = tracker.J["compiled_transcription_fragments"][1:3]
        files = {live: rec("EO:1", "live") + "\n" + rec("EO:3", "live") + "\n",
                 mirror: rec("EO:3", "archive/common-crawl/american-presidency-project") + "\n"}
        orders, s = self.run_tracker(files=files)
        for i in ("EO:1", "EO:3"):
            self.assertEqual(orders[i]["step_original_text"], "open")
            self.assertIn("ONLY_COMPILED_TRANSCRIPTION_FOUND", orders[i]["blockers"])
        # Both lanes of one job are reported once, as distinct orders.
        self.assertEqual(tracker.build.job_outputs_used[
            "app-executive-orders (lead only, never counted as the original)"], 2)
        unlock = {u["blocker"]: u["orders_unblocked"] for u in s["shared_unlocks"]}
        self.assertEqual(unlock["ONLY_COMPILED_TRANSCRIPTION_FOUND"], 2)
        self.assertEqual(s["step_done_among_decided"]["original_text"]["done"],
                         self.run_tracker()[1]["step_done_among_decided"]["original_text"]["done"])

    def test_source_ladder_retrieval_clears_a_shared_source(self):
        rec = json.dumps({"wanted_id": "STAT::1 Stat. 1", "sha256": "b" * 64, "instrument_ids": ["EO:1", "EO:3"]})
        orders, s = self.run_tracker(files={tracker.J["ladder_sources"][0]: rec + "\n"})
        self.assertEqual(orders["EO:1"]["step_shared_sources"], "done")
        self.assertEqual(orders["EO:3"]["step_shared_sources"], "done")
        self.assertFalse(any(u["blocker"].startswith("SHARED_SOURCE") for u in s["shared_unlocks"]))

    def test_opus_media_uses_opus_media_match_status_when_present(self):
        header = "instrument_id,in_accepted_844,media_status,all_cited_media_resolved,media_gap\n"
        orders, s = self.run_tracker(files={tracker.J["opus_status"]: header + "EO:3,yes,no_member_signal,no,cited_files_not_packaged\n"})
        self.assertEqual(orders["EO:3"]["step_opus_media"], "open")
        self.assertIn("OPUS_MEDIA_REFETCH_NEEDED", orders["EO:3"]["blockers"])
        self.assertNotIn("OPUS_MEDIA_NOT_MATCHED_TO_ORDER", orders["EO:3"]["blockers"])
        orders, _ = self.run_tracker(files={tracker.J["opus_status"]: header + "EO:3,yes,unique_supported,yes,\n"})
        self.assertEqual(orders["EO:3"]["step_opus_media"], "done")

    def test_opus_media_resolved_by_byte_identical_refetch(self):
        header = "instrument_id,in_accepted_844,media_status,all_cited_media_resolved,ambiguous_members,media_gap\n"
        status = header + "EO:3,yes,no_member_signal,no,0,cited_files_not_packaged\n"
        refetch = json.dumps({"url": "https://www.govinfo.gov/a.pdf", "instrument_ids": ["EO:3"], "expected_sha256": "c" * 64})
        good = json.dumps({"wanted_id": "opus-refetch:" + "c" * 64, "sha256": "c" * 64,
                           "expected_sha256": "c" * 64, "matches_expected_sha256": True})
        bad = json.dumps({"wanted_id": "opus-refetch:" + "c" * 64, "sha256": "d" * 64,
                          "expected_sha256": "c" * 64, "matches_expected_sha256": False})
        files = {tracker.J["opus_status"]: status, tracker.J["opus_refetch"]: refetch + "\n"}
        orders, _ = self.run_tracker(files={**files, tracker.J["ladder_sources"][0]: good + "\n"})
        self.assertEqual(orders["EO:3"]["step_opus_media"], "done")
        orders, _ = self.run_tracker(files={**files, tracker.J["ladder_sources"][0]: bad + "\n"})
        self.assertEqual(orders["EO:3"]["step_opus_media"], "open")
        self.assertIn("OPUS_MEDIA_REFETCH_NEEDED", orders["EO:3"]["blockers"])

    def empty_media_files(self, claim=None, status_changes=None, check_changes=None):
        claim = claim or COMPLETE_NO_CLAIM
        rows = list(csv.DictReader((self.root / tracker.P["decided"]).open()))
        for row in rows:
            if row["instrument_id"] == "EO:2":
                row["decision_origin"] = "opus_complete_addition"
        write_csv(self.root / tracker.P["decided"], rows)
        status = {"instrument_id": "EO:2", "media_status": "no_member_signal",
                  "all_cited_media_resolved": "no", "media_gap": "none_cited",
                  **{k: "0" for k in tracker.OPUS_EMPTY_COUNTS}}
        for k, v in (status_changes or {}).items():
            if v is None:
                status.pop(k, None)
            else:
                status[k] = v
        text = io.StringIO()
        writer = csv.DictWriter(text, fieldnames=list(status))
        writer.writeheader(); writer.writerow(status)
        sys.path.insert(0, str(self.root / "research/stage19/code"))
        import claim_gate
        checked = {"claim_sha256": claim_gate.claim_sha(claim), "gate_passed": True,
                   "all_checks_passed": True, "mechanical_result": "pass",
                   "steps_checker_passed": {k: True for k in tracker.CLAIM_EVIDENCE_STEPS}}
        checked.update(check_changes or {})
        return {tracker.J["opus_status"]: text.getvalue(),
                tracker.J["checker"]: json.dumps({"by_instrument": {"EO:2": checked}})}

    def assert_media_gate_remains(self, order):
        self.assertEqual(order["step_opus_media"], "open")
        self.assertEqual(order["opus_media_applicability_note"], "")
        self.assertEqual(order["ready_for_human_review"], "no")

    def test_empty_opus_matching_set_is_disclosed_na_after_independent_claim_checks(self):
        files = self.empty_media_files()
        orders, summary = self.run_tracker([COMPLETE_NO_CLAIM], files=files)
        order = orders["EO:2"]
        self.assertEqual(order["step_opus_media"], "n/a")
        self.assertEqual(order["ready_for_human_review"], "yes")
        self.assertEqual(order["steps_applicable"], 6)
        self.assertEqual(order["exhausted_steps"], "")
        self.assertIn("No media matched or search exhausted", order["opus_media_applicability_note"])
        self.assertEqual(summary["opus_media_not_applicable"], ["EO:2"])
        self.assertNotIn("OPUS_MEDIA_NONE_CITED", order["blockers"])

    def test_empty_media_rule_requires_every_explicit_zero_count(self):
        for key in tracker.OPUS_EMPTY_COUNTS:
            for value in (None, "", "unknown", "-1", "0.0", "1"):
                with self.subTest(key=key, value=value):
                    files = self.empty_media_files(status_changes={key: value})
                    orders, _ = self.run_tracker([COMPLETE_NO_CLAIM], files=files)
                    self.assert_media_gate_remains(orders["EO:2"])

    def test_empty_media_rule_never_exempts_cited_missing_or_ambiguous_media(self):
        for changes in ({"media_gap": "cited_files_not_packaged"},
                        {"media_gap": "originals_not_in_companion"},
                        {"media_status": "ambiguous_only"}, {"ambiguous_members": "1"}):
            with self.subTest(changes=changes):
                files = self.empty_media_files(status_changes=changes)
                orders, _ = self.run_tracker([COMPLETE_NO_CLAIM], files=files)
                self.assert_media_gate_remains(orders["EO:2"])
        files = self.empty_media_files()
        files[tracker.J["opus_refetch"]] = json.dumps({"instrument_ids": ["EO:2"],
            "url": "https://www.govinfo.gov/missing.pdf", "expected_sha256": "b" * 64}) + "\n"
        orders, _ = self.run_tracker([COMPLETE_NO_CLAIM], files=files)
        self.assert_media_gate_remains(orders["EO:2"])

    def test_empty_media_rule_rejects_current_claim_opus_media_dependencies(self):
        for pointer in ("opus_stage11_evidence_originals:original.pdf",
                        "opus_stage11_manifest:original.pdf",
                        "jobs/opus-media-match/output/text/source.txt",
                        "releases/opus_stage11_complete/evidence/image.png"):
            with self.subTest(pointer=pointer):
                claim = copy.deepcopy(COMPLETE_NO_CLAIM)
                claim["original_representation"]["archival_id"] = pointer
                files = self.empty_media_files(claim)
                orders, _ = self.run_tracker([claim], files=files)
                self.assert_media_gate_remains(orders["EO:2"])

    def test_empty_media_rule_rejects_structured_opus_dependencies_without_path_markers(self):
        for changes in ({"opus_media": {"source": SRC}},
                        {"original_representation": {**SRC, "source_type": "opus_media"}},
                        {"original_representation": {**SRC, "source_type": "opus_stage11_manifest"}}):
            with self.subTest(changes=changes):
                claim = {**copy.deepcopy(COMPLETE_NO_CLAIM), **changes}
                orders, _ = self.run_tracker([claim], files=self.empty_media_files(claim))
                self.assert_media_gate_remains(orders["EO:2"])

    def test_empty_media_rule_requires_fresh_complete_checker_receipt(self):
        changes = [{"claim_sha256": "0" * 64}, {"gate_passed": False},
                   {"all_checks_passed": False}, {"mechanical_result": "unverified"}]
        changes += [{"steps_checker_passed": {s: s != missing for s in tracker.CLAIM_EVIDENCE_STEPS}}
                    for missing in tracker.CLAIM_EVIDENCE_STEPS]
        for change in changes:
            with self.subTest(change=change):
                orders, _ = self.run_tracker([COMPLETE_NO_CLAIM], files=self.empty_media_files(check_changes=change))
                self.assert_media_gate_remains(orders["EO:2"])
        files = self.empty_media_files()
        files[tracker.J["checker"]] = json.dumps({"by_instrument": {}})
        orders, _ = self.run_tracker([COMPLETE_NO_CLAIM], files=files)
        self.assert_media_gate_remains(orders["EO:2"])

    def test_empty_media_rule_keeps_incomplete_and_policy_invalid_claims_blocked(self):
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        claim["unresolved_material_gaps"] = ["Actual delivery date unresolved"]
        orders, _ = self.run_tracker([claim], files=self.empty_media_files(claim))
        self.assert_media_gate_remains(orders["EO:2"])
        claim = self.working_claim()
        del claim["working_text"]
        orders, _ = self.run_tracker([claim], files=self.empty_media_files(claim))
        self.assert_media_gate_remains(orders["EO:2"])
        self.assertIn("WORKING_TEXT_REVIEW_OR_DISCLOSURE_REQUIRED", orders["EO:2"]["blockers"])

    def test_empty_media_rule_preserves_exact_source_audit_hold(self):
        files = self.empty_media_files()
        import claim_gate
        raw = b"Independent audit: unresolved earlier cessation."
        hold = {"schema": "eo-source-audit-hold/v1", "instrument_id": "EO:2", "state": "unresolved",
                "claim_sha256": claim_gate.claim_sha(COMPLETE_NO_CLAIM), "reason": "earlier end unresolved",
                "review_path": "research/audit.txt", "review_sha256": hashlib.sha256(raw).hexdigest()}
        files.update({"research/audit.txt": raw.decode(),
                      "research/readiness/SOURCE_AUDIT_HOLDS.jsonl": json.dumps(hold) + "\n"})
        orders, _ = self.run_tracker([COMPLETE_NO_CLAIM], files=files)
        self.assert_media_gate_remains(orders["EO:2"])
        self.assertIn("OPEN_SOURCE_AUDIT", orders["EO:2"]["blockers"])
        self.assertEqual(orders["EO:2"]["step_counterevidence"], "open")

    def search_files(self, sample=False):
        le = {"catalog_complete": True, "job_limit": None, "text_documents_scanned": 7619}
        cl = {"sample_mode": sample, "job_limit": None}
        return {
            tracker.J["le_summary"]: json.dumps(le), tracker.J["cl_summary"]: json.dumps(cl),
            tracker.J["le_status"]: json.dumps({"finished_utc": "2026-10-18T00:04:25Z"}),
            tracker.J["cl_status"]: json.dumps({"finished_utc": "2026-10-17T20:28:32Z"}),
            tracker.J["le_catalog"]: "id,post_cutoff\nEO:2,\nEO:3,\nEO:4,\n",
            tracker.J["le_conflicts"]: "instrument_id,lead\n",
            tracker.J["cl_conflicts"]: "instrument_id,signal\nEO:3,1_printed_as_current_text_in_usc\n",
        }

    def test_machine_search_counts_when_complete_and_clean(self):
        orders, s = self.run_tracker(files=self.search_files())
        self.assertEqual(orders["EO:2"]["step_counterevidence"], "done")
        self.assertIn("MACHINE_SEARCH_FOUND_CONTRARY_LEAD:current-law", orders["EO:3"]["blockers"])
        self.assertEqual(orders["EO:3"]["step_counterevidence"], "open")
        self.assertIn("NO_OFR_CATALOG_ENTRY_SEARCH_INCOMPLETE", orders["EO:1"]["blockers"])  # not in the catalog
        recs = tracker.build.machine_search
        self.assertEqual(list(recs), ["EO:2"])
        self.assertEqual(recs["EO:2"][2]["checked_on"], "2026-10-17")
        sys.path.insert(0, str(self.root / "research/stage19/code"))
        import claim_gate  # the record must satisfy the claim gate's bounded_later_search shape
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        claim["later_source_search"] = recs["EO:2"]
        self.assertNotIn("bounded_later_search", claim_gate.validate_claim(claim, expected_status="no"))

    def ofr_row(self, i, **kw):
        row = {"instrument_id": i, "outcome": "searched_complete_no_entry", "catalog_lowest_number": "7532",
               "coverage_quote": "The tables list status from January 8, 1937 - January 19, 2017.",
               "page_sha256": "b" * 64 + ";" + "c" * 64}
        row.update(kw)
        return row

    def ofr_files(self, rows):
        out = io.StringIO()
        w = csv.DictWriter(out, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
        return {tracker.J["ofr_search_records"]: out.getvalue()}

    def test_ofr_scope_in_scope_order_unchanged(self):
        base, _ = self.run_tracker(files=self.search_files())
        files = self.search_files()
        files.update(self.ofr_files([self.ofr_row("EO:2")]))
        orders, _ = self.run_tracker(files=files)
        self.assertEqual(orders["EO:2"]["blockers"], base["EO:2"]["blockers"])
        self.assertEqual(orders["EO:2"]["step_counterevidence"], "done")
        self.assertFalse(tracker.ofr_scope_proves_out_of_scope("EO:7532", self.ofr_row("EO:7532")))

    def test_ofr_scope_a_and_b_clears_in_the_decision_rule(self):
        row = self.ofr_row("EO:1")
        self.assertEqual(tracker.ofr_scope_decision("EO:1", row, True), (True, None))

    def test_ofr_scope_a_only_does_not_clear_and_says_which_search_is_missing(self):
        self.assertEqual(tracker.ofr_scope_decision("EO:1", self.ofr_row("EO:1"), False),
                         (False, tracker.OFR_SCOPE_BLOCKER))
        files = self.search_files()
        files.update(self.ofr_files([self.ofr_row("EO:1")]))
        orders, _ = self.run_tracker(files=files)
        self.assertEqual(orders["EO:1"]["step_counterevidence"], "open")
        self.assertIn(tracker.OFR_SCOPE_BLOCKER, orders["EO:1"]["blockers"])
        # a record without the coverage quote or page hashes proves nothing
        for bad in ({"coverage_quote": ""}, {"page_sha256": "xyz"}, {"page_sha256": ""}, {"catalog_lowest_number": "7"}):
            self.assertEqual(tracker.ofr_scope_decision("EO:1", self.ofr_row("EO:1", **bad), True), (False, None))

    def test_ofr_scope_missing_records_file_changes_nothing(self):
        orders, _ = self.run_tracker(files=self.search_files())
        self.assertIn("NO_OFR_CATALOG_ENTRY_SEARCH_INCOMPLETE", orders["EO:1"]["blockers"])
        self.assertNotIn("OUT_OF_SCOPE", orders["EO:1"]["blockers"])
        self.assertEqual(tracker.load_ofr_scope_records(str(self.root)), {})

    def test_machine_search_never_counts_from_a_sample_run(self):
        orders, s = self.run_tracker(files=self.search_files(sample=True))
        self.assertEqual(orders["EO:2"]["step_counterevidence"], "open")
        self.assertTrue(any("incomplete" in p for p in s["input_problems"]))

    def test_claim_with_no_clauses_lights_no_claim_step(self):
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        claim["operative_clauses"] = []
        orders, _ = self.run_tracker([claim])
        o = orders["EO:2"]
        for step in ("clause_inventory", "ending_or_current_basis", "savings_residuals", "counterevidence"):
            self.assertEqual(o[f"step_{step}"], "open", step)

    def test_status_mismatch_keeps_the_ending_step_open(self):
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        claim["instrument_id"] = "EO:1"  # EO:1 is provisionally YES
        orders, _ = self.run_tracker([claim])
        self.assertEqual(orders["EO:1"]["step_ending_or_current_basis"], "open")
        self.assertEqual(orders["EO:1"]["ready_for_human_review"], "no")
        # R5 (2026-11-06): the disagreement is a contest, recorded as a blocker, not a gate failure.
        self.assertEqual(orders["EO:1"]["status_contested"], "yes")
        self.assertIn("STATUS_CONTESTED", orders["EO:1"]["blockers"])
        self.assertNotIn("whole_order_status_mismatch", orders["EO:1"]["claim_record_errors"])

    # ---- schema v2 (owner ruling R2) and contests (R5), Justinian 2026-11-06
    def v2_claim(self, kind="exact", cause="under_original_terms", disposition=None):
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        claim["schema"] = "eo-lifecycle-claim/v2"
        end = {"date_kind": kind, "first_cause": cause, "actor": "board", "mechanism": "expiration_by_own_terms",
               "mechanism_note": "reported by its own deadline", "source": SRC}
        if kind == "interval":
            end.update(earliest="1950-06-01", latest="1950-06-30")
        else:
            end["date"] = "1950-06-30"
        claim["operative_clauses"][0]["first_end"] = dict(end)
        claim["whole_order_end"] = dict(end)
        if disposition:
            claim["formal_disposition"] = disposition
        return claim

    def gate(self):
        sys.path.insert(0, str(self.root / "research/stage19/code"))
        import claim_gate
        return claim_gate

    def test_v2_gate_rules(self):
        g = self.gate()
        self.assertEqual(g.validate_claim(self.v2_claim(), expected_status="no"), [])
        self.assertEqual(g.validate_claim(self.v2_claim("interval"), expected_status="no"), [])
        # not_later_than only with an unresolved first cause, and only with a formal disposition no earlier.
        nlt = self.v2_claim("not_later_than", "unresolved", {"instrument": "EO:12553", "date": "1986-02-25"})
        self.assertEqual(g.validate_claim(nlt, expected_status="no"), [])
        bad = self.v2_claim("not_later_than", "later_presidential", {"instrument": "EO:12553", "date": "1986-02-25"})
        self.assertIn("clause_0_first_end_not_later_than_requires_unresolved_cause", g.validate_claim(bad))
        self.assertIn("clause_0_first_end_not_later_than_requires_unresolved_cause",
                      g.validate_claim(self.v2_claim("exact", "unresolved")))
        self.assertIn("not_later_than_without_formal_disposition",
                      g.validate_claim(self.v2_claim("not_later_than", "unresolved")))
        early = self.v2_claim("not_later_than", "unresolved", {"instrument": "EO:1", "date": "1950-01-01"})
        self.assertIn("not_later_than_after_formal_disposition", g.validate_claim(early))
        one_day = self.v2_claim("interval")
        one_day["operative_clauses"][0]["first_end"].update(earliest="1950-06-30")
        self.assertIn("clause_0_first_end_interval", g.validate_claim(one_day))
        mech = self.v2_claim()
        mech["operative_clauses"][0]["first_end"]["mechanism"] = "own end date"
        self.assertIn("clause_0_first_end_mechanism", g.validate_claim(mech))
        filled = self.v2_claim()
        filled["formal_revocation_after_earlier_cessation"] = True
        self.assertIn("derived_field_hand_filled:formal_revocation_after_earlier_cessation", g.validate_claim(filled))
        later = self.v2_claim(disposition={"instrument": "EO:12553", "date": "1986-02-25"})
        self.assertIs(g.derived(later)["formal_revocation_after_earlier_cessation"], True)
        self.assertIsNone(g.derived(nlt)["formal_revocation_after_earlier_cessation"])
        # v1 claims validate unchanged; a contest is not a gate error (R5).
        self.assertEqual(g.validate_claim(copy.deepcopy(COMPLETE_NO_CLAIM), expected_status="no"), [])
        self.assertEqual(g.validate_claim(copy.deepcopy(COMPLETE_NO_CLAIM), expected_status="yes"), [])
        self.assertTrue(g.status_contested(COMPLETE_NO_CLAIM, "yes"))
        self.assertFalse(g.status_contested(COMPLETE_NO_CLAIM, None))

    def test_v2_exact_is_ready_and_not_later_than_is_not(self):
        exact = self.v2_claim(disposition={"instrument": "EO:12553", "date": "1986-02-25"})
        orders, s = self.run_tracker([exact])
        self.assertEqual(orders["EO:2"]["ready_for_human_review"], "yes")
        self.assertEqual(orders["EO:2"]["formal_revocation_after_earlier_cessation"], "yes")
        nlt = self.v2_claim("not_later_than", "unresolved", {"instrument": "EO:12553", "date": "1986-02-25"})
        orders, s = self.run_tracker([nlt])
        self.assertEqual(orders["EO:2"]["ready_for_human_review"], "no")
        self.assertIn("FIRST_END_UNRESOLVED", orders["EO:2"]["blockers"])
        self.assertEqual(orders["EO:2"]["whole_end_date_kind"], "not_later_than")
        self.assertEqual(s["whole_end_date_kind"], {"not_later_than": 1})

    def test_bad_exhausted_record_is_reported_not_counted(self):
        orders, s = self.run_tracker([], [{"instrument_id": "EO:2", "step": "savings_residuals", "searched": []}])
        self.assertEqual(orders["EO:2"]["step_savings_residuals"], "open")
        self.assertTrue(any("EXHAUSTED.jsonl" in p for p in s["input_problems"]))

    def test_exact_claim_source_audit_blocks_only_readiness(self):
        sys.path.insert(0,str(self.root/'research/stage19/code'))
        import claim_gate
        raw=b'Independent AI source audit: unresolved earlier end.'
        hold={'schema':'eo-source-audit-hold/v1','instrument_id':'EO:2','state':'unresolved',
              'claim_sha256':claim_gate.claim_sha(COMPLETE_NO_CLAIM),'reason':'first end unresolved',
              'review_path':'research/audit.txt','review_sha256':hashlib.sha256(raw).hexdigest()}
        files={'research/audit.txt':raw.decode(),'research/readiness/SOURCE_AUDIT_HOLDS.jsonl':json.dumps(hold)+'\n'}
        orders,s=self.run_tracker([COMPLETE_NO_CLAIM],files=files)
        self.assertEqual(orders['EO:2']['ready_for_human_review'],'no')
        self.assertEqual(orders['EO:2']['step_ending_or_current_basis'],'done')
        self.assertIn('OPEN_SOURCE_AUDIT',orders['EO:2']['blockers'])
        self.assertEqual(orders['EO:2']['step_counterevidence'],'open')
        self.assertNotIn('counterevidence',orders['EO:2']['exhausted_steps'])
        changed=copy.deepcopy(COMPLETE_NO_CLAIM);changed['research_rationale']+=' Corrected.'
        orders,s=self.run_tracker([changed],files=files)
        self.assertEqual(orders['EO:2']['ready_for_human_review'],'yes')
        self.assertTrue(any('STALE_SOURCE_AUDIT_HOLD' in p for p in s['input_problems']))

    def test_tampered_source_audit_fails_closed(self):
        hold={'schema':'eo-source-audit-hold/v1','instrument_id':'EO:2','state':'unresolved',
              'claim_sha256':'a'*64,'reason':'first end unresolved',
              'review_path':'research/audit.txt','review_sha256':'b'*64}
        with self.assertRaises(ValueError):
            self.run_tracker([COMPLETE_NO_CLAIM],files={'research/audit.txt':'changed',
                'research/readiness/SOURCE_AUDIT_HOLDS.jsonl':json.dumps(hold)+'\n'})


    def working_claim(self):
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        text = "The board shall report by June 30, 1950."
        rel = 'jobs/app-executive-orders/output/texts/EO_2.txt'
        self.write(rel, text)
        digest = hashlib.sha256(text.encode()).hexdigest()
        ref = dict(SRC, url='https://example.org/transcription', sha256=digest,
                   instrument_id='EO:2', grade='mirror_transcription', acceptable_as_original=False,
                   text_path=rel, text_sha256=digest, char_start=0, char_end=len(text), quote=text)
        claim['original_representation'] = ref
        claim['operative_clauses'][0]['original_source'] = copy.deepcopy(ref)
        fragment = {'kind':'original_representation', 'instrument_id':'EO:2', 'data':ref}
        self.write('jobs/app-executive-orders/output/FRAGMENTS.jsonl', json.dumps(fragment)+'\n')
        claim['working_text'] = tracker.W.blank([ref])
        claim['working_text']['confirmations'][0].update(identity_confirmed=True, complete_text_confirmed=True)
        return claim

    def test_working_text_ready_tier_retains_source_replacement_and_recheck_debt(self):
        claim = self.working_claim()
        orders, summary = self.run_tracker([claim])
        self.assertEqual(orders['EO:2']['ready_for_human_review'], 'yes')
        self.assertEqual(orders['EO:2']['text_evidence_tier'], 'transcription_dependent')
        self.assertEqual(summary['ready_by_text_evidence_tier'], {'transcription_dependent':1})
        self.assertEqual(summary['original_replacement_obligations'], 1)
        self.assertEqual(summary['quotation_recheck_obligations'], 1)

    def test_custody_text_only_is_its_own_tier_and_never_original_supported(self):
        # D-20261125-custody-text-only: a claim disclosing a source that rests on held text alone.
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        ref = claim['operative_clauses'][0].get('original_source') or claim['original_representation']
        claim[tracker.W.CUSTODY_TEXT_ONLY_KEY] = tracker.W.custody_text_only_disclosure([ref])
        orders, summary = self.run_tracker([claim])
        self.assertEqual(orders['EO:2']['ready_for_human_review'], 'yes')
        self.assertEqual(orders['EO:2']['text_evidence_tier'], 'custody_text_only')
        self.assertEqual(summary['ready_by_text_evidence_tier'], {'custody_text_only': 1})
        # The checker's grade for this exact claim also sets the tier, even without the claim's own disclosure.
        plain = copy.deepcopy(COMPLETE_NO_CLAIM)
        orders, _ = self.run_tracker([plain])
        self.assertEqual(orders['EO:2']['text_evidence_tier'], 'original_supported')
        checker = json.loads((self.root / tracker.J['checker']).read_text())
        checker['by_instrument']['EO:2']['text_evidence_tier'] = 'custody_text_only'
        self.write(tracker.J['checker'], json.dumps(checker))
        orders = {o['instrument_id']: o for o in tracker.build(str(self.root))[0]}
        self.assertEqual(orders['EO:2']['text_evidence_tier'], 'custody_text_only')
        # A working text resting on held text alone reports custody_text_only and keeps its replacement debt.
        claim = self.working_claim()
        claim[tracker.W.CUSTODY_TEXT_ONLY_KEY] = tracker.W.custody_text_only_disclosure([claim['original_representation']])
        orders, summary = self.run_tracker([claim])
        self.assertEqual(orders['EO:2']['text_evidence_tier'], 'custody_text_only')
        self.assertEqual(orders['EO:2']['original_copy_replacement_required'], 'yes')
        self.assertEqual(summary['ready_by_text_evidence_tier'], {'custody_text_only': 1})

    def test_working_text_still_needs_other_steps_and_current_checker(self):
        claim = self.working_claim()
        orders, _ = self.run_tracker([claim], checked={'original_text':True})
        self.assertEqual(orders['EO:2']['step_original_text'], 'done')
        self.assertEqual(orders['EO:2']['ready_for_human_review'], 'no')
        self.assertEqual(orders['EO:2']['step_ending_or_current_basis'], 'open')

    def test_working_text_no_disclosure_or_bytes_blocks_even_with_old_checker_pass(self):
        claim = self.working_claim()
        changed = copy.deepcopy(claim); del changed['working_text']
        orders, _ = self.run_tracker([changed])
        self.assertEqual(orders['EO:2']['ready_for_human_review'], 'no')
        self.assertIn('WORKING_TEXT_REVIEW_OR_DISCLOSURE_REQUIRED', orders['EO:2']['blockers'])
        (self.root / claim['original_representation']['text_path']).unlink()
        orders, _ = self.run_tracker([claim])
        self.assertEqual(orders['EO:2']['ready_for_human_review'], 'no')


    # --- Owner ruling 2026-10-31: a standalone confirmation makes the text step provisional ---

    CONFIRMED = "jobs/lachmann/output/CONFIRMATIONS.jsonl"
    AGENT_CONFIRMED = "jobs/lachmann/output/AGENT_CONFIRMATIONS.jsonl"

    def confirmation_fixture(self, iid="EO:3", lane="app", needs_page_check=False, **over):
        """A held working text, its fragment record, and a matching confirmation line."""
        text = f"Order {iid}: the board shall report by June 30, 1950."
        rel = f"jobs/{'app-executive-orders' if lane == 'app' else 'pinakes-proquest-ingest'}/output/texts/{iid.replace(':', '_')}.txt"
        self.write(rel, text)
        digest = hashlib.sha256(text.encode()).hexdigest()
        grade = "mirror_transcription" if lane == "app" else "archival_replica_scan_pending_codebook"
        data = {"url": "https://example.org/x", "sha256": "d" * 64, "text_path": rel, "text_sha256": digest,
                "grade": grade, "acceptable_as_original": False, "needs_page_check": needs_page_check}
        fragment = {"kind": "original_representation", "instrument_id": iid, "data": data}
        frag_path = (tracker.J["compiled_transcription_fragments"][1] if lane == "app"
                     else tracker.J["archival_replica_fragments"][0])
        conf = {"schema": "eo-lachmann-confirmation/v1", "instrument_id": iid, "grade": grade, "sha256": "d" * 64,
                "text_sha256": digest, "text_path": rel, "acceptable_as_original": False,
                "requires_page_check": needs_page_check, "identity_confirmed": True,
                "complete_text_confirmed": True, "pages_confirmed": True if needs_page_check else None,
                "confirmed": True, "method": "machine", "witnesses": [], "evidence": [], "reasons": [],
                "ruling": tracker.CONFIRMATION_RULING, "standing_note": W_NOTE}
        conf.update(over)
        return frag_path, json.dumps(fragment) + "\n", conf

    def jsonl(self, *rows):
        return "".join(json.dumps(r) + "\n" for r in rows)

    def test_valid_confirmation_makes_the_text_step_provisional_not_done(self):
        frag_path, frag, conf = self.confirmation_fixture()
        base, base_s = self.run_tracker(files={frag_path: frag})
        self.assertIn("ONLY_COMPILED_TRANSCRIPTION_FOUND", base["EO:3"]["blockers"])
        orders, s = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(conf)})
        o = orders["EO:3"]
        self.assertEqual(o["step_original_text"], "provisional")
        self.assertNotIn("ONLY_COMPILED_TRANSCRIPTION_FOUND", o["blockers"])
        self.assertNotIn("NO_OFFICIAL_SOURCE_LOCATED", o["blockers"])
        self.assertNotIn("TEXT_PROVISIONAL_WORKING_TEXT", o["blockers"])
        self.assertEqual(o["informational_flags"], "TEXT_PROVISIONAL_WORKING_TEXT")
        self.assertEqual((o["provisional_text_grade"], o["provisional_text_method"], o["provisional_text_sha256"]),
                         ("mirror_transcription", "machine", conf["text_sha256"]))
        # a satisfied step in the ladder, but never counted as done-by-original
        self.assertEqual(o["steps_done"], base["EO:3"]["steps_done"] + 1)
        self.assertEqual(s["step_done_among_decided"]["original_text"]["done"],
                         base_s["step_done_among_decided"]["original_text"]["done"])
        self.assertEqual(s["step_done_among_decided"]["original_text"]["provisional"], 1)
        self.assertEqual(s["text_step_provisional_working_text"], 1)
        self.assertEqual(s["working_text_confirmations_counting"], 1)
        self.assertEqual(s["rejected_working_text_confirmations"], {})
        self.assertEqual(sum(s["decided_by_steps_done"].values()), s["orders_with_provisional_status"])
        # never ready by itself; the tier is transcription_dependent and the debts are counted
        self.assertEqual(o["ready_for_human_review"], "no")
        self.assertEqual(o["text_evidence_tier"], "transcription_dependent")
        self.assertEqual((o["original_copy_replacement_required"], o["quotation_recheck_required"]), ("yes", "yes"))
        self.assertEqual(s["original_replacement_obligations"], base_s["original_replacement_obligations"] + 1)
        self.assertEqual(s["quotation_recheck_obligations"], base_s["quotation_recheck_obligations"] + 1)
        self.assertNotIn("TEXT_PROVISIONAL_WORKING_TEXT", s["orders_blocked_by"])
        # every other step and blocker is unchanged
        for step in tracker.STEP_NAMES[2:]:
            self.assertEqual(o[f"step_{step}"], base["EO:3"][f"step_{step}"])

    def test_unchecked_official_find_keeps_the_provisional_working_text(self):
        """Owner ruling 2026-11-06: an official copy that still needs a page check does not remove the provisional credit."""
        frag_path, frag, conf = self.confirmation_fixture()
        official = json.dumps({"instrument_id": "EO:3", "kind": "original_representation", "produced_by": "ofr-compilations",
                               "data": {"url": "https://hdl.handle.net/2027/x", "sha256": "e" * 64, "page_or_item": "p. 1",
                                        "location_confidence": "medium", "needs_page_check": True}}) + "\n"
        files = {frag_path: frag, self.CONFIRMED: self.jsonl(conf), tracker.J["official_compilation_fragments"][0]: official}
        orders, s = self.run_tracker(files=files)
        o = orders["EO:3"]
        self.assertEqual(o["step_original_text"], "provisional")
        self.assertNotIn("ORIGINAL_FOUND_NEEDS_PAGE_CHECK", o["blockers"])
        self.assertEqual(s["step_done_among_decided"]["original_text"]["provisional"], 1)
        self.assertEqual(o["ready_for_human_review"], "no")
        # without a confirmation the unchecked find still blocks the step
        orders2, _ = self.run_tracker(files={frag_path: frag, self.CONFIRMED: "",
                                             tracker.J["official_compilation_fragments"][0]: official})
        self.assertIn("ORIGINAL_FOUND_NEEDS_PAGE_CHECK", orders2["EO:3"]["blockers"])

    def test_archival_replica_with_page_check_needs_pages_confirmed(self):
        frag_path, frag, conf = self.confirmation_fixture(lane="replica", needs_page_check=True)
        self.assertIs(conf["pages_confirmed"], True)
        orders, s = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(conf)})
        self.assertEqual(orders["EO:3"]["step_original_text"], "provisional")
        self.assertNotIn("ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK", orders["EO:3"]["blockers"])
        # the fragment still demands a page check even if the confirmation claims none is required
        bad = dict(conf, requires_page_check=False, pages_confirmed=None)
        orders, s = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(bad)})
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertEqual(s["rejected_working_text_confirmations"], {"pages_not_confirmed_but_page_check_required": 1})

    def test_invalid_confirmations_are_ignored_and_counted_by_reason(self):
        frag_path, frag, conf = self.confirmation_fixture(needs_page_check=True)
        cases = {
            "pinned_fields_match_no_loaded_fragment": dict(conf, text_sha256="0" * 64),
            "pinned_fields_match_no_loaded_fragment ": dict(conf, grade="compiled_transcription"),
            "pages_not_confirmed_but_page_check_required": dict(conf, pages_confirmed=False),
            "not_confirmed": dict(conf, confirmed=False),
            "identity_not_confirmed": dict(conf, identity_confirmed=False),
            "complete_text_not_confirmed": dict(conf, complete_text_confirmed=False),
            "acceptable_as_original_not_false": dict(conf, acceptable_as_original=True),
            "grade_not_a_working_text_grade": dict(conf, grade="official_original"),
            "malformed_record_or_unknown_schema_or_method": dict(conf, schema="other/v1"),
        }
        for reason, bad in cases.items():
            with self.subTest(reason=reason):
                orders, s = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(bad)})
                o = orders["EO:3"]
                self.assertEqual(o["step_original_text"], "open")
                self.assertIn("ONLY_COMPILED_TRANSCRIPTION_FOUND", o["blockers"])
                self.assertEqual(o["informational_flags"], "")
                self.assertEqual(o["text_evidence_tier"], "missing")
                self.assertEqual(s["text_step_provisional_working_text"], 0)
                self.assertEqual(s["rejected_working_text_confirmations"], {reason.strip(): 1})
                self.assertEqual(s["working_text_confirmations_counting"], 0)

    def test_confirmation_needs_the_held_text_to_exist_and_hash(self):
        frag_path, frag, conf = self.confirmation_fixture()
        (self.root / conf["text_path"]).write_text("changed after the confirmation", encoding="utf-8")
        orders, s = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(conf)})
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertEqual(s["rejected_working_text_confirmations"], {"text_file_missing_or_hash_mismatch": 1})
        (self.root / conf["text_path"]).unlink()
        orders, s = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(conf)})
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")

    def test_confirmation_for_an_incomplete_fragment_is_rejected(self):
        frag_path, frag, conf = self.confirmation_fixture()
        record = json.loads(frag)
        record["data"]["complete_text"] = False
        orders, s = self.run_tracker(files={frag_path: json.dumps(record) + "\n", self.CONFIRMED: self.jsonl(conf)})
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertEqual(s["rejected_working_text_confirmations"], {"fragment_declares_text_incomplete": 1})

    def test_confirmation_never_changes_an_order_with_an_official_original(self):
        frag_path, frag, conf = self.confirmation_fixture(iid="EO:1")
        fr = json.dumps({"instrument_id": "EO:1", "kind": "original_representation",
                         "data": {"url": "https://www.govinfo.gov/x.pdf", "needs_page_check": False}})
        files = {frag_path: frag, self.CONFIRMED: self.jsonl(conf), tracker.J["fr_fragments"][1]: fr + "\n"}
        orders, s = self.run_tracker(files=files)
        o = orders["EO:1"]
        self.assertEqual(o["step_original_text"], "done")
        self.assertEqual(o["text_evidence_tier"], "original_supported")
        self.assertEqual((o["original_copy_replacement_required"], o["quotation_recheck_required"]), ("no", "no"))
        self.assertEqual((o["informational_flags"], o["provisional_text_grade"]), ("", ""))
        self.assertEqual(s["text_step_provisional_working_text"], 0)
        self.assertEqual(s["original_replacement_obligations"], 0)
        # an order whose causal queue already preserves its original (EO:2) is likewise untouched
        frag_path2, frag2, conf2 = self.confirmation_fixture(iid="EO:2")
        orders, s = self.run_tracker(files={frag_path2: frag2, self.CONFIRMED: self.jsonl(conf2)})
        self.assertEqual(orders["EO:2"]["step_original_text"], "done")
        self.assertEqual(orders["EO:2"]["text_evidence_tier"], "original_supported")

    def test_other_text_blockers_and_existing_claims_keep_the_step_open(self):
        frag_path, frag, conf = self.confirmation_fixture()
        # owner ruling 2026-11-06: an official copy found but not page-checked no longer takes the provisional
        # credit away (it is a lead like the others); its page check is still owed and it never counts as original
        fr = json.dumps({"instrument_id": "EO:3", "kind": "original_representation",
                         "data": {"url": "https://www.govinfo.gov/x.pdf", "needs_page_check": True}})
        orders, _ = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(conf),
                                            tracker.J["fr_fragments"][1]: fr + "\n"})
        self.assertEqual(orders["EO:3"]["step_original_text"], "provisional")
        self.assertNotIn("ORIGINAL_FOUND_NEEDS_PAGE_CHECK", orders["EO:3"]["blockers"])
        # once a claim exists the claim's own checks decide the text step
        claim = dict(copy.deepcopy(COMPLETE_NO_CLAIM), instrument_id="EO:3")
        orders, _ = self.run_tracker([claim], checked=None,
                                     files={frag_path: frag, self.CONFIRMED: self.jsonl(conf),
                                            tracker.J["fr_fragments"][1]: ""})
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertEqual(orders["EO:3"]["ready_for_human_review"], "no")

    def test_agent_confirmation_overrides_the_machine_confirmation(self):
        frag_path, frag, conf = self.confirmation_fixture()
        agent = dict(conf, method="agent")
        orders, s = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(conf),
                                            self.AGENT_CONFIRMED: self.jsonl(agent)})
        self.assertEqual(orders["EO:3"]["provisional_text_method"], "agent")
        self.assertEqual(s["text_step_provisional_working_text"], 1)
        # an agent line that does not confirm replaces a machine line that did
        refused = dict(conf, method="agent", confirmed=False, pages_confirmed=False)
        orders, s = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(conf),
                                            self.AGENT_CONFIRMED: self.jsonl(refused)})
        self.assertEqual(orders["EO:3"]["step_original_text"], "open")
        self.assertEqual(s["rejected_working_text_confirmations"], {"not_confirmed": 1})
        # an agent line that confirms replaces a machine line that did not
        orders, s = self.run_tracker(files={frag_path: frag, self.CONFIRMED: self.jsonl(dict(conf, confirmed=False)),
                                            self.AGENT_CONFIRMED: self.jsonl(agent)})
        self.assertEqual(orders["EO:3"]["step_original_text"], "provisional")
        self.assertEqual(s["rejected_working_text_confirmations"], {})
        self.assertEqual(tracker.build.job_outputs_used[
            "lachmann working-text confirmations (provisional text step only, never an original)"], 1)

    def test_missing_confirmation_files_change_nothing(self):
        orders, s = self.run_tracker()
        self.assertEqual(s["text_step_provisional_working_text"], 0)
        self.assertEqual(s["rejected_working_text_confirmations"], {})
        self.assertIsNone(tracker.build.job_outputs_used[
            "lachmann working-text confirmations (provisional text step only, never an original)"])


    def _v1_claim(self, n, end_mech, revoke_date):
        c = copy.deepcopy(COMPLETE_NO_CLAIM)
        c["instrument_id"] = f"EO:{n}"
        c["whole_order_end"]["mechanism"] = end_mech
        c["operative_clauses"][0]["first_end"]["mechanism"] = end_mech
        if revoke_date:
            c["operative_clauses"][0]["later_events"] = [{
                "date": revoke_date, "effective_date": revoke_date, "actor": "EO 99",
                "mechanism": "revoked by EO 99", "source": SRC}]
        return c

    def test_formal_revocation_column_filled_from_v1_claims_and_nothing_else_changes(self):
        claims = [self._v1_claim(2, "expired by own terms", "1951-01-01"),   # yes: revoked after the earlier end
                  self._v1_claim(3, "expired by own terms", "1949-01-01"),   # no: revoked before the end
                  self._v1_claim(4, "expired by own terms", None)]           # blank: no revocation listed
        with_fix, s_with = self.run_tracker(claims=claims)
        real = tracker.v1_formal_after_cessation
        tracker.v1_formal_after_cessation = lambda claim: None
        try:
            without_fix, s_without = self.run_tracker(claims=claims)
        finally:
            tracker.v1_formal_after_cessation = real
        col = "formal_revocation_after_earlier_cessation"
        self.assertEqual({k: v[col] for k, v in with_fix.items()},
                         {"EO:1": "", "EO:2": "yes", "EO:3": "no", "EO:4": ""})
        self.assertTrue(all(v[col] == "" for v in without_fix.values()))
        self.assertEqual(set(with_fix), set(without_fix))
        for k in with_fix:
            a = {c: x for c, x in with_fix[k].items() if c != col}
            b = {c: x for c, x in without_fix[k].items() if c != col}
            self.assertEqual(a, b, k)
        sa = {c: x for c, x in s_with.items() if c != col}
        sb = {c: x for c, x in s_without.items() if c != col}
        self.assertEqual(sa, sb)
        self.assertEqual(s_with[col], 1)

    def test_formal_revocation_column_blank_when_claim_fails_gate(self):
        bad = self._v1_claim(2, "expired by own terms", "1951-01-01")
        bad["research_rationale"] = ""
        orders, _ = self.run_tracker(claims=[bad])
        self.assertEqual(orders["EO:2"]["formal_revocation_after_earlier_cessation"], "")


class ExhaustionAssuranceTests(unittest.TestCase):
    setUp = TrackerTest.setUp
    tearDown = TrackerTest.tearDown
    run_tracker = TrackerTest.run_tracker
    write = TrackerTest.write

    def record(self, step="savings_residuals", **changes):
        return {"instrument_id": "EO:2", "step": step,
                "searched": ["govinfo FR/Statutes: EO 2; APP; NARA and presidential-library catalog routes: no usable item"],
                "recorded_by": "independent-searcher", "recorded_on": "2026-10-17", **changes}

    def partial(self, gaps=None):
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        del claim["savings_residuals"]
        claim["unresolved_material_gaps"] = (["Savings sources unavailable after documented route search"]
                                               if gaps is None else gaps)
        return claim

    def test_adopted_status_cannot_be_exhausted(self):
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        claim["instrument_id"] = "EO:4"
        claim["unresolved_material_gaps"] = ["Status remains unadopted"]
        orders, summary = self.run_tracker([claim], [self.record("provisional_status", instrument_id="EO:4")])
        row = orders["EO:4"]
        self.assertEqual(row["ready_for_human_review"], "no")
        self.assertEqual(row["step_provisional_status"], "open")
        self.assertIn("NO_PROVISIONAL_STATUS", row["blockers"])
        self.assertTrue(any("bad instrument_id/step" in p for p in summary["input_problems"]))

    def test_no_claim_cannot_disclose_exhaustion(self):
        records = [self.record(s) for s in ("clause_inventory", "ending_or_current_basis", "savings_residuals", "counterevidence")]
        orders, _ = self.run_tracker(exhausted=records, checked=None)
        self.assertEqual(orders["EO:2"]["ready_for_human_review"], "no")
        self.assertIn("EXHAUSTION_GAP_NOT_DISCLOSED_IN_CLAIM", orders["EO:2"]["blockers"])

    def test_missing_or_malformed_gap_disclosure_cannot_earn_credit(self):
        for gaps in ([], "missing savings", [None], [" "], {"savings": "missing"}):
            with self.subTest(gaps=gaps):
                orders, _ = self.run_tracker([self.partial(gaps)], [self.record()])
                self.assertEqual(orders["EO:2"]["ready_for_human_review"], "no")
                self.assertEqual(orders["EO:2"]["step_savings_residuals"], "open")

    def test_documented_disclosed_exhaustion_remains_ready(self):
        orders, _ = self.run_tracker([self.partial()], [self.record()])
        self.assertEqual(orders["EO:2"]["ready_for_human_review"], "yes")
        self.assertEqual(orders["EO:2"]["ready_tier"], "machine_exhausted")

    def test_explicitly_ineligible_ladder_evidence_stays_open(self):
        for fields in ({"note": "WEAK: only mirrors were tried"},
                       {"note": "prefix weak : no official route"},
                       {"result": "retry_later"}, {"outcome": "no_route"}):
            with self.subTest(fields=fields):
                orders, summary = self.run_tracker([self.partial()], [self.record(**fields)])
                self.assertEqual(orders["EO:2"]["ready_for_human_review"], "no")
                self.assertTrue(any("ineligible search evidence" in p for p in summary["input_problems"]))

    def test_prior_retry_discussion_is_not_an_ineligible_marker(self):
        orders, _ = self.run_tracker([self.partial()], [self.record(note="Earlier retry_later was followed by completed definitive route searches.")])
        self.assertEqual(orders["EO:2"]["ready_tier"], "machine_exhausted")

    def test_non_routes_are_rejected_without_crashing(self):
        for searched in ([None], [""], [" "], [{"route": "govinfo"}]):
            with self.subTest(searched=searched):
                orders, _ = self.run_tracker([self.partial()], [self.record(searched=searched)])
                self.assertEqual(orders["EO:2"]["ready_for_human_review"], "no")
        orders, summary = self.run_tracker([self.partial()], [None])
        self.assertEqual(orders["EO:2"]["ready_for_human_review"], "no")
        self.assertTrue(any("must be an object" in p for p in summary["input_problems"]))
        for step in ([], {}):
            with self.subTest(step=step):
                orders, summary = self.run_tracker([self.partial()], [self.record(step=step)])
                self.assertEqual(orders["EO:2"]["ready_for_human_review"], "no")
                self.assertTrue(any("bad instrument_id/step" in p for p in summary["input_problems"]))

    def test_unused_exception_does_not_downgrade_complete_claim(self):
        orders, _ = self.run_tracker([COMPLETE_NO_CLAIM], [self.record()])
        self.assertEqual(orders["EO:2"]["ready_tier"], "complete_claim")
        self.assertEqual(orders["EO:2"]["exhausted_steps"], "")

    def test_all_exhaustion_subsets_preserve_status_and_claim_prerequisites(self):
        # Bounded exhaustive transition check, not a proof of arbitrary inputs
        # or historical truth. Include the prohibited status step in mutations.
        claim = copy.deepcopy(COMPLETE_NO_CLAIM)
        claim["instrument_id"] = "EO:4"
        claim["unresolved_material_gaps"] = ["Unadopted status; isolated engineering fixture"]
        for mask in range(1 << len(tracker.STEP_NAMES)):
            steps = [s for bit, s in enumerate(tracker.STEP_NAMES) if mask & (1 << bit)]
            with self.subTest(mask=mask):
                records = [self.record(s, instrument_id="EO:4") for s in steps]
                orders, _ = self.run_tracker([claim], records)
                self.assertEqual(orders["EO:4"]["ready_for_human_review"], "no")
                self.assertEqual(orders["EO:4"]["step_provisional_status"], "open")
                orders, _ = self.run_tracker(exhausted=[self.record(s) for s in steps], checked=None)
                self.assertEqual(orders["EO:2"]["ready_for_human_review"], "no")


class LeanDossierCountTests(unittest.TestCase):
    """Owner request 2026-12-01: the lean count is reported separately and never changes readiness."""

    def test_missing_summary_is_reported_not_counted(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(tracker.lean_fields(root), {})
            self.assertIn("not built yet", tracker.lean_line({"orders_total": 10}))

    def test_line_reports_lean_and_union_and_zero_certified(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "research", "lean-dossiers"))
            with open(os.path.join(root, tracker.LEAN_SUMMARY), "w") as f:
                json.dump({"lean_dossiers": 3, "lean_or_tracker_ready": 5, "human_certified": 0}, f)
            fields = tracker.lean_fields(root)
            line = tracker.lean_line({"orders_total": 10, **fields})
            self.assertIn("3 of 10", line)
            self.assertIn("5 (50.0%)", line)
            self.assertIn("Human-certified: 0", line)
            self.assertNotIn("ready_for_human_review", fields)


if __name__ == "__main__":
    unittest.main()
