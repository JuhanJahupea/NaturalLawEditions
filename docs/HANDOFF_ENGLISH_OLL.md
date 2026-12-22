# Handoff: an edition built from Liberty Fund's English text (OLL XML)

Written 2026-12-22 for the builder agents of ranks 28–40. The nearest models are rank 27 (Kames, *Essays*, `editions/kames-essays-1779/`), rank 26 (Fordyce) and rank 25 (Turnbull, *Principles*). Read their `provenance/PLAN.md` and `CHANGELOG.md`, and the scripts named there, before you start.

## Read first

- This file.
- `docs/nlec-titles.json`: your book's entry (`lfText` says what Liberty Fund prints).
- `docs/NLEC_PLAN.md`: Decisions, your book's row (rank), "Per book".
- `docs/FORMAT.md`: text.json, edition.json, layers, reuse tables.
- The Kames scripts: `tools/transcription/km_data.py`, `km_qc.py`, `km_variants.py`, `km_edition.py`, `km_reuse.py`, `tools/convert_kames.py`, `tools/transcription/SLIPS_PROMPT_KM.md`, `GLOSS_PROMPT_KAM.md`. Turnbull's `tur_data.py` places page breaks from the XML (`<pb>`); `fd_data.py` handles side-notes.

## Rules

- Files you own: `editions/<your id>/**`, `tools/convert_<name>.py`, `tools/transcription/<prefix>_*.py`, your prompts `tools/transcription/*_<PFX>.md`, `work/<book>/**`. Pick a prefix no other script uses.
- Running your converter writes `catalogue.json` and `reuse/<your id>__*.json` through `tools/nle.py`. That is allowed. Do not edit `catalogue.json` by hand.
- Do not edit: `docs/*`, `viewer/*`, `index.html`, `tools/nle.py`, `tools/transcription/sys_gloss.py`, any other edition or anyone else's scripts. If a shared file needs a change, say so in your report.
- No git command that writes (commit, push, checkout, stash, reset, add). `git status` and `git diff` are fine. The main session commits.
- Do not stop or start servers you did not start. A server for the repository already runs at http://localhost:8000 (viewer: http://localhost:8000/viewer/?ed=<id>).
- Do not bypass bot walls. Refused: the OLL website, HathiTrust, Google Books, Gallica. Working:
  - OLL files on S3: `https://oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/<title id>/<file>`. The bucket lists: `?list-type=2&prefix=oll3/store/titles/<id>/`.
  - ECCO-TCP keyed texts (CC0): list `work/tcp/TCP.csv`; a text at `https://raw.githubusercontent.com/textcreationpartnership/<TCPID>/master/<TCPID>.xml`.
  - archive.org: search `https://archive.org/advancedsearch.php?q=...&fl[]=identifier&fl[]=title&fl[]=date&rows=50&output=json`; files at `https://archive.org/download/<id>/<file>` (`_djvu.txt`, `_djvu.xml` for OCR); page images `https://archive.org/download/<id>/page/n<leaf>_w1800.jpg`. Use `curl -sL`.
- Run Python that reads downloaded files with `python3 -I`. Keep downloads in `work/<book>/`.
- The S3 key list of all OLL titles (2026-12-22) is in `work/oll/keys.txt`.
- Agents: you cannot start sub-agents. The reading passes (slips, glosses) are run by the main session on batch files you prepare (step 5).
- Write in short declarative sentences, facts only, in PLAN.md, CHANGELOG.md and descriptions. No em-dashes. Name models by family only (Claude Opus, Claude Sonnet), never by version.

## Steps

### Part A (now)

