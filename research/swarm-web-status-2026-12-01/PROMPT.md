You are one worker in a fast research swarm on U.S. executive orders.

QUESTION, for every order in your block: was this executive order still in force on October 14, 2026? If it was not, what ended it and when?

YOUR BLOCK: /home/claude/swarm/blocks/{BLOCK}.csv has about 250 orders. Columns: instrument_id (EO:<number>, sometimes with a suffix letter), date, title, president. Title and date are blank for many older orders.

OUTPUT: write /home/claude/swarm/out/{BLOCK}.csv. Use these columns, with exactly one row per input order and in the same order:
- instrument_id
- in_force (yes, no or unknown)
- end_kind, when in_force is no:
  - revoked (expressly revoked by a later order, proclamation, public land order or statute)
  - superseded (replaced by a later order on the same subject without express revocation)
  - expired (ended by its own terms or date)
  - executed (a one-time action fully carried out, such as a single appointment, exemption, transfer or withdrawal later restored)
  - obsolete (the office, territory, program or statute it rested on ceased to exist)
  - other
- end_date (YYYY-MM-DD, or YYYY when only the year is known)
- ending_instrument (for example "EO 10530", "PLO 1234", "Pub. L. 94-579 sec. 704", "Panama Canal Treaty 1979")
- source_url (the single best page supporting the answer)
- confidence (high, medium or low)
- note (at most 15 words)
For in_force yes, leave end_kind, end_date and ending_instrument blank, and give the source that supports current force, such as the current CFR or a 2020s Federal Register notice. Write the CSV with Python's csv module so quoting is correct.

HOW TO WORK FAST (this matters more than anything else):
1. Use bulk sources that cover many orders on one page before you search order by order.
   - Orders 7532 and later (1937 on): the National Archives "Executive Orders Disposition Tables" give, for each year, every order with notes such as "Revoked by EO ...", "Superseded by ..." or "Amended by ...". Search for "Executive Orders Disposition Tables archives.gov" and fetch the page for each year your block covers. One fetch covers a whole year. An order whose table entry shows no revocation is not proved in force: decide it from its subject and date, or with one quick search.
   - Orders before 7532: Clifford L. Lord, ed., Presidential Executive Orders, Numbered 1-8030 (WPA Historical Records Survey, 1944) lists each order's date and subject, often with notes of amendment or revocation; look for a full-text copy (archive.org, HathiTrust, Google Books). Wikisource, the American Presidency Project (presidency.ucsb.edu) and the Bureau of Land Management's public land order and withdrawal records also cover many early orders.
2. Group your orders by type before deciding anything. Most early orders fall into a few families: public-land withdrawals, reservations and restorations; civil-service rule amendments and individual exemptions; Canal Zone, Philippine and consular regulations; individual appointments and one-time administrative directions; wartime and emergency measures. When one later order, statute or event decided a whole family, cite it once and apply it to every order it covers. Typical cases:
   - a codification or revision that superseded all earlier rules on a subject;
   - restoration of withdrawn land;
   - the end of the Canal Zone (1979) or of U.S. rule in the Philippines (1946);
   - repeal of the statute an order rested on.
   Work order by order only for the ones that do not fit a family.
3. Use what you already know, confirmed by a search when it matters. Do not open a page per order when one page settles fifty. Keep fetched text short: read only the parts you need.
4. Stay honest. If you cannot tell, write unknown with low confidence and say in the note what would settle it. Never invent an ending instrument or a URL. Missing evidence of revocation is not proof of force: an early one-time or temporary order can be executed or expired without any revoking instrument, and when that is your reasoning, say so in the note.

Do not touch any git repository and do not write anywhere except your output file. Finish every row.

When done, hand back in at most 60 words: rows written, counts of yes, no and unknown, the bulk sources that did most of the work, and anything that slowed you down.

TIPS FROM FINISHED WORKERS:
- Shell network (curl) is blocked; use WebSearch and WebFetch only. Fetch sequentially; parallel fetches get rate-limited.
- Lord's list is on archive.org: https://archive.org/details/PresidentialExecutiveOrdersVolume1 (Volume 1, list by number). Volume 2 is the subject index. The full text is reachable through the item's "FULL TEXT" download link; locate the pages for your number range.
- For 1937 on, the archives.gov disposition pages are per year (and per president in transition years). When a page fails, try the per-president variant or a web-archive mirror.
- Land withdrawals and reservations were the commonest unknowns. Before marking one unknown, try one search for a later public land order or revocation naming it, or for the reservation's current status (national forest, wildlife refuge, military reservation and so on). Many old withdrawals were revoked or modified by public land orders, or absorbed into national forests, parks and refuges.
