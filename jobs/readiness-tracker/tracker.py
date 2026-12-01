"""Readiness tracker: how many orders the machines have finished.

An order is READY FOR HUMAN REVIEW when every research step it needs is either
done (backed by a saved source or a claim that passes the Stage 19 claim gate)
or recorded as exhausted (the source ladder was searched and logged, and
nothing more can be found by machine). Human verification is a separate,
later count and is never implied here.

The tracker also counts what blocks each step and groups blockers that one
shared action would clear for many orders at once (one statute retrieved, one
bulk download run), so Opus and Astra can work on whatever unblocks the most.

Inputs are committed files only. Nothing here changes a status or a count in
the research ledger.
"""

import collections
import csv
import datetime
import glob
import hashlib
import json
import os
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "claim-kit"))
import working_text as W
import factual_events as F
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "montfaucon-page-check"))

STEPS = [
    ("provisional_status", "Has a provisional YES/NO status"),
    ("original_text", "Original or explicitly reviewed provisional working text saved"),
    ("clause_inventory", "Complete inventory of the order's operative clauses"),
    ("ending_or_current_basis", "When and how it ended (NO), or what keeps it operating now (YES)"),
    ("savings_residuals", "Savings clauses and surviving effects closed"),
    ("counterevidence", "Search for later contrary sources recorded, no open conflicts"),
    ("shared_sources", "Every shared legal source it cites has been retrieved"),
    ("opus_media", "Opus evidence images matched to this order (Opus cases only)"),
]
STEP_NAMES = [s for s, _ in STEPS]
# research/readiness/README.md permits exhaustion for research steps only.
# An adopted status is a prerequisite, never a failed search that can be waived.
EXHAUSTIBLE_STEPS = frozenset(STEP_NAMES) - {"provisional_status"}

# Historical id -> current census id (owner ruling R9; same map as jobs/claim-kit/population_contract.json id_aliases).
ID_ALIASES = {"EO:7933a": "EO:7933A"}

# Which step each claim_gate error belongs to.
GATE_ERROR_STEP = [
    ("original_representation", "original_text"),
    ("operative_clauses_empty", "clause_inventory"),
    ("_scope_id", "clause_inventory"),
    ("_original_text_or_source", "clause_inventory"),
    ("_state", "clause_inventory"),
    ("_later_event", "clause_inventory"),
    ("_not_object", "clause_inventory"),
    ("_current_predicate", "ending_or_current_basis"),
    ("_first_end", "ending_or_current_basis"),
    ("whole_order", "ending_or_current_basis"),
    ("continuing_clause", "ending_or_current_basis"),
    ("savings_residuals", "savings_residuals"),
    ("bounded_later_search", "counterevidence"),
]

P = {
    "universe": "research/stage15/CENSUS/IDENTITY_LAYER_PROJECTION_14972.csv",
    "decided": "research/progress/DECIDED_CASE_COMPLETENESS_RECONCILED.csv",
    "causal": "research/stage19/output/CAUSAL_QUEUE.csv",
    "crosswalk": "research/stage21/sources_index/OFFICIAL_SOURCE_CASE_CROSSWALK.csv",
    "custody": "research/stage21/original_sources/CASE_ORIGINAL_SOURCE_CUSTODY.csv",
    "shared": "research/stage20/output/SHARED_SOURCE_CASE_REVIEW_QUEUE.csv",
    "statute": "research/stage20/output/STATUTE_CASE_REVIEW_QUEUE.csv",
    "media": "research/stage20/output/MEDIA_BATCH_ASSOCIATION_AUDIT.csv",
    "claims": "research/readiness/claims/*.jsonl",
    "exhausted": "research/readiness/EXHAUSTED.jsonl",
    "claim_gate_dir": "research/stage19/code",
}

# Outputs of the other jobs. Each is optional: when a job has not run yet, the
# tracker falls back to the older evidence above and says so in SUMMARY.json.
J = {
    "fr_fragments": ["jobs/fr-originals/data/full_run/FRAGMENTS.jsonl", "jobs/fr-originals/output/FRAGMENTS.jsonl"],
    "opus_fragments": ["jobs/opus-media-match/output/FRAGMENTS.jsonl"],
    # Official government printings of the orders' texts (GPO / Office of the Federal Register compilations).
    # They count under the same rule as fr-originals: only a find the job did not flag needs_page_check.
    "official_compilation_fragments": ["jobs/ofr-compilations/output/FRAGMENTS.jsonl",
                                       "jobs/isthmian-canal-1911/output/FRAGMENTS.jsonl",
                                       "jobs/indian-reservations-1912/output/FRAGMENTS.jsonl",
                                       # Tischendorf: official printings located by the order's own number plus a
                                       # text-fingerprint match with the held transcription, gated by planted
                                       # controls each run. Same rule: only finds not flagged needs_page_check.
                                       "jobs/tischendorf-originals/output/FRAGMENTS.jsonl",
                                       # Mabillon held printings: government-printed pages hathi-gpo-orders already
                                       # holds (GPO bound volumes, 1974 GPO Hoover, 1936 FR), proved by Tischendorf's
                                       # rule plus own-segment scoring and a neighbour margin, gated by planted
                                       # controls each run. Same rule: only finds not flagged needs_page_check.
                                       "jobs/mabillon-held-printings/output/FRAGMENTS.jsonl",
                                       # Photius (owner prompt 2026-11-06, ruling R37): official printings page-checked by a model
                                       # worker and recorded with the page reference. GPO bound slip-order volumes (HathiTrust
                                       # record 000070271, EO 4306-9284), Civil Service Commission annual reports, and free
                                       # Internet Archive copies of official publications (R40). Same rule: only finds not
                                       # flagged needs_page_check count; acceptable_as_original stays false on every record.
                                       "jobs/photius-gpo-volumes/output/FRAGMENTS.jsonl",
                                       "jobs/photius-csc-printings/output/FRAGMENTS.jsonl",
                                       "jobs/photius-free-printings/output/FRAGMENTS.jsonl",
                                       "jobs/montfaucon-page-check/output/FRAGMENTS_OFFICIAL.jsonl"],
    # Richardson's Messages and Papers: a printed compilation transcribed from records and newspapers, not the
    # signed or officially printed original. A lead only; it never counts as the original text.
    # The American Presidency Project (app-executive-orders) is the same class: an editorial web transcription
    # (grade mirror_transcription, acceptable_as_original=false), read live (FRAGMENTS) or from web-archive
    # captures of the same pages (MIRROR_FRAGMENTS). Historical-document discovery, never identity or custody.
    "compiled_transcription_fragments": ["jobs/richardson-volumes/output/FRAGMENTS.jsonl",
                                         "jobs/app-executive-orders/output/FRAGMENTS.jsonl",
                                         "jobs/app-executive-orders/output/MIRROR_FRAGMENTS.jsonl",
                                         "jobs/hathi-gpo-orders/output/FRAGMENTS.jsonl",
                                         "jobs/numbered-early-orders/output/FRAGMENTS.jsonl",
                                         "jobs/wikisource-texts/output/FRAGMENTS.jsonl",
                                         "jobs/csc-annual-reports/output/FRAGMENTS.jsonl"],
    # ProQuest "Replica of Original" scans ingested by pinakes-proquest-ingest: an archival replica of the signed
    # order, matched by file name only, with a machine text. A lead with byte evidence, never counted as the original
    # until a person compares the pages and the codebook assigns the grade (acceptable_as_original stays false).
    "archival_replica_fragments": ["jobs/pinakes-proquest-ingest/output/FRAGMENTS.jsonl"],
    # Photius (owner prompt 2026-11-06, ruling R37's logic and decision D-20261106-photius-p4): a ProQuest replica whose
    # pages a worker read and found to be the order (number, date, signature block, first and last words; failures and
    # a 5% sample adjudicated by Opus) is written with grade archival_replica_checked and needs_page_check false. It
    # credits the text step like an official printing, and the row carries the flag REPLICA_CHECKED_PROQUEST_BYTES
    # because the bytes are ProQuest's until NARA M1118 or the owner's Hein facts re-point them.
    "checked_replica_fragments": ["jobs/photius-replica-check/output/FRAGMENTS.jsonl",
                                  "jobs/montfaucon-page-check/output/FRAGMENTS_REPLICA.jsonl"],
    # Standalone working-text confirmations (jobs/lachmann). The agent-reviewed file is read second, so its line for an
    # instrument replaces the machine line. They can only make the text step `provisional`, never an original.
    "working_text_confirmations": ["jobs/lachmann/output/CONFIRMATIONS.jsonl",
                                   "jobs/lachmann/output/AGENT_CONFIRMATIONS.jsonl"],
    "opus_status": "jobs/opus-media-match/output/OPUS_CASE_MEDIA_STATUS.csv",
    "opus_refetch": "jobs/opus-media-match/output/REFETCH_LIST.jsonl",
    "ladder_sources": ["jobs/source-ladder/output/SOURCES.jsonl"],
    "checker": "jobs/claim-checker/output/PER_CLAIM.json",
    # The bounded later-source searches the machines run over every order.
    "le_summary": "jobs/later-events/output/SUMMARY.json",
    "le_catalog": "jobs/later-events/output/CATALOG_INDEX.csv",
    "le_conflicts": "jobs/later-events/output/COUNTEREVIDENCE_LEADS.csv",
    "le_status": "jobs/later-events/output/STATUS.json",
    "cl_summary": "jobs/current-law/output/SUMMARY.json",
    "cl_conflicts": "jobs/current-law/output/POSSIBLE_CONFLICTS.csv",
    "cl_status": "jobs/current-law/output/STATUS.json",
    # Panizzi (jobs/ofr-catalog-search): per-order record of what the OFR catalog holds. Optional.
    "ofr_search_records": "jobs/ofr-catalog-search/output/SEARCH_RECORDS.csv",
}

