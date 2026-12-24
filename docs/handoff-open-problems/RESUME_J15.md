# Resume note: J15 (Grotius, De iure belli ac pacis 1646: Greek, doubts, 1738, citations)

Written 2026-12-24, at the stop the user asked for. No edition data changed. The edition stays at version 1.4. Every item of J15 needs readers, so the job cannot be finished without them. The reader batches are ready; no reader has run.

## Done

- Read: TRIAGE J15 (items 34.1-34.4), docs/OPEN_PROBLEMS.md (Grotius section), the edition's PLAN.md and CHANGELOG.md, DECISIONS.md, FORMAT.md.
- Facts found:
  - 34.2: the 324 marks of `provenance/open.json` count the 39 repeated scans too (version 1.1 of the list does so). On the scans the edition uses there are 274 marks on 170 pages (268 in body lines, 6 in margin notes), in 235 lines. text.json holds the same 274.
  - 34.3: the OPEN_PROBLEMS line now names one flag (Prol.42); the second reading dropped II.20.20. The 1738 print is archive.org rightsofwarpeace00grot (John Adams's copy, Boston Public Library). Its OCR reads "it may be lazvful to reftft it" (Prol.42, leaf 35) and "and why it ought he alledges" (II.20.20, leaf 467), as Liberty Fund prints. A reader still has to confirm on the images.
  - 34.4: recomputed against the present passes: 60 mentions naming a work and 94 naming none have no row (154; 153 items once two adjacent names are joined). 25 of the items cite Seneca the Elder (Controversiae, Suasoriae, Excerpta), which the Latin sources (work/latlib/segments.json, the younger Seneca only) do not hold: no reader for these.
  - The PDF on disk (work/scans/pdf/JBP46.pdf) has the 600 ppi page images (1665 x 2500, bitonal) and an OCR text layer with word boxes. The crops use them. The Michigan copy on disk is 645 px wide: not used.
  - One Greek line-end hyphen is not joined in the reading text (Prol.46 note: "ἀδι- άφθορον"): off73_data.py's `reading()` joins only before α-ω and U+1F00-1FFF, not before a letter with tonos (U+0386-03CE). This cuts gloss g54/g55. Fix in jbp46_data.py (a post-pass joining Greek "-" + space + Greek), not in off73_data.py.
- New files (repository; not committed):
  - `tools/transcription/jbp_read.py` (batches: lines on the image from the OCR layer, crops, the D and G batches).
  - `tools/transcription/jbp_cite.py` (batches for the citations).
  - Prompts: `tools/transcription/READ_PROMPT_JBP_GREEK.md`, `READ_PROMPT_JBP_DOUBT.md`, `READ_PROMPT_JBP_1738.md`, `CITE_PROMPT_JBP.md`.
- Work files: `work/jbp_read/` (items.json, in/, img/D, img/G, img/e1738_*.jpg, out/), `work/jbp_cite/` (in/, out/), `work/jbp_1738/` (the 1738 OCR and leaves 35 and 467).

## Reader jobs ready (round 1)

| Jobs file | Model | Agents | Items |
|---|---|---|---|
| `/home/user/NaturalLawEditions/work/jbp_read/jobs_greek.json` | Claude Opus | 9 | 201 places of Greek (493 lines, 220 images): the lines of the 149 doubted glosses (34.1) and every Greek line with a mark of doubt (159 of the 274 marks), each widened to the lines of every gloss on it. The reader gives the lines as printed and the glosses of each passage anew. |
| `/home/user/NaturalLawEditions/work/jbp_read/jobs_doubt.json` | Claude Sonnet | 4 | 111 lines and margin notes with a mark of doubt in Latin or Hebrew (115 marks). |
| `/home/user/NaturalLawEditions/work/jbp_read/jobs_1738.json` | Claude Opus | 1 (small) | the two 1738 places (34.3). |
| `/home/user/NaturalLawEditions/work/jbp_cite/jobs_read.json` | Claude Sonnet | 4 | 128 citations of Cicero or Seneca with candidate passages (34.4). |

The triage planned Claude Sonnet first on all doubts and Claude Opus on the Greek. Changed: the Greek doubts go straight to Claude Opus with the doubted glosses, since the Greek glosses must be written anew where the reading changes; Claude Sonnet reads the Latin and Hebrew doubts. Cost is above the triage's $6 (about $18 Claude Opus and $5 Claude Sonnet for round 1, by the triage's rates).

