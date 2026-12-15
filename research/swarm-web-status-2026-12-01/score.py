"""Score the swarm's in_force calls against orders whose status was already known.

Run: python3 score.py   (reads SCORING_SAMPLE.csv in this folder)
Prints the confusion counts, accuracy on answered rows, and the same figures
for a baseline that calls every order not in force.
"""
import csv, collections, os
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, 'SCORING_SAMPLE.csv'))))
def n(i): return int(''.join(c for c in i.split(':')[1] if c.isdigit()) or 0)
for label, sel in (('all', rows), ('EO 1-7500 (pre-1937)', [r for r in rows if n(r['instrument_id']) < 7500]),
                   ('EO 7500+', [r for r in rows if n(r['instrument_id']) >= 7500])):
    c = collections.Counter(); base = 0
    for r in sel:
        truth = 'yes' if r['known_status'] == 'in_force' else 'no'
        c[(truth, r['in_force'])] += 1; base += truth == 'no'
    ans = sum(v for (t, g), v in c.items() if g != 'unknown'); ok = sum(v for (t, g), v in c.items() if g == t)
    print(f"{label}: n={len(sel)} answered={ans} correct={ok} acc={ok/ans:.3f}  all-'no' baseline acc={base/len(sel):.3f}")
    print('   ', dict(c))