# Owner ruling of 2026-10-31 (extends the 2026-10-21 transcription-as-text ruling): a standalone check that confirms an
# order's working text (right order, complete text, pages checked) before any claim exists lets the text step be
# `provisional` for that order. It is counted separately, never as an original; the grade, the replace-and-recheck
# note and the obligations stay, and a later claim reuses the confirmation.
CONFIRMATION_RULING = "research/readiness/owner_rulings/2026-10-31-jacquard-and-working-texts.md"
CONFIRMATION_SCHEMA = "eo-lachmann-confirmation/v1"
CONFIRMATION_METHODS = frozenset({"machine", "agent"})
PROVISIONAL_FLAG = "TEXT_PROVISIONAL_WORKING_TEXT"
REPLICA_FLAG = "REPLICA_CHECKED_PROQUEST_BYTES"  # Photius P4: text step credited by a checked ProQuest replica
# Text-step blockers a confirmation may clear. Any other text blocker (an official copy found but not page-checked,
# an official URL not yet downloaded, a claim's working-text errors) keeps the step open.
# Owner ruling 2026-11-06 (research/readiness/owner_rulings/2026-11-06-provisional-with-unchecked-original.md): an
# official copy found but not yet page-checked is a lead like the others, so it no longer takes away a provisional
# working text. It never makes the step an original; the page check is still owed.
PROVISIONAL_LEAD_BLOCKERS = frozenset({"ONLY_COMPILED_TRANSCRIPTION_FOUND", "ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK",
                                       "ORIGINAL_FOUND_NEEDS_PAGE_CHECK"})
PROVISIONAL_CLEARABLE_BLOCKERS = PROVISIONAL_LEAD_BLOCKERS | {"NO_OFFICIAL_SOURCE_LOCATED"}
PINNED_FIELDS = ("instrument_id", "grade", "sha256", "text_sha256", "text_path")

# Opus media blockers, from opus-media-match's media_gap / media_status.
OPUS_GAP_BLOCKER = {
    "cited_files_not_packaged": "OPUS_MEDIA_REFETCH_NEEDED",
    "originals_not_in_companion": "OPUS_MEDIA_ORIGINAL_NOT_KEPT",
    "none_cited": "OPUS_MEDIA_NONE_CITED",
}


# These are explicit integer-string counts in opus-media-match's CSV schema.
# An absent/blank/malformed count is unknown, never an empty matching set.
OPUS_EMPTY_COUNTS = (
    "unique_supported_members", "ambiguous_members", "order_text_candidate_members",
    "unique_supported_cited_source_members", "members_linked_by_opus_records",
    "media_files_cited_in_case_records", "cited_media_not_packaged",
    "media_urls_cited_in_case_records", "cited_media_urls_not_in_companion",
    "cited_media_urls_not_packaged", "cited_media_kept_only_as_text",
    "cited_media_only_excerpt_kept_for_other_order",
)
CLAIM_EVIDENCE_STEPS = (
    "original_text", "clause_inventory", "ending_or_current_basis",
    "savings_residuals", "counterevidence",
)


def empty_opus_matching_set(status, claim):
    """Only an explicit empty historical set with no current Opus-media pointer."""
    if (status.get("media_gap") != "none_cited"
            or status.get("media_status") != "no_member_signal"
            or not all(isinstance(status.get(k), str) and status[k].strip() == "0"
                       for k in OPUS_EMPTY_COUNTS)):
        return False

    def has_media_pointer(value):
        if isinstance(value, dict):
            if "opus_media" in value or value.get("source_type") in (
                    "opus_media", "opus_media_member_map", "opus_stage11_manifest",
                    "opus_stage11_fetch_meta", "opus_stage11_evidence_originals"):
                return True
            return any(has_media_pointer(v) for v in value.values())
        if isinstance(value, list):
            return any(has_media_pointer(v) for v in value)
        if isinstance(value, str):
            value = value.replace("\\", "/").lower()
            return any(marker in value for marker in (
                "opus_stage11_evidence_originals:", "opus_stage11_manifest:", "opus-media-match",
                "releases/opus_stage11_complete/"))
        return False

    return claim is not None and not has_media_pointer(claim)


def read_csv(root, key):
    path = os.path.join(root, P[key])
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def read_jsonl(paths):
    rows, problems = [], []
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                if not line.strip():
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    problems.append(f"{os.path.basename(path)} line {n}: {exc.msg}")
    return rows, problems


def step_for_gate_error(error):
    for fragment, step in GATE_ERROR_STEP:
        if fragment in error:
            return step
    return None


def load_exhausted(root):
    """Steps recorded as searched to the end, per order: {id: {step: record}}."""
    path = os.path.join(root, P["exhausted"])
    rows, problems = read_jsonl([path]) if os.path.exists(path) else ([], [])
    out = collections.defaultdict(dict)
    for r in rows:
        if not isinstance(r, dict):
            problems.append("EXHAUSTED.jsonl: record must be an object")
            continue
        i, step = r.get("instrument_id"), r.get("step")
        searched = r.get("searched")
        if not isinstance(step, str) or step not in EXHAUSTIBLE_STEPS or not isinstance(i, str):
            problems.append(f"EXHAUSTED.jsonl: bad instrument_id/step in {json.dumps(r)[:120]}")
        elif (not isinstance(searched, list) or not searched
              or any(not isinstance(s, str) or not s.strip() for s in searched)
              or not r.get("recorded_by") or not r.get("recorded_on")):
            problems.append(f"EXHAUSTED.jsonl: {i} {step} needs non-blank search routes, 'recorded_by' and 'recorded_on'")
        elif (re.search(r"\bWEAK\s*:", str(r.get("note", "")), re.IGNORECASE)
              or any(r.get(k) in ("retry_later", "no_route") for k in ("result", "outcome"))):
            # The documented ladder exclusions apply even when its proposed row
            # has been copied here. Route thoroughness still needs examination;
            # a string alone is not a proof that the search was sufficient.
            problems.append(f"EXHAUSTED.jsonl: {i} {step} has explicitly ineligible search evidence")
        else:
            out[i][step] = r
    return out, problems


