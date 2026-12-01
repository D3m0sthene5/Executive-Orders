"""Lean status dossiers (owner request 2026-12-01).

A lean dossier is one record per numbered order holding:
  - a one-sentence status claim for 2026-10-14 (in force, or ended by X on date Y);
  - a short verbatim quote that supports it, from a held, hashed source;
  - the source link and hash;
  - a mechanical check that the quote appears in the held text.
A reviewer reads the record, opens the link and marks it right or wrong. These are not
human-certified dossiers and they do not change the readiness tracker's full-lifecycle count.

Subcommands
  tier-a    build dossiers by script from later-events whole-order-end candidates (no tokens)
  prep-b    write batch files for the model pass (orders with a held text and no tier-a dossier)
  verify-b  check model answers: quote must appear verbatim (whitespace-normalised) in the held text
  build     merge tiers, write DOSSIERS.jsonl, REVIEW_QUEUE.csv, SUMMARY.json
"""
import argparse, csv, glob, hashlib, json, os, re, sys, unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'research', 'lean-dossiers')
SWARM = os.path.join(ROOT, 'research', 'swarm-web-status-2026-12-01', 'EO_STATUS_SWARM_2026-12-01.csv')
TRACKER = os.path.join(ROOT, 'jobs', 'readiness-tracker', 'output', 'READINESS_BY_ORDER.csv')
LATER = os.path.join(ROOT, 'jobs', 'later-events', 'output', 'FRAGMENTS.jsonl')
CUTOFF = '2026-10-14'
WORK = os.environ.get('LEAN_WORK', OUT)  # batch and answer files; keep outside the repo
ENDING = {'revocation', 'supersession', 'supersession_or_revocation', 'termination', 'abolition',
          'rescission', 'nullification', 'expiration', 'ceased_to_function', 'repeal', 'voiding',
          'authority_repeal'}
# Bases where the order's own text proves the claim; other model answers are kept as leads, not dossiers.
TEXT_PROVES = {'one_time_action_completed', 'time_limited'}
BAD_FLAGS = ('text_only_unverified', 'full_and_partial_evidence_conflict', 'instrument_not_identified',
             'transcription_text_says_partial_end_kept')
csv.field_size_limit(10**9)


def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = s.replace('­', '').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip().lower()


def eo_num(i):
    d = ''.join(c for c in i.split(':', 1)[1] if c.isdigit())
    return int(d) if d else 0


def tracker():
    return {r['instrument_id']: r for r in csv.DictReader(open(TRACKER))}


def swarm():
    return {r['instrument_id']: r for r in csv.DictReader(open(SWARM))}


def label(i):
    return 'EO ' + i.split(':', 1)[1]


