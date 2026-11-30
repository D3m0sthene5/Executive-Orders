
## Repair applied-v2

Start 2026-11-30T05:26Z, end 2026-11-30T05:30Z (UTC). Output folder: applied-v2b (see note).

- EO:10314, defect 1 (misdescription): added the section 502 Defense Production Act compliance duty, printed in the board scope (16 FR 12709, EO_10314.txt chars 583-1996), to (a) the inventory sentence of research_rationale, (b) independent_command_check (rolled into research_rationale as the member check), and (c) the board clause reason in clauses.csv. The board end 1952-02-16 and every other field are unchanged. Source: jobs/fr-originals/output/texts/EO_10314.txt.
- All other orders: unchanged, byte for byte.
- Note: a first apply run, mistakenly started after a failed edit, wrote applied-v2 from unedited inputs. It is stale and does not contain the fix. I did not overwrite or delete it; the repaired output is applied-v2b.