def load_job_outputs(root):
    """Read the other jobs' committed outputs; missing ones are reported, not fatal."""
    import page_check as M
    used, problems = {}, []
    montfaucon, montfaucon_rejected = M.assemble(Path(root))
    problems.extend('MONTFAUCON_REJECTED:' + row['record'] + ':' + row['reason']
                    for row in montfaucon_rejected)
    montfaucon_valid = {lane: {M.digest(row) for row in rows} for lane, rows in montfaucon.items()}

    def existing(paths):
        return [os.path.join(root, p) for p in paths if os.path.exists(os.path.join(root, p))]

    fr = {}
    paths = existing(J["fr_fragments"])
    rows, more = read_jsonl(paths)
    problems += more
    for r in rows:  # later files win: output/ is the newest cumulative copy
        if r.get("kind") == "original_representation" and isinstance(r.get("instrument_id"), str):
            fr[r["instrument_id"]] = r.get("data") or {}
    used["fr-originals"] = len(fr) if paths else None

    paths = existing(J["opus_fragments"])
    rows, more = read_jsonl(paths)
    problems += more
    opus_text = {r["instrument_id"] for r in rows
                 if r.get("kind") == "original_representation" and isinstance(r.get("instrument_id"), str)}
    used["opus-media-match fragments"] = len(opus_text) if paths else None

    # Official compilations: {id: [data, ...]} (an order may be printed more than once).
    official = collections.defaultdict(list)
    for rel in J["official_compilation_fragments"]:
        job = rel.split("/")[1]
        paths = existing([rel])
        rows, more = read_jsonl(paths)
        problems += more
        ids = set()
        for r in rows:
            if job == 'montfaucon-page-check' and M.digest(r) not in montfaucon_valid['official']:
                problems.append('INVALID_MONTFAUCON_OFFICIAL_FRAGMENT')
                continue
            if r.get("kind") == "original_representation" and isinstance(r.get("instrument_id"), str):
                official[r["instrument_id"]].append(r.get("data") if isinstance(r.get("data"), dict) else {})
                ids.add(r["instrument_id"])
        used[job] = len(ids) if paths else None
    transcription = set()
    by_job = {}  # one job may publish several fragment files (app-executive-orders: live and archive lanes)
    for rel in J["compiled_transcription_fragments"]:
        job = rel.split("/")[1]
        paths = existing([rel])
        rows, more = read_jsonl(paths)
        problems += more
        ids = {r["instrument_id"] for r in rows
               if r.get("kind") == "original_representation" and isinstance(r.get("instrument_id"), str)}
        transcription |= ids
        if paths:
            by_job[job] = by_job.get(job, set()) | ids
        else:
            by_job.setdefault(job, None)
    for job, ids in by_job.items():
        used[f"{job} (lead only, never counted as the original)"] = len(ids) if ids is not None else None
    checked_replica = collections.defaultdict(list)
    for rel in J["checked_replica_fragments"]:
        job = rel.split("/")[1]
        paths = existing([rel])
        rows, more = read_jsonl(paths)
        problems += more
        ids = set()
        for r in rows:
            if job == 'montfaucon-page-check' and M.digest(r) not in montfaucon_valid['replica']:
                problems.append('INVALID_MONTFAUCON_REPLICA_FRAGMENT')
                continue
            if r.get("kind") == "original_representation" and isinstance(r.get("instrument_id"), str):
                checked_replica[r["instrument_id"]].append(r.get("data") if isinstance(r.get("data"), dict) else {})
                ids.add(r["instrument_id"])
        used[f"{job} (checked ProQuest replica: credits the text step, bytes ProQuest-dependent)"] = len(ids) if paths else None
    replica = set()
    for rel in J["archival_replica_fragments"]:
        job = rel.split("/")[1]
        paths = existing([rel])
        rows, more = read_jsonl(paths)
        problems += more
        ids = {r["instrument_id"] for r in rows
               if r.get("kind") == "original_representation" and isinstance(r.get("instrument_id"), str)}
        replica |= ids
        used[f"{job} (archival replica scan, lead only until a page check and a codebook grade)"] = len(ids) if paths else None

    # Working-text confirmations: the last line per instrument wins, later files (agent review) after earlier ones.
    confirmations, malformed_confirmations = {}, 0
    paths = existing(J["working_text_confirmations"])
    for path in paths:
        rows, more = read_jsonl([path])
        problems += more
        for r in rows:
            if isinstance(r, dict) and isinstance(r.get("instrument_id"), str):
                confirmations[r["instrument_id"]] = r
            else:
                malformed_confirmations += 1
    used["lachmann working-text confirmations (provisional text step only, never an original)"] = (
        len(confirmations) if paths else None)

    status_path = os.path.join(root, J["opus_status"])
    opus_status = None
    if os.path.exists(status_path):
        with open(status_path, encoding="utf-8", newline="") as fh:
            opus_status = {r["instrument_id"]: r for r in csv.DictReader(fh)}
    used["opus-media-match status"] = len(opus_status) if opus_status is not None else None

    paths = existing(J["ladder_sources"])
    rows, more = read_jsonl(paths)
    problems += more
    # A re-fetch counts only when its bytes match the hash Opus recorded (if it recorded one).
    ladder_found = {r["wanted_id"] for r in rows if r.get("wanted_id") and r.get("sha256")
                    and r.get("matches_expected_sha256") is not False}
    used["source-ladder"] = len(ladder_found) if paths else None

    # Opus originals still missing per order, from opus-media-match's re-fetch list.
    refetch_path = os.path.join(root, J["opus_refetch"])
    opus_missing = collections.defaultdict(set)
    if os.path.exists(refetch_path):
        rows, more = read_jsonl([refetch_path])
        problems += more
        for r in rows:
            for i in r.get("instrument_ids") or []:
                # same key as source-ladder's work item: the expected sha256, else the URL
                opus_missing[i].add("opus-refetch:" + (r.get("expected_sha256") or r.get("url") or ""))

    checker_path = os.path.join(root, J["checker"])
    checker = None
    if os.path.exists(checker_path):
        try:
            with open(checker_path, encoding="utf-8") as fh:
                checker = json.load(fh).get("by_instrument") or {}
        except (json.JSONDecodeError, AttributeError) as exc:
            problems.append(f"claim-checker PER_CLAIM.json unreadable: {exc}")
            checker = {}
    used["claim-checker"] = len(checker) if checker is not None else None
    search = load_machine_search(root, problems)
    used["machine later-source search"] = len(search["catalog"]) if search["complete"] else None
    return {"fr": fr, "opus_text": opus_text, "official": official, "transcription": transcription, "replica": replica,
            "checked_replica": checked_replica,
            "confirmations": confirmations, "malformed_confirmations": malformed_confirmations,
            "opus_status": opus_status, "ladder_found": ladder_found,
            "opus_missing": opus_missing, "search": search,
            "checker": checker, "used": used}, problems


def load_machine_search(root, problems):
    """Which orders the machines' later-source searches fully covered, and which they flagged.

    complete only when later-events read the whole OFR catalog and scanned the saved texts,
    and current-law scanned the whole U.S. Code and eCFR (not a sample)."""
    def js(key):
        try:
            with open(os.path.join(root, J[key]), encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError):
            return {}

    def ids(key):
        path = os.path.join(root, J[key])
        if not os.path.exists(path):
            return set()
        with open(path, encoding="utf-8", newline="") as fh:
            return {r["instrument_id"] for r in csv.DictReader(fh) if r.get("instrument_id")}

    le, cl = js("le_summary"), js("cl_summary")
    catalog = set()
    path = os.path.join(root, J["le_catalog"])
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as fh:
            catalog = {r["id"] for r in csv.DictReader(fh) if r.get("id") and r.get("post_cutoff") != "yes"}
    complete = (le.get("catalog_complete") is True and le.get("job_limit") is None
                and (le.get("text_documents_scanned") or 0) > 0
                and cl.get("sample_mode") is False and cl.get("job_limit") is None and bool(catalog))
    if catalog and not complete:
        problems.append("machine later-source search incomplete (later-events or current-law ran a sample); "
                        "the counterevidence step is not counted from it")
    dates = {k: (js(k).get("finished_utc") or "")[:10] for k in ("le_status", "cl_status")}
    return {"complete": complete, "catalog": catalog, "conflicts_le": ids("le_conflicts"),
            "conflicts_cl": ids("cl_conflicts"), "dates": dates,
            "texts": le.get("text_documents_scanned") or 0}


# Kean decision D-20261125-ofr-catalog-scope. The OFR catalog (federalregister.gov API v1, as read by later-events) begins
# at EO 7532 of 1937-01-08. An order numbered below that is outside its coverage: the catalog cannot have an entry, so
# "searched, none found" says nothing about later events. The catalog half of the search counts as complete for such an
# order only when jobs/ofr-catalog-search recorded, for it, a finished read of the whole catalog plus the coverage
# statement, AND the order has a later-source search the tracker accepts without the catalog. Today the only such search
# for a pre-1937 order is a filed claim whose counterevidence step passes the gate and claim-checker. An out-of-scope
# search never counts as evidence of no later events by itself.
FIRST_CATALOG_EO = 7532
OFR_SCOPE_FLAG = "OFR_CATALOG_OUT_OF_SCOPE_LATER_SOURCE_SEARCH_ACCEPTED"
OFR_SCOPE_BLOCKER = "NO_OFR_CATALOG_ENTRY_SEARCH_INCOMPLETE:OUT_OF_SCOPE_NO_ACCEPTED_LATER_SOURCE_SEARCH"
_SHA = re.compile(r"^[0-9a-f]{64}$")


def load_ofr_scope_records(root):
    """{instrument_id: row} for searched_complete_no_entry rows of jobs/ofr-catalog-search; {} when absent."""
    path = os.path.join(root, J["ofr_search_records"])
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8", newline="") as fh:
        return {r["instrument_id"]: r for r in csv.DictReader(fh)
                if r.get("instrument_id") and r.get("outcome") == "searched_complete_no_entry"}


def ofr_scope_proves_out_of_scope(i, row):
    """True when the order is numbered below the catalog's first entry and the record shows the catalog does not reach it."""
    m = re.match(r"\d+", i.split(":", 1)[-1])
    if not m or int(m.group()) >= FIRST_CATALOG_EO or not row:
        return False
    try:
        lowest = int(row.get("catalog_lowest_number") or "")
    except ValueError:
        return False
    hashes = [h for h in (row.get("page_sha256") or "").split(";")]
    return (lowest >= FIRST_CATALOG_EO and int(m.group()) < lowest
            and "1937" in (row.get("coverage_quote") or "")
            and bool(hashes) and all(_SHA.match(h) for h in hashes))


def ofr_scope_decision(i, row, later_source_ok):
    """(clears, blocker_or_None) for an order that is not in the catalog. Called only when it is not.

    clears needs BOTH the out-of-scope proof (a) and an accepted later-source search (b)."""
    if not ofr_scope_proves_out_of_scope(i, row):
        return False, None            # no record, or in-scope: the old code stands unchanged
    if later_source_ok:
        return True, None
    return False, OFR_SCOPE_BLOCKER