# ---------------------------------------------------------------- tier A
def tier_a(_):
    T, S, H = tracker(), swarm(), held_texts()
    EDGE = {r['edge_id']: r for r in csv.DictReader(open(os.path.join(ROOT, 'jobs', 'later-events', 'output', 'EDGES.csv')))}
    rows, skipped = [], {}
    for line in open(LATER):
        d = json.loads(line)
        if d['kind'] != 'whole_order_end_candidates':
            continue
        i = d['instrument_id']
        if i not in T:
            continue
        good = []
        for it in d['data']:
            why = None
            if it['mechanism'] not in ENDING: why = 'mechanism_not_ending'
            elif it.get('qualifier'): why = 'qualified_' + it['qualifier']
            elif any(f.startswith(BAD_FLAGS) for f in it['flags']): why = 'flagged'
            elif it.get('later_reinstatement_candidates'): why = 'later_reinstatement'
            elif not it.get('quote') or not it['source'].get('sha256'): why = 'no_quote'
            elif (it.get('date_candidate') or '') > CUTOFF: why = 'after_cutoff'
            elif it.get('date_candidates_conflicting'): why = 'conflicting_dates'
            if why:
                skipped[why] = skipped.get(why, 0) + 1
                continue
            good.append(it)
        if not good:
            continue
        # prefer the acting order's own text over an editorial note
        good.sort(key=lambda it: (0 if any(e.startswith('order_text') for e in it['evidence_types']) else 1,
                                  it.get('date_candidate') or '9999'))
        it = good[0]
        actor = it['actor'] or ''
        actor_l = label(actor) if actor.startswith('EO:') else actor
        verb = {'revocation': 'revoked', 'supersession': 'superseded', 'supersession_or_revocation': 'superseded or revoked',
                'termination': 'terminated', 'abolition': 'abolished', 'rescission': 'rescinded',
                'nullification': 'nullified', 'expiration': 'expired', 'repeal': 'repealed', 'voiding': 'voided',
                'ceased_to_function': 'ceased to function', 'authority_repeal': 'ended by repeal of its authority'}[it['mechanism']]
        date = it.get('date_candidate') or ''
        claim = f"{label(i)} was not in force on {CUTOFF}: it was {verb}" + (f" by {actor_l}" if actor_l else '') + (f", dated {date}" if date else '') + '.'
        e = EDGE.get((it.get('edge_ids') or [''])[0], {})
        if e.get('evidence_type', '').startswith('ofr_note'):
            ctx = f"Office of the Federal Register disposition note on {label(e['stated_on']) if e.get('stated_on','').startswith('EO:') else e.get('stated_on','')}, under '{e.get('note_label','')}'"
        else:
            ctx = f"Sentence in the text of {actor_l}" if actor_l else 'Sentence in a later instrument'
        read = H.get(actor, [{}])[0] if actor.startswith('EO:') else {}
        sw = S.get(i, {})
        rows.append({
            'instrument_id': i, 'tier': 'A-script', 'status': 'not_in_force', 'claim': claim,
            'end_kind': it['mechanism'], 'ending_instrument': actor, 'end_date': date,
            'quote': it['quote'], 'quote_kind': it['quote_kind'], 'quote_context': ctx,
            'read_ending_order_url': read.get('url', ''), 'read_ending_order_kind': read.get('kind', ''),
            'source_url': it['source']['url'], 'source_sha256': it['source']['sha256'],
            'source_location': it['source'].get('page_or_item', ''),
            'evidence_origin': 'jobs/later-events whole_order_end_candidates (quote extracted from the hashed source by script)',
            'quote_check': 'extracted_from_hashed_bytes',
            'swarm_call': sw.get('in_force', ''), 'tracker_status': T[i]['provisional_status'],
            'note': '; '.join(it['flags'])[:300],
        })
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'tier_a.jsonl'), 'w') as o:
        for r in sorted(rows, key=lambda r: eo_num(r['instrument_id'])):
            o.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('tier A dossiers', len(rows), 'items skipped', skipped)


# ---------------------------------------------------------------- held texts
TEXT_JOBS = [('fr-originals', 'official FR printing'), ('app-transcriptions', 'American Presidency Project transcription'),
             ('app-executive-orders', 'American Presidency Project transcription')]


def held_texts():
    """instrument_id -> list of {path, url, sha256, kind}; official printing first."""
    out = {}
    for job, kind in TEXT_JOBS:
        p = os.path.join(ROOT, 'jobs', job, 'output', 'SOURCES.jsonl')
        if not os.path.exists(p):
            continue
        for line in open(p):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            tp = d.get('text_path')
            ids = d.get('instrument_ids') or ([d['instrument_id']] if d.get('instrument_id') else [])
            if not tp or len(ids) != 1:
                continue
            path = os.path.normpath(os.path.join(ROOT, 'jobs', job, 'output', tp))
            if not os.path.exists(path):
                continue
            conf = d.get('location_confidence', 'high' if job != 'fr-originals' else '')
            rank = 0 if (job == 'fr-originals' and conf == 'high') else (1 if job != 'fr-originals' else 2)
            out.setdefault(ids[0], []).append({'path': os.path.relpath(path, ROOT), 'url': d.get('url') or d.get('requested_url') or '',
                                               'sha256': d.get('sha256', ''), 'kind': kind, 'rank': rank,
                                               'location': d.get('page_or_item', '')})
    for v in out.values():
        v.sort(key=lambda h: h['rank'])
    return out