## Next

1. Run the four jobs files. Outputs: `work/jbp_read/out/gNN.json`, `dNN.json`, `e1738.json`; `work/jbp_cite/out/cNN.json`.
2. Round 2 (to write): `jbp_read.py check`: the D lines Claude Sonnet changed or could not read, as a Claude Opus batch (prompt CHECK_PROMPT_JBP_DOUBT.md, on the same images `work/jbp_read/img/D/`).
3. Apply (to write):
   - `jbp_read.py apply --write`: the accepted lines (Claude Opus G; D as Claude Opus checked) into `editions/grotius-de-jure-belli-1646/provenance/readings.json` (scan, zone, line, old, new, reader) and the page files `work/tr/JBP46/s*.json` (old line must match exactly). Margin notes: whole note text.
   - The Prol.46 hyphen join in `jbp46_data.py`.
   - Rebuild, in order:
     ```
     cp editions/grotius-de-jure-belli-1646/text.json /tmp/claude-0/s/998259627692/scratchpad/jbp_text_old.json
     cp editions/grotius-de-jure-belli-1646/layers/glosses.json /tmp/claude-0/s/998259627692/scratchpad/jbp_glosses_old.json
     python3 tools/transcription/export_tr.py grotius-de-jure-belli-1646 JBP46
     python3 tools/transcription/jbp46_data.py work/jbp46_data.json
     python3 tools/convert_grotius_de_jure_belli_1646.py work/jbp46_data.json
     python3 tools/transcription/remap_text.py grotius-de-jure-belli-1646 /tmp/claude-0/s/998259627692/scratchpad/jbp_text_old.json --write
     python3 tools/convert_grotius_de_jure_belli_1646.py work/jbp46_data.json
     ```
     remap_text.py moves the offsets of the pass rows, the English layer's `fr` spans and the glosses' `at`. It keeps every flag and its verdict. Do not run en_align_jbp.py: it would undo the second reading of the flags.
   - `jbp_read.py glosses` (to write): re-find the Greek runs on the new text (as jbp_gloss.py `runs()`); a run in a G place takes the gloss Claude Opus wrote for that passage (matched by its Greek); another run keeps its old gloss (text re-read from the new range); a run that changed outside the places (a D line) and has no gloss goes to a small Claude Sonnet gloss batch (GLOSS_PROMPT_JBP.md). Renumber the ids as jbp_gloss.py does.
   - `jbp_cite.py apply --write` (to write): each row's passage must stand in the unit (nearest the mention), its source in the candidate segment; rows into `passes/cicero-latin.json` (ids from 5196) and `passes/seneca-latin.json` (ids from 7228), step C with its text in the table's `steps`; every mention with its verdict into `provenance/citations.json`; then the converter again.
   - `python3 tools/transcription/jbp_open.py`: update its version and date for Grotius (C dict and DATE) first; the doubt list then holds the marks left.
4. Version 1.5 in edition.json (`changed` the date of the work); CHANGELOG 1.5 at the top; PLAN.md: a section on J15 and the costs; texts/grotius-de-jure-belli-1646/README.md: the readings.
5. Checks: `node tools/check_edition.js grotius-de-jure-belli-1646 work/jbp46_data.json http://localhost:8000/` and `node tools/check_links.js http://localhost:8000/`.
6. OPEN_PROBLEMS replacement lines (to give the coordinator; do not edit docs/OPEN_PROBLEMS.md): 34.1 and 34.2 by the counts of readings applied, misprints of 1646 recorded and marks left; 34.3 by what the 1738 print reads (the OCR says it reads as Liberty Fund); 34.4 by rows added and the classes of the rest (Seneca the Elder 25, general mentions, not found).