def machine_search_record(i, search):
    """Claim-shaped later_source_search entries for what the machines searched for this order."""
    n = i.split(":", 1)[1]
    d_le, d_cl = search["dates"].get("le_status") or "", search["dates"].get("cl_status") or ""
    return [
        {"repository": "Office of the Federal Register executive-order catalog (federalregister.gov API v1, 1937-2026)",
         "query_or_scope": f"editorial disposition notes on EO {n} and on every other catalogued order naming it "
                           "(jobs/later-events)", "checked_on": d_le},
        {"repository": f"project saved order texts ({search['texts']:,} documents, incl. every fr-originals official text)",
         "query_or_scope": f"revocation, amendment, supersession and reinstatement sentences naming EO {n} "
                           "(jobs/later-events)", "checked_on": d_le},
        {"repository": "U.S. Code release point 119-121 and eCFR as of 2026-10-14",
         "query_or_scope": f"every mention of EO {n} in current law (jobs/current-law)", "checked_on": d_cl},
    ]


def confirmation_rejection(c, index, root):
    """Keep text-step counting and claim-kit reuse on the same source-bound rule."""
    return W.confirmation_rejection(c, index, root)


def counting_confirmations(root, jobs, index):
    """({id: confirmation}, {reason: count}) after the exact-pin checks above."""
    counting, rejected = {}, collections.Counter()
    if jobs["malformed_confirmations"]:
        rejected["malformed_record_or_unknown_schema_or_method"] += jobs["malformed_confirmations"]
    for i, c in jobs["confirmations"].items():
        reason = confirmation_rejection(c, index, root)
        if reason:
            rejected[reason] += 1
        else:
            counting[i] = c
    return counting, dict(sorted(rejected.items()))


# Filed-claim rule for formal_revocation_after_earlier_cessation (TRACKER_FIX.md; Kean A-20261107-tracker-thesis-fix).
# Reads only claim fields; touches no status, step, blocker or count other than this one column.
EO_NUM_RE = re.compile(r"\b(?:EO|Executive\s+Orders?)(?:\s*Nos?\.?)?\s*:?\s*(\d{1,5}[A-Z]?)\b")


def is_date(s):
    try:
        return bool(s) and datetime.date.fromisoformat(s).isoformat() == s
    except ValueError:
        return False


def classify_mechanism(text):
    t = (text or "").lower()
    # Negated wording names a mechanism only to deny it ("not a revocation or supersession of EO 9278").
    t = re.sub(r"\b(not|no|neither|nor)\s+(a\s+|an\s+|the\s+)?(express\s+)?(revocation|supersession|revoked|superseded"
               r"|amendment|second end|end)\b[^;.)]*", " ", t)
    if re.search(r"strik|substitut|deletes? (this|the|item)|deletion|amendment by|^amend$|inserts? a different"
                 r"|to read as follows|amended to read", t):
        return "amendment_treated_as_end"
    if "implied" in t:
        return "implied_supersession"
    if re.search(r"revo|supersed|supersess|rescind|rescission", t):
        return "formal"
    if re.search(r"statut|joint res|s\.\s?j\.\s?res|act of congress|legislat|public law|pub\.\s?l", t):
        return "statutory"
    if re.search(r"own[_ -]terms|expir|sunset|fixed[_ ]term|fixed[_ ]period|until|single[_ ]day|fiscal|date[_ ]cap"
                 r"|cessation_date|of term|fixed[_ ]date|fixed[_ ]end|period", t):
        return "own_terms"
    if re.search(r"exhaust|perform|one[_ -]time|self[_ ]executing|dispositive|completed|successor appointed", t):
        return "exhaustion"
    if re.search(r"discontinu|terminat|lapse|abolish|ceased", t):
        return "termination_by_later_instrument_or_body_end"
    if "report" in t:
        return "report_deadline"
    return "other"


def v1_formal_after_cessation(claim):
    """The rule TRACKER_FIX.md proposes for v1 claims, using only the claim's own fields.

    True: the whole-order end is exact and is an own-terms, exhaustion, implied-supersession or termination end
    (not a revocation, and not a route an owner ruling keeps open), and the earliest instrument listed as an
    express revocation or supersession on every operative clause takes effect after that end, without naming a
    different order "as amended" instead of this one (TC09). False: the whole-order end is itself an express
    revocation or supersession, or the earliest such instrument takes effect on or before the end. None otherwise.
    """
    w = claim.get("whole_order_end") if isinstance(claim.get("whole_order_end"), dict) else None
    if not w or not is_date(w.get("date", "")):
        return None
    route = classify_mechanism(" ".join(str(w.get(k, "")) for k in ("mechanism", "mechanism_note", "mechanism_detail")))
    if route == "formal":
        return False
    if route not in ("own_terms", "exhaustion", "implied_supersession", "termination_by_later_instrument_or_body_end"):
        return None
    me = claim.get("instrument_id", "").split(":", 1)[-1]
    clauses = [c for c in claim.get("operative_clauses") or [] if isinstance(c, dict)]
    if not clauses:
        return None
    per = []
    for c in clauses:
        acts = {}
        for e in c.get("later_events") or []:
            if not isinstance(e, dict) or not is_date(str(e.get("effective_date", ""))):
                continue
            mech = " ".join(str(e.get(k, "")) for k in ("mechanism", "mechanism_detail"))
            if classify_mechanism(mech) != "formal":
                continue
            named = set(EO_NUM_RE.findall(mech)) - set(EO_NUM_RE.findall(str(e.get("actor", ""))))
            if "as amended" in mech.lower() and named and me not in named:
                continue  # revokes another (parent) order as amended, not this one by name
            for a in EO_NUM_RE.findall(str(e.get("actor", ""))) or [str(e.get("actor", ""))]:
                acts[a] = min(acts.get(a, "9999"), e["effective_date"])
        per.append(acts)
    common = set.intersection(*[set(a) for a in per])
    if not common:
        return None
    first = min(max(a[x] for a in per) for x in common)
    return first > w["date"]