def prep_b(a):
    T, S = tracker(), swarm()
    done = {json.loads(l)['instrument_id'] for l in open(os.path.join(OUT, 'tier_a.jsonl'))}
    H = held_texts()
    todo = [i for i in T if i not in done and i in S and i in H]
    todo.sort(key=eo_num)
    bdir = os.path.join(WORK, 'b_batches'); os.makedirs(bdir, exist_ok=True)
    for f in glob.glob(os.path.join(bdir, '*.jsonl')):
        os.remove(f)
    n = 0
    for k in range(0, len(todo), a.size):
        n += 1
        with open(os.path.join(bdir, f'B{n:03d}.jsonl'), 'w') as o:
            for i in todo[k:k + a.size]:
                h = H[i][0]
                txt = open(os.path.join(ROOT, h['path']), errors='replace').read()
                txt = re.sub(r'\s+', ' ', txt)[:a.chars]
                s = S[i]
                o.write(json.dumps({'instrument_id': i, 'date': s['date'], 'title': s['title'],
                                    'web_call': {k2: s[k2] for k2 in ('in_force', 'end_kind', 'end_date', 'ending_instrument', 'source_url', 'confidence', 'note')},
                                    'text_kind': h['kind'], 'text': txt}, ensure_ascii=False) + '\n')
    print('orders', len(todo), 'batches', n, 'no held text', sum(1 for i in S if i not in H and i not in done))


def verify_b(_):
    H = held_texts(); S = swarm()
    adir = os.path.join(WORK, 'b_answers')
    ok, bad, lead = [], [], []
    for f in sorted(glob.glob(os.path.join(adir, '*.jsonl'))):
        for line in open(f):
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                bad.append({'file': os.path.basename(f), 'error': 'bad_json'}); continue
            i = r.get('instrument_id')
            if i not in H:
                bad.append({'instrument_id': i, 'error': 'no_held_text'}); continue
            if r.get('status') not in ('not_in_force', 'in_force', 'unresolved'):
                bad.append({'instrument_id': i, 'error': 'bad_status'}); continue
            if r['status'] == 'unresolved':
                bad.append({'instrument_id': i, 'error': 'unresolved', 'why': r.get('reason', '')}); continue
            q = norm(r.get('quote', ''))
            h = next((h for h in H[i] if len(q) >= 25 and q in norm(open(os.path.join(ROOT, h['path']), errors='replace').read())), None)
            if h is None:
                bad.append({'instrument_id': i, 'error': 'quote_not_in_text'}); continue
            if r.get('basis') not in TEXT_PROVES:
                lead.append({**r, 'held_text': h['path'], 'source_url': h['url']}); continue
            ok.append({'instrument_id': i, 'tier': 'B-model', 'status': r['status'], 'claim': r.get('claim', ''),
                       'end_kind': r.get('end_kind', ''), 'ending_instrument': r.get('ending_instrument', ''),
                       'end_date': r.get('end_date', ''), 'quote': r['quote'], 'quote_kind': 'order_own_text',
                       'reason': r.get('reason', ''), 'source_url': h['url'], 'source_sha256': h['sha256'],
                       'source_location': h['location'], 'held_text': h['path'], 'text_kind': h['kind'],
                       'evidence_origin': 'model pass over the held order text; quote checked against the held text by script',
                       'quote_check': 'verbatim_in_held_text', 'web_source': S[i]['source_url'],
                       'swarm_call': S[i]['in_force'], 'confidence': r.get('confidence', '')})
    seen = {}
    for r in ok:
        seen[r['instrument_id']] = r
    with open(os.path.join(OUT, 'tier_b.jsonl'), 'w') as o:
        for r in sorted(seen.values(), key=lambda r: eo_num(r['instrument_id'])):
            o.write(json.dumps(r, ensure_ascii=False) + '\n')
    with open(os.path.join(OUT, 'tier_b_leads.jsonl'), 'w') as o:
        for r in sorted(lead, key=lambda r: eo_num(r['instrument_id'])):
            o.write(json.dumps(r, ensure_ascii=False) + '\n')
    with open(os.path.join(OUT, 'tier_b_rejects.jsonl'), 'w') as o:
        for r in bad:
            o.write(json.dumps(r) + '\n')
    from collections import Counter
    print('tier B ok', len(seen), 'leads (text does not prove the claim)', Counter(r.get('basis') for r in lead), 'rejected', Counter(b['error'] for b in bad))


