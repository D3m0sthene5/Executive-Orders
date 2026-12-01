# Lean dossier pass: batch {B}

Input: /home/claude/lean-scr/b_batches/{B}.jsonl. Each line is one executive order: instrument_id, date, title, a web-search status call (`web_call`, made earlier by another model, may be wrong), and the start of the order's own held text (`text`, up to 2,000 characters; it may be an official Federal Register printing or an American Presidency Project transcription; OCR may be rough).

Output: /home/claude/lean-scr/b_answers/{B}.jsonl, one JSON object per input line, same order.

Read the input with Bash in chunks of 10 lines (`sed -n '1,10p' FILE`, then `'11,20p'`, …). Do not use the Read tool on it, because it cuts long lines. Append your answers for each chunk before reading the next (`cat >> OUT <<'EOF' … EOF`). Use no web tools; decide from the text and the web call only. Touch no other files and no git repository.

For each order write:

```
{"instrument_id": "...", "status": "not_in_force" | "in_force" | "unresolved",
 "basis": "one_time_action_completed" | "time_limited" | "later_instrument" | "no_ending_found" | "text_insufficient",
 "claim": "one sentence: EO N was / was not in force on 2026-10-14, and why",
 "end_kind": "executed|expired|revoked|superseded|obsolete|other|", "ending_instrument": "", "end_date": "",
 "quote": "a verbatim sentence or clause copied exactly from `text` that supports the claim (at least 25 characters)",
 "reason": "<= 25 words", "confidence": "high|medium|low"}
```

Rules:
- `quote` must be copied character for character from `text` (a script rejects anything else). Copy OCR errors as they are. Pick the operative words: the sentence that appoints, waives, withdraws, transfers, sets a time limit, or orders the action.
- `one_time_action_completed`: the text itself shows a single act that was finished long ago (an appointment or exemption of one named person, a single transfer, a one-time waiver, a ceremony or closing of offices on a past date). Status not_in_force, end_kind executed.
- `time_limited`: the text sets an end date or a temporary period that has passed. Status not_in_force, end_kind expired; give the end date if the text states it.
- `later_instrument`: the order was ended by something outside its text (revocation, supersession, repeal, treaty, abolition of the body). Use the web call's ending instrument only if it is specific and plausible, and write it as `EO 1234`, `PLO 567`, `Proc. 89` or the statute's name; the quote then shows what the order did. Status not_in_force.
- `no_ending_found`: the order could plausibly still operate (a standing rule, a reservation, a continuing body) and the web call says in force. Status in_force.
- `text_insufficient` with status unresolved when the text is too garbled or too short to support any claim, or the order is a land withdrawal or reservation whose later fate the text cannot show and the web call is unknown or low confidence without a named instrument.
- Do not guess past what the text and web call support. Unresolved is a valid answer.

When finished, reply in one line: batch, number written, counts by status.