def build(root, *, planning_closures=None):
    # In-memory counterfactuals only; ordinary jobs never supply this argument.
    if planning_closures is not None:
        allowed = set(STEP_NAMES)-{"provisional_status"}
        if any(not set(v) <= allowed for v in planning_closures.values()):
            raise ValueError("invalid planning closure; status cannot be assumed")
    sys.path.insert(0, os.path.join(root, P["claim_gate_dir"]))
    import claim_gate  # the project's own structural gate

    jobs, job_problems = load_job_outputs(root)
    ofr_scope = load_ofr_scope_records(root)

    universe = [r["id"] for r in read_csv(root, "universe") if r["included_in_bibliography"] == "1"]
    # Owner ruling R9 (2026-11-06): the census renamed EO:7933a to EO:7933A; the hash-pinned ledger and
    # older tables keep the historical spelling, so their keys are read through ID_ALIASES.
    canon = lambda i: ID_ALIASES.get(i, i)
    decided = {canon(r["instrument_id"]): r for r in read_csv(root, "decided")}
    causal = {canon(r["instrument_id"]): r for r in read_csv(root, "causal")}
    crosswalk = {canon(r["instrument_id"]): r for r in read_csv(root, "crosswalk")}
    custody = {canon(r["instrument_id"]): r for r in read_csv(root, "custody")}

    statute_ok = {(r["source_key"], r["instrument_id"]) for r in read_csv(root, "statute") if r["acquired_pdf_bytes"] == "yes"}

    def authority_key(a):
        # The Stage 20 queue spells one authority two ways ('USC::48 U.S.C. 863' and 'USC::48 U.S.C. 863)'); the
        # ladder merges them and records the clean spelling, so an unbalanced trailing parenthesis is dropped here.
        a = (a or "").strip()
        while a.endswith(")") and a.count(")") > a.count("("):
            a = a[:-1].rstrip()
        return a
    ladder_found_keys = {authority_key(a) for a in jobs["ladder_found"]}
    shared_missing = collections.defaultdict(list)  # order -> authorities not yet retrieved
    for r in read_csv(root, "shared"):
        retrieved = (r["source_already_retrieved"] == "yes" or (r["authority"], r["cited_in"]) in statute_ok
                     or authority_key(r["authority"]) in ladder_found_keys)
        if not retrieved:
            shared_missing[r["cited_in"]].append(r["authority"])
    shared_cited = {r["cited_in"] for r in read_csv(root, "shared")}

    media_linked = set()
    for r in read_csv(root, "media"):
        if r["association_grade"] not in ("no_case_specific_evidence", ""):
            media_linked.update(x.strip() for x in r["example_case_ids"].split("|") if x.strip())

    claim_rows, problems = read_jsonl(sorted(glob.glob(os.path.join(root, P["claims"]))))
    claims = {}
    for c in claim_rows:
        i = c.get("instrument_id")
        if isinstance(i, str):
            claims[i] = c  # later files and lines win
    # A negative source audit is an unresolved research conflict, never a human
    # review or a status change. It applies only to the exact audited claim.
    holds = load_source_audit_holds(root, claims, claim_gate, problems)
    exhausted, more = load_exhausted(root)
    problems += more + job_problems

    orders = []
    contested_rows = []  # R5: claims whose status disagrees with the provisional ledger
    machine_searched = set()
    working_index = W.Index(root)
    confirmed_texts, confirmation_rejections = counting_confirmations(root, jobs, working_index)
    for i in universe:
        d = decided.get(i)
        status = d["provisional_substantive_status"] if d else None
        steps, blockers = {}, collections.defaultdict(list)
        opus_media_note = ""
        skipped_witness_flag_mode = W.skipped_witness_mode(root) == "flag"
        claim = claims.get(i)
        recheck_flags = []
        working_errors, dependent_texts = W.policy(claim, root, working_index, recheck_flags) if claim else ([], [])
        factual_errors = F.claim_errors(claim, root) if claim else []
        policy_errors = working_errors + factual_errors
        gate_errors = claim_gate.validate_claim(claim, expected_status=status) if claim else None
        claim_steps_failing = {step_for_gate_error(e) for e in gate_errors or []}
        if "operative_clauses_empty" in (gate_errors or []):
            # The gate stops at an empty clause list without checking the ending,
            # savings or later search, so none of those can count.
            claim_steps_failing |= {"clause_inventory", "ending_or_current_basis", "savings_residuals", "counterevidence"}

        # A claim step counts only when the gate passes it AND claim-checker has
        # passed that step for this exact version of the claim.
        check = (jobs["checker"] or {}).get(i) if claim else None
        checked_current = bool(check) and check.get("claim_sha256") == claim_gate.claim_sha(claim)

        def from_claim(step):
            if claim is None or step in claim_steps_failing or policy_errors:
                return False
            return checked_current and bool((check.get("steps_checker_passed") or {}).get(step))

        def claim_blocker(step, default_code):
            if claim is None:
                return default_code
            if step in claim_steps_failing:
                return f"CLAIM_INCOMPLETE:{step}"
            return f"CLAIM_CHECK_FAILED:{step}" if checked_current else "CLAIM_NOT_YET_CHECKED"

        # 1. provisional status
        steps["provisional_status"] = status in ("yes", "no")
        if not steps["provisional_status"]:
            blockers["provisional_status"].append("NO_PROVISIONAL_STATUS")

        # 2. original text
        cq, cx, cu = causal.get(i, {}), crosswalk.get(i, {}), custody.get(i, {})
        fr = jobs["fr"].get(i)
        official = jobs["official"].get(i, [])
        saved = (cq.get("locally_preserved_primary_representation") == "1"
                 or cu.get("custody_state", "").startswith("PDF_BYTES_CAPTURED")
                 or (fr is not None and fr.get("needs_page_check") is False)
                 # same rule as fr-originals: a find the job itself did not flag for a page check
                 or any(o.get("needs_page_check") is False for o in official)
                 or i in jobs["opus_text"])
        # Photius P4: a checked ProQuest replica credits the step when nothing else does; the row says so.
        replica_credit = (not saved) and any(o.get("needs_page_check") is False for o in jobs.get("checked_replica", {}).get(i, []))
        saved = saved or replica_credit
        steps["original_text"] = saved or from_claim("original_text")
        text_provisional = None  # the counting confirmation that makes the text step provisional
        flags = [REPLICA_FLAG] if replica_credit else []  # informational, never blockers
        if not steps["original_text"]:
            if fr is not None or official:
                blockers["original_text"].append("ORIGINAL_FOUND_NEEDS_PAGE_CHECK")
            elif cx.get("selected_literal_URL"):
                blockers["original_text"].append("OFFICIAL_URL_KNOWN_NOT_DOWNLOADED")
            else:
                blockers["original_text"].append("NO_OFFICIAL_SOURCE_LOCATED")
            if i in jobs["transcription"]:
                # Only a compiled transcription (Richardson, APP) was found: a lead to the original, not the original.
                blockers["original_text"].append("ONLY_COMPILED_TRANSCRIPTION_FOUND")
            if i in jobs["replica"]:
                # A ProQuest replica scan is on file: a person must compare its pages before the codebook can grade it.
                blockers["original_text"].append("ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK")
            # Owner ruling 2026-10-31: before any claim exists, a counting standalone confirmation of a working
            # text lets the step be provisional when only the lead blockers stand in the way. It is not an original.
            if (claim is None and i in confirmed_texts
                    and set(blockers["original_text"]) <= PROVISIONAL_CLEARABLE_BLOCKERS
                    and set(blockers["original_text"]) & PROVISIONAL_LEAD_BLOCKERS):
                text_provisional = confirmed_texts[i]
                steps["original_text"] = True  # satisfied for readiness and step counts; shown as `provisional`
                blockers.pop("original_text", None)
                flags.append(PROVISIONAL_FLAG)

        # 3-6. need a claim (partial claims light up the steps they satisfy)
        for step, code in (
            ("clause_inventory", "NO_CLAUSE_INVENTORY"),
            ("ending_or_current_basis", "CURRENT_BASIS_UNPROVED" if status == "yes" else "FIRST_END_UNPROVED"),
            ("savings_residuals", "SAVINGS_RESIDUALS_NOT_CLOSED"),
            ("counterevidence", "LATER_SOURCE_SEARCH_NOT_RECORDED"),
        ):
            steps[step] = from_claim(step)
            if step == "counterevidence" and not steps[step] and status:
                # The machines' bounded searches count when they covered the order and found nothing contrary.
                srch = jobs["search"]
                flagged = [name for name, ids_ in (("later-events", srch["conflicts_le"]),
                                                   ("current-law", srch["conflicts_cl"])) if i in ids_]
                if srch["complete"] and i in srch["catalog"] and not flagged:
                    steps[step] = True
                    machine_searched.add(i)
                    continue
                if flagged:
                    code = "MACHINE_SEARCH_FOUND_CONTRARY_LEAD:" + "+".join(flagged)
                elif srch["complete"]:
                    code = "NO_OFR_CATALOG_ENTRY_SEARCH_INCOMPLETE"
                    clears, scope_code = ofr_scope_decision(i, ofr_scope.get(i), from_claim(step))
                    if clears:  # out of scope (a) and a claim-based later-source search accepted (b)
                        steps[step] = True
                        flags.append(OFR_SCOPE_FLAG)
                        continue
                    code = scope_code or code
            if not steps[step] and status:  # unresearched orders are blocked by status alone
                blockers[step].append(claim_blocker(step, code))
        if int(cq.get("quarantined_relationship_count") or 0):
            steps["counterevidence"] = False
            machine_searched.discard(i)  # its search record must not claim "no open conflicts"
            blockers["counterevidence"].append("QUARANTINED_RELATIONSHIP_CONFLICT")

        # 7. shared sources (only orders that cite one)
        if i in shared_cited:
            steps["shared_sources"] = not shared_missing.get(i)
            for a in shared_missing.get(i, []):
                blockers["shared_sources"].append(f"SHARED_SOURCE_NOT_RETRIEVED:{a}")

        # 8. Opus media (Opus cases only). Empty historical matching sets are
        # optional under the owner's current campaign instruction, but only after
        # the unchanged claim independently satisfies every required evidence role.
        if d and d["decision_origin"].startswith("opus"):
            ms = (jobs["opus_status"] or {}).get(i) or {}
            independently_complete = (
                checked_current and not gate_errors and not policy_errors and i not in holds
                and all(steps.values()) and check.get("gate_passed") is True
                and check.get("all_checks_passed") is True and check.get("mechanical_result") == "pass"
                and all((check.get("steps_checker_passed") or {}).get(s) is True
                        for s in CLAIM_EVIDENCE_STEPS)
            )
            if (independently_complete and not jobs["opus_missing"].get(i)
                    and empty_opus_matching_set(ms, claim)):
                opus_media_note = ("Not applicable: historical Opus records cite no media; "
                                   "the exact current claim independently passes required evidence checks. "
                                   "No media matched or search exhausted.")
            else:
                if jobs["opus_status"] is None:  # opus-media-match has not run: older audit
                    steps["opus_media"] = i in media_linked
                    if not steps["opus_media"]:
                        blockers["opus_media"].append("OPUS_MEDIA_NOT_MATCHED_TO_ORDER")
                else:
                    # Done only when every medium the Opus records cite is resolved.
                    ms = jobs["opus_status"].get(i) or {}
                    missing = jobs["opus_missing"].get(i, set())
                    refetched_all = bool(missing) and missing <= jobs["ladder_found"]
                    steps["opus_media"] = ms.get("all_cited_media_resolved") == "yes" or (
                        refetched_all and str(ms.get("ambiguous_members") or "0") == "0"
                        and ms.get("media_gap") in ("cited_files_not_packaged", "originals_not_in_companion"))
                    if not steps["opus_media"]:
                        gap = ms.get("media_gap", "")
                        if gap in OPUS_GAP_BLOCKER:
                            blockers["opus_media"].append(OPUS_GAP_BLOCKER[gap])
                        elif ms.get("media_status") == "ambiguous_only":
                            blockers["opus_media"].append("OPUS_MEDIA_MATCH_AMBIGUOUS")
                        elif ms.get("media_status") == "unique_supported":
                            blockers["opus_media"].append("OPUS_MEDIA_PARTLY_RESOLVED")
                        else:
                            blockers["opus_media"].append("OPUS_MEDIA_NOT_MATCHED_TO_ORDER")
        # Exhausted steps count as machine-finished.
        exhausted_steps = []
        gaps = claim.get("unresolved_material_gaps") if claim else None
        exhaustion_disclosed = (isinstance(gaps, list) and bool(gaps)
                                and all(isinstance(g, str) and g.strip() for g in gaps))
        for step, rec in exhausted.get(i, {}).items():
            if step in steps and not steps[step]:
                if not exhaustion_disclosed:
                    blockers[step].append("EXHAUSTION_GAP_NOT_DISCLOSED_IN_CLAIM")
                    continue
                steps[step] = True
                blockers.pop(step, None)
                exhausted_steps.append(step)

        # Research planning assumptions do not create receipts, claims or exhaustion.
        # Retain claim-level gates and source-audit holds in the real readiness logic.
        if planning_closures is not None:
            for step in planning_closures.get(i, ()):
                if step in steps:
                    steps[step] = True
                    blockers.pop(step, None)

        claim_level = [e for e in gate_errors or [] if step_for_gate_error(e) is None]
        claim_level += policy_errors
        complete_claim = claim is not None and not gate_errors and not policy_errors
        # An exhausted step may leave its gap listed in the claim; nothing else may fail.
        exhausted_ok = (exhaustion_disclosed and bool(exhausted_steps)
                        and set(claim_level) <= {"unresolved_material_gaps"})
        ready = all(steps.values()) and (complete_claim or exhausted_ok) and not policy_errors
        if working_errors:
            blockers['original_text'].append('WORKING_TEXT_REVIEW_OR_DISCLOSURE_REQUIRED')
        if factual_errors:
            blockers['counterevidence'].append('FACTUAL_EVENT_REVALIDATION_REQUIRED')
        # Owner ruling R5 (2026-11-06): a claim may contest the ledger's status. That is a blocker, not a
        # gate failure; the ledger is unchanged until an owner-merged pull request resolves it.
        contested = claim is not None and claim_gate.status_contested(claim, status)
        if contested:
            # The ending step is judged against the ledger's status, so a contesting claim does not fill it.
            ready = False
            steps["ending_or_current_basis"] = False
            blockers["ending_or_current_basis"] = ["STATUS_CONTESTED"]
            contested_rows.append({"instrument_id": i, "ledger_status": status,
                                   "claimed_status": claim.get("whole_order_status"),
                                   "claim_sha256": claim_gate.claim_sha(claim)})
        # Schema v2 (R2): an end bounded only by a later formal disposition (date_kind not_later_than,
        # first_cause unresolved) records what the evidence shows but does not establish the first end.
        v2 = claim is not None and claim.get("schema") == getattr(claim_gate, "SCHEMA_V2", None)
        whole_end = claim.get("whole_order_end") if claim is not None and isinstance(claim.get("whole_order_end"), dict) else {}
        end_kind = whole_end.get("date_kind", "exact" if whole_end else "") if v2 else ("exact" if whole_end else "")
        bounded = v2 and (end_kind == "not_later_than" or any(
            isinstance(c, dict) and isinstance(c.get("first_end"), dict) and c["first_end"].get("date_kind") == "not_later_than"
            for c in claim.get("operative_clauses") or []))
        if bounded and not gate_errors:
            ready = False
            steps["ending_or_current_basis"] = False
            blockers["ending_or_current_basis"].append("FIRST_END_UNRESOLVED")
        if v2 and hasattr(claim_gate, "derived"):
            later_formal = claim_gate.derived(claim)["formal_revocation_after_earlier_cessation"]
        elif claim is not None and not gate_errors and not contested:
            later_formal = v1_formal_after_cessation(claim)
        else:
            later_formal = None
        text_only_custody = claim is not None and (
            claim.get(W.CUSTODY_TEXT_ONLY_KEY) is not None
            or (checked_current and check.get("text_evidence_tier") == W.CUSTODY_TEXT_ONLY_GRADE))
        if i in holds:
            ready = False
            steps['counterevidence'] = False
            machine_searched.discard(i)
            if 'counterevidence' in exhausted_steps:
                exhausted_steps.remove('counterevidence')
            blockers['counterevidence'].append('OPEN_SOURCE_AUDIT:'+holds[i]['claim_sha256'][:12])
        orders.append({
            "instrument_id": i,
            **({"planning_only": True, "assumed_steps": "|".join(sorted(planning_closures.get(i, ())))} if planning_closures is not None else {}),
            "provisional_status": status or "",
            "decision_origin": d["decision_origin"] if d else "",
            "steps_applicable": len(steps),
            "steps_done": sum(steps.values()),
            "ready_for_human_review": "yes" if ready else "no",
            "ready_tier": ("machine_exhausted" if exhausted_steps else "complete_claim") if ready else "",
            "exhausted_steps": "|".join(exhausted_steps),
            "claim_present": "yes" if claim else "no",
            # D-20261125-custody-text-only: a claim that cites a source resting on held text alone (disclosed in the
            # claim, or so graded by the checker for this exact claim) is its own tier; it never upgrades to
            # original_supported.
            "text_evidence_tier": (W.CUSTODY_TEXT_ONLY_GRADE if text_only_custody
                                   else "transcription_dependent" if dependent_texts or text_provisional
                                   else ("original_supported" if steps['original_text'] else "missing")),
            "original_copy_replacement_required": "yes" if dependent_texts or text_provisional else "no",
            "quotation_recheck_required": "yes" if dependent_texts or text_provisional else "no",
            "informational_flags": "|".join(flags),
            "provisional_text_grade": text_provisional["grade"] if text_provisional else "",
            "provisional_text_method": text_provisional["method"] if text_provisional else "",
            "provisional_text_sha256": text_provisional["text_sha256"] if text_provisional else "",
            "working_text_policy_errors": "|".join(working_errors),
            # Gutenberg: present only under the owner's skipped-witness switch ("flag"), so default outputs are unchanged.
            **({"working_text_recheck_flags": "|".join(dict.fromkeys(recheck_flags))}
               if skipped_witness_flag_mode else {}),
            "factual_event_policy_errors": "|".join(factual_errors),
            "claim_record_errors": "|".join(claim_level),
            "opus_media_applicability_note": opus_media_note,
            "claim_schema": claim.get("schema", "") if claim is not None else "",
            "status_contested": "yes" if contested else "no",
            "whole_end_date_kind": end_kind,
            "formal_revocation_after_earlier_cessation": {True: "yes", False: "no"}.get(later_formal, ""),
            "blockers": "|".join(b for s in STEP_NAMES for b in blockers.get(s, [])),
            **{f"step_{s}": (("provisional" if s == "original_text" and text_provisional else "done")
                             if steps[s] else "open") if s in steps else "n/a" for s in STEP_NAMES},
        })
    build.job_outputs_used = jobs["used"]
    build.contested = contested_rows
    build.confirmation_rejections = confirmation_rejections
    build.confirmations_counting = len(confirmed_texts)
    build.machine_search = {i: machine_search_record(i, jobs["search"]) for i in sorted(machine_searched)}
    return orders, problems