def tier_c(_):
    """Leads that name a later executive order: look for the sentence in that order's held text that acts on
    the target. Kept only when the sentence prints the target's number next to an ending word. No tokens."""
    H = held_texts()
    out, tried, why = [], 0, {}
    for line in open(os.path.join(OUT, 'tier_b_leads.jsonl')):
        r = json.loads(line)
        if r.get('basis') != 'later_instrument':
            continue
        m = re.search(r'\b(?:EO|E\.\s?O\.|Executive Order)\s*(?:No\.?\s*)?(\d{3,5}[A-Z-]?)', r.get('ending_instrument', ''))
        if not m:
            why['no_eo_named'] = why.get('no_eo_named', 0) + 1; continue
        actor = 'EO:' + m.group(1); tried += 1
        if actor not in H:
            why['ending_order_text_not_held'] = why.get('ending_order_text_not_held', 0) + 1; continue
        num = r['instrument_id'].split(':', 1)[1]
        hit = None
        for h in H[actor]:
            raw = re.sub(r'\s+', ' ', open(os.path.join(ROOT, h['path']), errors='replace').read())
            for sent in re.split(r'(?<=[.;])\s+', raw):
                if re.search(r'(?:Executive Order|E\.\s?O\.)\s*(?:No\.?\s*)?' + re.escape(num) + r'(?![\d])', sent) and \
                        re.search(r'revok|supersed|rescind|terminat|abolish|hereby repealed', sent, re.I) and len(sent) < 1500:
                    hit = (h, sent.strip()); break
            if hit:
                break
        if not hit:
            why['no_acting_sentence_found'] = why.get('no_acting_sentence_found', 0) + 1; continue
        h, sent = hit
        out.append({'instrument_id': r['instrument_id'], 'tier': 'C-script', 'status': 'not_in_force',
                    'claim': f"{label(r['instrument_id'])} was not in force on {CUTOFF}: {label(actor)} acts on it in the sentence quoted.",
                    'end_kind': r.get('end_kind', ''), 'ending_instrument': actor, 'end_date': r.get('end_date', ''),
                    'quote': sent, 'quote_kind': 'verbatim_text_sentence', 'quote_context': f'Sentence in the held text of {label(actor)}',
                    'source_url': h['url'], 'source_sha256': h['sha256'], 'source_location': h['location'],
                    'held_text': h['path'], 'evidence_origin': 'model named the ending order; script found the acting sentence in that order\'s held text',
                    'quote_check': 'verbatim_in_held_text', 'swarm_call': r.get('swarm_call', ''), 'confidence': 'medium'})
    with open(os.path.join(OUT, 'tier_c.jsonl'), 'w') as o:
        for r in sorted(out, key=lambda r: eo_num(r['instrument_id'])):
            o.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('tier C tried', tried, 'dossiers', len(out), 'misses', why)