0. **Base.** Liberty Fund's copy text is the default base when it is the author's last revision or the only text (rank 27 chose Moran's 1779 over the plan's 1751). Write the debate in `editions/<id>/provenance/PLAN.md` (model: Kames's step 0): the editions, the options, the choice, what it costs. The edition id is `<author>-<short title>-<base year>`. Find check witnesses: an ECCO-TCP text of any edition, and archive.org scans with OCR of the base edition or the nearest. Record their ids.
1. **Extraction.** A `<prefix>_data.py` reads the OLL XML (`work/<book>/oll/`) and writes `work/<book>/data.json` (sections with html, notes, pages; titles). Keep the author's notes, side-notes and the original pagination where the XML has it (`<pb>`, or the copy text's page numbers in angle brackets). Leave out the editor's introduction, notes, bracketed additions, bibliography and index. A variant appendix with marks in the text becomes a variants layer (model: `km_variants.py`). Units: paragraphs within the book's divisions; a paragraph under 300 characters joins the next. Small capitals as capitals.
2. **QC.** A `<prefix>_qc.py` aligns each unit with the TCP text and the OCR of a scan (model: `km_qc.py`, long s folded) and lists the places where the witnesses agree against the text. Read them. Correct slips of the XML in a FIX list (each old string must occur once). Keep the author's revisions and the spelling of the time. Write a vocabulary screen if useful (`km_slips.py`).
3. **Build.** `<prefix>_edition.py` (divisions, cite prefix, go-to patterns, page links where a scan of the base exists) and `tools/convert_<name>.py` (text.json, layers, reuse tables, catalogue entry with a `menu` label). Then `node tools/check_edition.js <id> work/<book>/data.json` must print OK, and `node tools/check_links.js` must print OK. Look at the viewer with Playwright (a screenshot of one unit with notes), and fix what is wrong.
4. **Reuse.** A `<prefix>_reuse.py` on the model of `km_reuse.py`: content-word 4-grams against every edition of the collection, the Latin of Cicero and Seneca (`work/latlib/segments.json`) and the French corpora (`work/corpus/`). Read every candidate. Keep a quotation or a borrowing the author makes; drop set phrases and shared quotations of a third text. Write the verdict in the script's header and the kept rows to `editions/<id>/passes/<text id>.json`; add the texts to the converter's TEXTS and `MAN['reuse']['families']`.
5. **Batches for the readers.** Slips: `work/<book>/slips/batch_NN.json`, `{"units": [{"id", "text"}]}` with the notes appended to the text, about 40,000 characters a batch; a prompt `tools/transcription/SLIPS_PROMPT_<PFX>.md` on the model of `SLIPS_PROMPT_KM.md`, with the book's period forms. Glosses: `python3 tools/transcription/sys_gloss.py batches work/<book>/gloss --ed <id>`; read the runs, join runs the finder cut and drop English ones in the batch files (as for Kames); a prompt `GLOSS_PROMPT_<PFX>.md` on the model of `GLOSS_PROMPT_KAM.md` (Greek too, if the book has Greek).
6. **Report.** Write `work/<book>/REPORT_A.md`: the id, base, witnesses, unit and note counts, QC numbers, FIX count, reuse verdict, the number of slips and gloss batches, and the unsure cases. Then stop and reply with its path.

### Part B (the main session)

The main session runs the slips readings (Claude Sonnet, then Claude Opus where needed) and the gloss translations (Claude Sonnet), writing `work/<book>/slips/out_NN.json` and `work/<book>/gloss/out/gNNN.json`. It then sends you a message.

### Part C (after the message)

7. Check each proposed slip against the witnesses (model: the checks in rank 27's PLAN.md step 1) and add the accepted ones to FIX. Rebuild. Merge the glosses (`sys_gloss.py merge work/<book>/gloss <date> --ed <id>`), and check that every gloss and reuse row still matches its text after the corrections (offsets shift when a correction changes the length). Add the glosses layer entry in the converter.
8. Checks again (check_edition, check_links, a screenshot). Write `CHANGELOG.md` 1.0 and finish `provenance/PLAN.md` with the checklist (model: Kames).
9. Write `work/<book>/REPORT_C.md`: the row text for `docs/NLEC_PLAN.md` (model: rank 27's row), the bullets for `docs/OPEN_PROBLEMS.md` (model: the Kames entry), the list of files to commit, the unsure cases. Reply with its path.