def load_source_audit_holds(root, claims, gate, problems):
    """Fail closed on damaged audit evidence; a corrected claim needs a fresh audit.

    The old hold remains visible as stale when the exact claim changes. This
    function cannot approve a claim, alter any step or certify a legal finding.
    """
    from pathlib import Path
    base=Path(root).resolve()
    path=base/'research/readiness/SOURCE_AUDIT_HOLDS.jsonl'
    if not path.exists():return {}
    result={}
    for number, line in enumerate(path.read_text('utf-8').splitlines(),1):
        if not line.strip():continue
        row=json.loads(line)
        if row.get('schema')!='eo-source-audit-hold/v1' or row.get('state')!='unresolved' or not row.get('reason'):
            raise ValueError(f'invalid source-audit hold at line {number}')
        review=(base/row['review_path']).resolve()
        if not review.is_relative_to(base) or hashlib.sha256(review.read_bytes()).hexdigest()!=row['review_sha256']:
            raise ValueError(f'missing, unsafe or changed source-audit evidence at line {number}')
        iid=row['instrument_id']
        if iid not in claims or gate.claim_sha(claims[iid])!=row['claim_sha256']:
            problems.append(f'STALE_SOURCE_AUDIT_HOLD:{iid}: reconcile changed claim with {row["review_path"]}')
            continue
        result[iid]=row
    return result