def build(_):
    T = tracker()
    recs = {}
    for name in ('tier_b.jsonl', 'tier_c.jsonl', 'tier_a.jsonl'):  # later files win on overlap
        p = os.path.join(OUT, name)
        if os.path.exists(p):
            for l in open(p):
                r = json.loads(l); recs[r['instrument_id']] = r
    with open(os.path.join(OUT, 'DOSSIERS.jsonl'), 'w') as o:
        for r in sorted(recs.values(), key=lambda r: eo_num(r['instrument_id'])):
            o.write(json.dumps(r, ensure_ascii=False) + '\n')

    def priority(r):
        p = 0
        if r.get('swarm_call') and r['swarm_call'] != 'unknown' and (r['swarm_call'] == 'yes') != (r['status'] == 'in_force'): p += 3
        if r.get('tracker_status') in ('yes', 'no') and (r['tracker_status'] == 'yes') != (r['status'] == 'in_force'): p += 3
        if r['status'] == 'in_force': p += 1
        if r.get('confidence') == 'low': p += 1
        return p
    with open(os.path.join(OUT, 'REVIEW_QUEUE.csv'), 'w', newline='') as o:
        w = csv.writer(o)
        w.writerow(['priority', 'instrument_id', 'tier', 'status', 'claim', 'quote', 'source_url', 'disagrees_with_web_call', 'reviewer_verdict'])
        for r in sorted(recs.values(), key=lambda r: (-priority(r), eo_num(r['instrument_id']))):
            dis = r.get('swarm_call') not in ('', 'unknown', None) and (r['swarm_call'] == 'yes') != (r['status'] == 'in_force')
            w.writerow([priority(r), r['instrument_id'], r['tier'], r['status'], r['claim'], r['quote'][:400], r['source_url'], 'yes' if dis else '', ''])
    # Random audit sample for a person to check: about 400 records, spread over tiers in proportion.
    import random
    rng = random.Random(20261201)
    allr = sorted(recs.values(), key=lambda r: eo_num(r['instrument_id']))
    sample = rng.sample(allr, min(400, len(allr)))
    with open(os.path.join(OUT, 'AUDIT_SAMPLE.csv'), 'w', newline='') as o:
        w = csv.writer(o)
        w.writerow(['instrument_id', 'tier', 'claim', 'quote', 'quote_context', 'source_url', 'read_ending_order_url', 'reviewer_verdict (right/wrong/unclear)', 'reviewer_note'])
        for r in sorted(sample, key=lambda r: eo_num(r['instrument_id'])):
            w.writerow([r['instrument_id'], r['tier'], r['claim'], r['quote'][:600], r.get('quote_context', r.get('text_kind', '')),
                        r['source_url'], r.get('read_ending_order_url', ''), '', ''])
    from collections import Counter
    numbered = len(T)
    summ = {'schema': 'lean-dossiers/v1', 'cutoff': CUTOFF, 'numbered_orders': numbered,
            'lean_dossiers': len(recs), 'by_tier': dict(Counter(r['tier'] for r in recs.values())),
            'by_status': dict(Counter(r['status'] for r in recs.values())),
            'of_which_gap_orders': sum(1 for i in recs if not T[i]['provisional_status']),
            'of_which_tracker_ready_already': sum(1 for i in recs if T[i]['ready_for_human_review'] == 'yes'),
            'lean_or_tracker_ready': len(set(recs) | {i for i, r in T.items() if r['ready_for_human_review'] == 'yes'}),
            'disagree_with_web_call': sum(1 for r in recs.values() if r.get('swarm_call') not in ('', 'unknown', None) and (r['swarm_call'] == 'yes') != (r['status'] == 'in_force')),
            'human_certified': 0,
            'definition': 'one-sentence status claim for the cutoff, a verbatim supporting quote from a held hashed source, its link, and a mechanical check that the quote is in the held text; not a full-lifecycle dossier and not human-certified'}
    json.dump(summ, open(os.path.join(OUT, 'SUMMARY.json'), 'w'), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('tier-a')
    b = sp.add_parser('prep-b'); b.add_argument('--size', type=int, default=100); b.add_argument('--chars', type=int, default=2500)
    sp.add_parser('verify-b'); sp.add_parser('tier-c'); sp.add_parser('build')
    a = ap.parse_args()
    {'tier-a': tier_a, 'prep-b': prep_b, 'verify-b': verify_b, 'tier-c': tier_c, 'build': build}[a.cmd](a)