def summarise(orders, problems):
    total = len(orders)
    decided = [o for o in orders if o["provisional_status"]]
    ready = [o for o in orders if o["ready_for_human_review"] == "yes"]

    blocker_orders = collections.Counter()  # all orders
    blocker_decided = collections.Counter()  # orders with a provisional status
    shared = collections.Counter()
    for o in orders:
        seen = set()
        for b in o["blockers"].split("|") if o["blockers"] else []:
            code = b.split(":", 1)[0]
            if code not in seen:
                blocker_orders[code] += 1
                blocker_decided[code] += bool(o["provisional_status"])
                seen.add(code)
            if code == "SHARED_SOURCE_NOT_RETRIEVED":
                shared[b.split(":", 1)[1]] += 1

    step_done = {s: sum(o[f"step_{s}"] == "done" for o in decided) for s in STEP_NAMES}
    step_applicable = {s: sum(o[f"step_{s}"] != "n/a" for o in decided) for s in STEP_NAMES}
    ladder = collections.Counter((o["steps_done"], o["steps_applicable"]) for o in decided)
    # `done` means done by an original (or a claim); a provisional text step is counted apart, yet it is a satisfied
    # step in steps_done and decided_by_steps_done.
    provisional_decided = sum(o["step_original_text"] == "provisional" for o in decided)

    # Actions that clear one blocker for many orders at once.
    unlocks = [
        {"action": "Run one bulk download of the official links already found (Stage 21 crosswalk)",
         "kind": "machine_job", "orders_unblocked": blocker_orders["OFFICIAL_URL_KNOWN_NOT_DOWNLOADED"], "blocker": "OFFICIAL_URL_KNOWN_NOT_DOWNLOADED"},
        {"action": "Match the 496 Opus evidence images to orders by their contents (opus-media-match)",
         "kind": "machine_job", "orders_unblocked": blocker_orders["OPUS_MEDIA_NOT_MATCHED_TO_ORDER"], "blocker": "OPUS_MEDIA_NOT_MATCHED_TO_ORDER"},
        {"action": "Re-fetch the PDFs Opus downloaded but left out of its release: add their URLs to research/readiness/FETCH_QUEUE.jsonl",
         "kind": "machine_job", "orders_unblocked": blocker_orders["OPUS_MEDIA_REFETCH_NEEDED"], "blocker": "OPUS_MEDIA_REFETCH_NEEDED"},
        {"action": "Check the page location of fr-originals and official-compilation finds marked medium/low confidence",
         "kind": "agent_check", "orders_unblocked": blocker_orders["ORIGINAL_FOUND_NEEDS_PAGE_CHECK"], "blocker": "ORIGINAL_FOUND_NEEDS_PAGE_CHECK"},
        {"action": "Fetch an official original for orders held only as a compiled transcription (Richardson, APP): "
                   "orders from 1936 on were printed in the Federal Register (fr-originals / source-ladder route); "
                   "earlier ones need an official compilation or archival copy",
         "kind": "machine_job", "orders_unblocked": blocker_orders["ONLY_COMPILED_TRANSCRIPTION_FOUND"],
         "blocker": "ONLY_COMPILED_TRANSCRIPTION_FOUND"},
        {"action": "Compare the ProQuest replica scan's pages with the order (pinakes-proquest-ingest ORDERS.csv, texts/) and "
                   "use the scan as provisional working text under the 2026-10-21 owner rulings (proquest-request, "
                   "transcription-as-text), disclosed and rechecked against an original when one is held",
         "kind": "agent_check", "orders_unblocked": blocker_orders["ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK"],
         "blocker": "ARCHIVAL_REPLICA_FOUND_NEEDS_PAGE_CHECK"},
        {"action": "Settle ambiguous Opus media matches (MATCHES.csv rows graded ambiguous)",
         "kind": "agent_check", "orders_unblocked": blocker_orders["OPUS_MEDIA_MATCH_AMBIGUOUS"], "blocker": "OPUS_MEDIA_MATCH_AMBIGUOUS"},
        {"action": "Run claim-checker on the newest claims (it reruns on every claims change and daily)",
         "kind": "machine_job", "orders_unblocked": blocker_orders["CLAIM_NOT_YET_CHECKED"], "blocker": "CLAIM_NOT_YET_CHECKED"},
    ] + [
        {"action": f"Retrieve shared source {a}", "kind": "one_source", "orders_unblocked": n, "blocker": f"SHARED_SOURCE_NOT_RETRIEVED:{a}"}
        for a, n in shared.most_common()
    ]
    unlocks = sorted((u for u in unlocks if u["orders_unblocked"]), key=lambda u: -u["orders_unblocked"])

    return {
        "orders_total": total,
        "orders_with_provisional_status": len(decided),
        "ready_for_human_review": len(ready),
        # R5 and schema v2 (Justinian 2026-11-06): contests and bounded ends, reported, never counted as ready.
        "status_contested": sum(1 for o in orders if o.get("status_contested") == "yes"),
        "claims_by_schema": dict(collections.Counter(o["claim_schema"] for o in orders if o.get("claim_schema"))),
        "whole_end_date_kind": dict(collections.Counter(o["whole_end_date_kind"] for o in orders if o.get("whole_end_date_kind"))),
        "formal_revocation_after_earlier_cessation": sum(1 for o in orders if o.get("formal_revocation_after_earlier_cessation") == "yes"),
        "ready_by_tier": dict(collections.Counter(o["ready_tier"] for o in ready)),
        "ready_by_text_evidence_tier": dict(collections.Counter(o.get("text_evidence_tier", "unknown") for o in ready)),
        "original_replacement_obligations": sum(o.get("original_copy_replacement_required") == "yes" for o in orders),
        "quotation_recheck_obligations": sum(o.get("quotation_recheck_required") == "yes" for o in orders),
        "human_verified": "not counted here; see the Stage 19 tracker",
        "opus_media_not_applicable": sorted(o["instrument_id"] for o in orders
                                            if o.get("opus_media_applicability_note")),
        "text_step_provisional_working_text": sum(o["step_original_text"] == "provisional" for o in orders),
        "text_step_from_checked_replica": sum(REPLICA_FLAG in (o.get("informational_flags") or "") for o in orders),
        "working_text_confirmations_counting": getattr(build, "confirmations_counting", 0),
        "rejected_working_text_confirmations": getattr(build, "confirmation_rejections", {}),
        "step_done_among_decided": {s: {"done": step_done[s], "applicable": step_applicable[s],
                                        **({"provisional": provisional_decided} if s == "original_text" else {})}
                                    for s in STEP_NAMES},
        "decided_by_steps_done": {f"{k[0]}/{k[1]}": v for k, v in sorted(ladder.items())},
        "orders_blocked_by": dict(blocker_orders.most_common()),
        "decided_orders_blocked_by": dict(blocker_decided.most_common()),
        "shared_unlocks": unlocks,
        "input_problems": problems,
    }


def pct(n, d):
    return f"{100 * n / d:.1f}%" if d else "n/a"


UNNUMBERED_SUMMARY = "jobs/domesday-register/output/UNNUMBERED_SUMMARY.json"


def unnumbered_fields(root, numbered_total):
    """The second denominator (owner ruling R10). The numbered series is the census universe, unchanged. The unnumbered
    series is reported as a lower-bound count with an interval for its total, read from the domesday-register's
    committed output when it exists. The domesday-register runs after this job, so this reads the previous run."""
    out = {"numbered_series_orders": numbered_total, "unnumbered_series_observed": None,
           "unnumbered_series_estimate_95": None}
    path = os.path.join(root, UNNUMBERED_SUMMARY)
    try:
        with open(path, encoding="utf-8") as fh:
            u = json.load(fh)
        est = u.get("unnumbered_series_estimate_95")
        if isinstance(u.get("unnumbered_series_observed"), int):
            out["unnumbered_series_observed"] = u["unnumbered_series_observed"]
            if isinstance(est, list) and len(est) == 2 and all(isinstance(x, (int, float)) for x in est):
                out["unnumbered_series_estimate_95"] = list(est)
    except (OSError, ValueError):
        pass
    return out


def unnumbered_line(s):
    obs, est = s.get("unnumbered_series_observed"), s.get("unnumbered_series_estimate_95")
    if obs is None:
        return ("Unnumbered series (class catalogued_unnumbered, a separate denominator): not measured yet; "
                f"`{UNNUMBERED_SUMMARY}` is missing.")
    tail = f"; estimated total {est[0]:,.0f} to {est[1]:,.0f} (95% interval)" if est else ""
    return (f"Unnumbered series (class catalogued_unnumbered, a separate denominator, no readiness count): "
            f"{obs:,} identities observed, a lower bound{tail}. Not part of the numbered-series proportion above.")


LEAN_SUMMARY = "research/lean-dossiers/SUMMARY.json"


def lean_fields(root):
    """Owner request 2026-12-01: lean status dossiers, a separate and narrower count.

    A lean dossier is a one-sentence status claim for the cutoff with a verbatim supporting quote from a
    held, hashed source and a mechanical check that the quote is in that source. It is not a
    full-lifecycle dossier, it does not change ready_for_human_review, and it is not human-certified.
    """
    p = os.path.join(root, LEAN_SUMMARY)
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    return {"lean_status_dossiers": {k: d.get(k) for k in (
        "lean_dossiers", "by_tier", "by_status", "of_which_gap_orders", "of_which_tracker_ready_already",
        "lean_or_tracker_ready", "disagree_with_web_call", "human_certified", "definition")}}


def lean_line(s):
    d = s.get("lean_status_dossiers")
    if not d:
        return f"Lean status dossiers: not built yet (`{LEAN_SUMMARY}` is missing)."
    total = s["orders_total"]
    return (f"**Lean status dossiers (owner request 2026-12-01): {d['lean_dossiers']:,} of {total:,} orders "
            f"({pct(d['lean_dossiers'], total)}); with the full-lifecycle ready orders, {d['lean_or_tracker_ready']:,} "
            f"({pct(d['lean_or_tracker_ready'], total)}) have one or the other.** A lean dossier is a one-sentence status claim "
            f"with a verbatim quote checked against a held source (`research/lean-dossiers/`); it is narrower than the "
            f"full-lifecycle count above. Human-certified: 0.")


def generation_id():
    """Justinian 2026-11-06: the runner's id for this execution (run token + input manifest sha256).

    SUMMARY.json, TRACKER.md, READINESS_BY_ORDER.csv and the runner's STATUS.json carry the same
    value, so a reader (daily-digest) can refuse files that come from different executions. A run
    outside the runner is labelled local and never matches a published STATUS.json.
    """
    return os.environ.get("JOB_GENERATION_ID") or "local-unpublished"


def write_outputs(out, orders, summary, inputs):
    os.makedirs(out, exist_ok=True)
    generation = generation_id()
    orders = [{**row, "generation_id": generation} for row in orders]
    # Claim-shaped later_source_search for each order the machines' searches completed;
    # agents copy it into the order's claim (claim-drafts and case-bundles can merge it).
    with open(os.path.join(out, "MACHINE_LATER_SEARCH.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
        for i, rec in getattr(build, "machine_search", {}).items():
            fh.write(json.dumps({"instrument_id": i, "later_source_search": rec, "open_conflicts": [],
                                 "produced_by": "readiness-tracker"}, sort_keys=True) + "\n")
    with open(os.path.join(out, "READINESS_BY_ORDER.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(orders[0]))
        w.writeheader()
        w.writerows(orders)
    # R5: every claim that contests the provisional ledger (instrument, ledger status, claimed status, claim sha).
    with open(os.path.join(out, "CONTESTED.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["instrument_id", "ledger_status", "claimed_status", "claim_sha256"])
        w.writeheader()
        w.writerows(getattr(build, "contested", []))
    with open(os.path.join(out, "SHARED_UNLOCKS.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["orders_unblocked", "kind", "action", "blocker"])
        w.writeheader()
        w.writerows(summary["shared_unlocks"])
    summary = {**summary, "generation_id": generation, "inputs": inputs}
    with open(os.path.join(out, "SUMMARY.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")

    s, total, dec = summary, summary["orders_total"], summary["orders_with_provisional_status"]
    lines = [
        "# Readiness tracker",
        "",
        f"**Numbered series: ready for human review {s['ready_for_human_review']:,} of {total:,} orders ({pct(s['ready_for_human_review'], total)})**",
        "",
        lean_line(s),
        "",
        unnumbered_line(s),
        "",
        f"Generation: `{generation}` (the same id is in SUMMARY.json, READINESS_BY_ORDER.csv and STATUS.json).",
        "",
        "An order is ready when the machines have finished every step it needs: each step is backed by a saved",
        "source or a claim that passes the Stage 19 claim gate, or is recorded as searched to the end in",
        "`research/readiness/EXHAUSTED.jsonl`. Human verification is a later, separate count.",
        "",
        f"Orders with a provisional YES/NO status: {dec:,}. The other {total - dec:,} have not been researched yet.",
        "",
        f"Ready by text evidence: {s['ready_by_text_evidence_tier']}. Provisional working texts do not authenticate originals.",
        f"Outstanding original replacement obligations: {s['original_replacement_obligations']:,}; quotation rechecks: {s['quotation_recheck_obligations']:,}. These remain work after readiness.",
        "",
        f"Text step provisional on a confirmed working text (separate from `done`, never an original; owner ruling 2026-10-31): {s['text_step_provisional_working_text']:,}. "
        f"Confirmations rejected: {s['rejected_working_text_confirmations'] or 'none'}.",
        "",
        "## Steps finished (orders with a provisional status)",
        "",
        "| Step | Done | Of | Share |",
        "|---|---:|---:|---:|",
    ]
    for name, label in STEPS:
        st = s["step_done_among_decided"][name]
        lines.append(f"| {label} | {st['done']:,} | {st['applicable']:,} | {pct(st['done'], st['applicable'])} |")
    lines += ["", "## Do these first: one action, many orders", "",
              "| Orders unblocked | Kind | Action |", "|---:|---|---|"]
    for u in s["shared_unlocks"][:25]:
        lines.append(f"| {u['orders_unblocked']:,} | {u['kind'].replace('_', ' ')} | {u['action']} |")
    if len(s["shared_unlocks"]) > 25:
        lines.append(f"| | | ...and {len(s['shared_unlocks']) - 25} more in `SHARED_UNLOCKS.csv` |")
    lines += ["", "## What blocks orders", "", "| Blocker | Orders with a status | All orders |", "|---|---:|---:|"]
    for code, n in s["orders_blocked_by"].items():
        lines.append(f"| `{code}` | {s['decided_orders_blocked_by'].get(code, 0):,} | {n:,} |")
    lines += ["", "## How to move an order forward", "",
              "- Add or extend its claim in `research/readiness/claims/*.jsonl` (format: `research/stage19/CLAIM_SCHEMA.md`).",
              "  Partial claims count: each step lights up once its part passes the gate and claim-checker.",
              "- Start from the order's draft in `jobs/claim-drafts/output/` (see `jobs/claim-drafts/AGENT_GUIDE.md`).",
              "- Need a source? Add it to `research/readiness/FETCH_QUEUE.jsonl`; source-ladder fetches it.",
              "- If a step cannot be finished by machine, add a line to `research/readiness/EXHAUSTED.jsonl` with",
              "  `instrument_id`, `step`, `searched` (list of repositories and queries), `recorded_by`, `recorded_on`.",
              f"- Step names: {', '.join(f'`{n}`' for n in STEP_NAMES)}.",
              "- Per-order detail is in `READINESS_BY_ORDER.csv`."]
    used = inputs.get("job_outputs_used", {})
    if used:
        lines += ["", "## Job outputs read", ""] + [
            f"- {job}: {'not run yet' if n is None else f'{n:,}'}" for job, n in used.items()]
    candidate = s.get("historical_census_candidates_OUTSIDE_DENOMINATOR")
    if candidate:
        lines += ["", "## Historical census candidates — separate from the 14,972 working identities", "",
          f"- Distinct LOC catalog item candidates: {candidate['distinct_LOC_item_ID_candidates']:,} (not yet admitted).",
          f"- LOC item transcripts obtained: {candidate['LOC_transcribed_items']:,}.",
          f"- LOC items with retained original-page images: {candidate['LOC_items_with_original_page_images']:,}.",
          f"- Lord indexed date-row appearances awaiting identity authentication: {candidate['Lord_index_appearances_UNAUTHENTICATED']:,}, including {candidate['Lord_19c_gap_appearances']:,} nineteenth-century gap leads.",
          "**Newly admitted EOs: 0.** Catalog data and manuscripts need independent signer, authority, duplicate and legal inclusion review.",
          "See jobs/census-candidates/output/CENSUS_READINESS.md and ITEM_CANDIDATES.csv."]
    if s["input_problems"]:
        lines += ["", "## Input problems", ""] + [f"- {p}" for p in s["input_problems"]]
    with open(os.path.join(out, "TRACKER.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    root, out = os.environ.get("REPO_ROOT", "."), os.environ.get("OUTPUT_DIR", "readiness-output")
    orders, problems = build(root)
    summary = summarise(orders, problems)
    summary.update(unnumbered_fields(root, summary["orders_total"]))
    summary.update(lean_fields(root))
    # The early rangers survey potential *new* identities outside the existing
    # 14,972 working bibliography. They must NEVER be added to order metrics.
    census_file = os.path.join(root, "jobs/census-candidates/output/SUMMARY.json")
    if os.path.isfile(census_file):
        with open(census_file, encoding="utf-8") as f:
            candidate_metrics = json.load(f)
        summary["historical_census_candidates_OUTSIDE_DENOMINATOR"] = {
            "distinct_LOC_item_ID_candidates": candidate_metrics["distinct_LOC_item_ID_candidates"],
            "LOC_transcribed_items": candidate_metrics["items_with_LOC_XML_transcript"],
            "LOC_items_with_original_page_images": candidate_metrics["items_with_saved_original_pages"],
            "Lord_index_appearances_UNAUTHENTICATED": candidate_metrics["Lord_index_appearances_UNAUTHENTICATED"],
            "Lord_19c_gap_appearances": candidate_metrics["Lord_19c_gap_rows"],
            "newly_admitted_EOs": candidate_metrics["newly_admitted_EOs"],
            "separate_from_14972_census": True
        }

    inputs = {k: v for k, v in P.items() if k != "claim_gate_dir"}
    inputs["job_outputs"] = {k: (v if isinstance(v, str) else " + ".join(v)) for k, v in J.items()}
    # How many orders (or authorities) each job's output supplied; null = that job has not run yet.
    inputs["job_outputs_used"] = getattr(build, "job_outputs_used", {})
    write_outputs(out, orders, summary, inputs)
    print(open(os.path.join(out, "TRACKER.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()


