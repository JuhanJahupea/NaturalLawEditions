# Plan: Hutcheson, *A System of Moral Philosophy* (Glasgow 1755)

Rank 12 of `docs/NLEC_PLAN.md`, series no. 42. Edition id `hutcheson-system-1755`.

## Step 0: the base

Choice: Glasgow: R. and A. Foulis, 1755, two volumes quarto, in the text of Knud Haakonssen and Christian Maurer (Liberty Fund, 2025).

Editions: Glasgow 1755 is the only one. The work was published after Hutcheson's death (1746) by his son Francis, with a preface by William Leechman. Translations: German by Lessing (*Sittenlehre der Vernunft*, Leipzig 1756), French by Eidous (Lyon 1770).

Options:

1. Glasgow 1755, transcribed from a scan. Not chosen. About 760 quarto pages; the editors have already collated the print with two copies and the manuscript.
2. Glasgow 1755 in the Liberty Fund text. Chosen. The editors reproduce the 1755 spelling, capitals, italics and punctuation, correct "a few" misprints silently, and mark the 1755 page breaks. The user supplied the text of the Liberty Fund PDF (`Hutcheson_System_web.pdf`, 713 pages) in chat on 2026-12-16.

## Witnesses

- Base: the Liberty Fund text, saved as `work/sys/lf_paste.txt` (1.71 MB). The 1755 page breaks stand in angle brackets, 726 of them: `<ii>`–`<xlviii>` in the preface, then vol. I `<2>`–`<358>`, vol. II from `<1>` again. Volume II begins with Book II, chapter IX.
- Check copy: Glasgow 1755, archive.org `systemmoralphilo01hutc` and `systemmoralphilo02hutc`, djvu OCR in `work/sys/`. The OCR reads long s as f. Alternatives: ECCO (`bim_eighteenth-century_…`) and MDZ `00045043bsb`.
- Manuscript: Glasgow University Library, MS Gen. 110. Not seen; the editors report its readings in 237 notes ("GUL Ms.").
- Left out: the editors' foreword, introduction, note on the text, numbered notes, square-bracketed additions inside Hutcheson's notes, appendix, bibliography and index; the Liberty Fund contents and running heads.

## Units

- Ded: the son's dedication to Edward Synge. Pref.1–32: Leechman's preface by paragraph; the signature (name, place, date) goes with the last paragraph. Subs: the list of subscribers, one unit.
- Books I–III by chapter and section: Book I 11 chapters (Part II from chapter VI), Book II 18, Book III 11; 40 chapters, 350 sections.
- Ids are Book.Chapter.Section by the printed numeral. A repeated numeral takes the suffix `b` (I.6.1b, I.9.6b, I.9.16b, I.10.4b, II.10.4b, II.16.1b, III.5.5b, III.7.4b, III.9.10b, III.11.3b). A skipped numeral is left out (I.7.8, III.9.11). Text before section I is `.0` (II.1.0, II.4.0, II.11.0). A first section printed without a numeral is `.1` and marked unnumbered (I.7.1, I.8.1, I.9.1, I.11.1, II.2.1, II.9.1, II.10.1, II.13.1, II.18.1, III.2.1). The editors' corrected numerals in II.10 (`[V]`, `[VI]`) are dropped; the printed IV and V stand.
- Hutcheson's marginal titles stand in the paste as separate lines between paragraphs. They become a field of the unit, not body text. Hutcheson's notes (*, †, ‡, §) stay as notes of the unit.

## The manuscript layer

Decided 2026-12-16 (user): the manuscript readings the editors report become a layer, `layers/manuscript.json`, kind variants, by the precedent of Turco's 1742 readings in the *Institutio*. Each item gives the 1755 words and the manuscript reading as the editors state them ("X replaces Y", "X is inserted", "X is crossed out"). Source: the 237 "GUL Ms." notes. The editors' other notes stay out. The readings are the editors'; they were not checked against the manuscript.

## Step 1: the extraction (2026-12-16)

`tools/transcription/sys_data.py` reads the paste and writes `work/sys/pages.json`, `data.json` and `report.json`. `tools/transcription/sys_qc.py` checks the text against the 1755 OCR and writes `work/sys/qc.json`.

- Pages: 613 pages of the paste, from the dedication to "THE END". A page is the running head, the text, the notes and the marginal titles. The parser tells notes from text by the note number or mark, its call in the text above, and line width (the notes are set smaller, about 80–88 characters to a line against 70–75).
- A note continued from the page before stands at the end of the text lines. It is found by width and by the 1755 OCR: a line whose word triples are mostly not in the OCR is the editors'. One page (Liberty Fund p. 291) sets the notes before the text; the text after the notes is put back. One line is placed by hand (Liberty Fund p. 572, the end of a manuscript reading). 40 pages carry a continued note.
- Corrections to the paste, each listed in the script: a stray figure after a call (2), a call set apart (2), a call inside a page mark, a note number without its full stop. A call of an editors' note is never matched inside a page mark `<n>`.
- Notes: 721 of the editors', all with their calls found, numbered without gaps; 212 of Hutcheson's (and Leechman's), every mark matched to a call on its page. The editors' notes and their calls are removed. The editors' square-bracketed additions in Hutcheson's notes are removed. One 1755 page mark inside a note (p. xxxix) is dropped.
- Marginal titles: 914, split at full stops and assigned to paragraphs; 345 of 350 sections have one.
- Manuscript readings: 229 of the editors' notes report the manuscript. They give 235 items: 227 from notes on the text (174 placed by the quoted words, the rest on the word before the call), 2 from notes on marginal titles (II.16.6, III.6.4; shown under the unit), 6 from bracketed additions in Hutcheson's notes (only the sentences on the manuscript). Types by the editors' wording: added 121, replaced 74, deleted 20, other 20.
- QC against the 1755 OCR (archive.org djvu text, long s read as f): 186,279 words in 40 chapters; 93.2% of the words matched; chapters 0.901–0.967; preface 0.964, subscribers 0.958, dedication 0.809 (short lines, small capitals). 27 runs of 8 or more words are not in the OCR; none has the editors' wording. They are pages the OCR reads badly (vol. I p. 124 has 1,346 characters of OCR against about 1,850).

## Step 2: the build (2026-12-16)

`tools/transcription/sys_data.py` writes the units; `tools/convert_hutcheson_system_1755.py` writes `text.json`, `layers/manuscript.json`, `provenance/README.md` and the catalogue entry.

- Units: 384. Ded, Pref.1–32, Subs, 350 sections. 720 paragraphs, 740 page breaks, 212 notes, 345 sections with marginal titles.
- Paragraphs: a line shorter than the measure ends a paragraph only when it ends a sentence; a line that starts lowercase goes on with the paragraph before. Lines that stand alone: the dedication's address and closing, the preface signature, the ends of books and volumes, the two Latin verse quotations (I.6.9, I.11.2).
- The dedication's signature (Francis Hutcheson the son) is text, not a marginal title.
- 43 printed lines split by an editors' call are joined (39 places).
- Page breaks: vol. II p. 59 has no mark in the paste; it is added before "If the legal names of our crown" (found on the scan). Vol. II p. 148 is blank. A page break at the end of a unit moves to the start of the next (43 units).
- Page links open archive.org at the page: `systemmoralphilo01hutc` (vol. I) and `systemmoralphilo02hutc` (vol. II), BookReader index = leaf − 1. Leaf = page + 66 in vol. I, page + 10 in vol. II; preface leaf = roman + 10.
- Manuscript layer: 235 items, 233 placed on words, 2 shown under the unit (II.16.6, III.6.4).
- `node tools/check_edition.js hutcheson-system-1755 work/sys/data.json`: OK.

## English

The text is English. No translation layer.

## Step 3: sources (2026-12-16)

- Hutcheson's mentions of the sources the collection holds (`tools/transcription/sys_shared.py`, `work/sys/reuse/gold.json`): 42. Cicero 17, Grotius 10, Pufendorf 7, his own *Inquiry* 6, Cumberland 2.
- Hutcheson's *Inquiry* (2nd ed., London 1726) and *Essay on the Passions* (2nd ed., London 1730): archive.org OCR (`inquiryintoorigi1726hutc`, `bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1730`), one segment a page (`tools/transcription/sys_sources.py`). The rows link to the archive.org page.
- Hutcheson's *Institutio* (1745), with its 1747 English layer.
- For his Latin quotations: Cicero, Seneca, Carmichael 1724, *De officio* 1673, Grotius 1646, Cumberland 1672 (`tools/transcription/hut_segments.py`).
- The Liberty Fund editors name places of the *Short Introduction* in their notes: 147 pairs of a System section and an Institutio section (`work/sys/ednotes.json`). They check the parallel search. They are not in the edition.
- Not in the collection: Aristotle, Shaftesbury, Butler, Locke, Pufendorf's *De iure naturae et gentium* in Latin.

## Step 4: reuse (2026-12-16)

- Shared wording (`tools/transcription/sys_shared.py`, `sys_merge.py`). English against English (*Inquiry*, *Essay*): rare word 4-grams found in at most three pages, then word alignment; a run of five matched words or more with three content words; s, long s and f as one letter. Latin against Latin in Hutcheson's Latin quotations: a run of four words or more. 106 candidates: *Inquiry* 40, *Essay* 59, Cicero 4, Carmichael 2, *De officio* 1. The F step found none.
- Claude Sonnet read all 106 (`LEAN_CHECK_PROMPT_SYS.md`): keep 34, weak 14, drop 58. Written: *Inquiry* 16 (11 match, 5 possible), *Essay* 25 (19, 6), Cicero 4 (match), Carmichael 2 (possible), *De officio* 1 (possible). The rows cover 5 of the 42 mentions.
- Parallels with the *Institutio* (`tools/transcription/sys_inst.py`, `LEAN_PARALLEL_PROMPT_SYS.md`). Candidates for each section: the two Institutio sections nearest by vocabulary (tf-idf of the System's English against the 1747 English) and the sections the editors name, at most four, given in Latin. The vocabulary search alone finds the editors' section first for 74 of 109 System sections, within two for 82, within five for 90. Claude Sonnet read all 350 sections in 35 batches and quoted both passages. Pairs: parallel 524, not parallel 219; of the parallel ones, the two agree in 482 and agree in part in 42.
- Written: 1,123 rows on 334 sections, to 192 Institutio units. Close paraphrase 500, loose paraphrase 443, shared argument 180; match 1,061, possible 62. 43 overlapping rows dropped. 107 of the editors' 147 pairs have a row. Row ids from 20000.
- The *System* is the earlier work: written in the 1730s, the *Institutio* (1742, 1745) is its compend. The rows mark parallels, not borrowing. The table says so.
- Not run: English against Latin for Grotius, Pufendorf and Cumberland. Hutcheson paraphrases them in English; the Latin pass finds his Latin quotations only. Of his ten Grotius mentions only I.2.1 names a precise place.

## Step 5: divergences (2026-12-16)

- Screen (`tools/transcription/sys_div.py screen`, `LEAN_DIV_SCREEN_PROMPT_SYS.md`, Claude Sonnet, 19 batches): 146 sections, 359 pairs (*De officio* 254, Carmichael 105). 96 pairs come from the *Institutio*'s divergences on the parallel sections. The rest are the 100 sections nearest *De officio* and Carmichael by vocabulary (against Tooke's and Silverthorne's English): two *De officio* sections and one Carmichael segment each. Verdicts: not the same question 239, follows 73, partly 27, diverges 21.
- Verify (`sys_div.py verify`, `LEAN_DIV_VERIFY_PROMPT_SYS.md`, Claude Opus, 11 batches): 87 pairs, the screen's partly and diverges pairs (*De officio* 30, Carmichael 16) and the parallel reader's "partly" pairs (*Institutio* 41). Kept 54, rejected 33.
- Written (`sys_div.py write`, `layers/divergences.json`): *De officio* 27 (diverges 12, partly 15), Carmichael 8 (2, 6), *Institutio* 19 (partly 19). Severity 1: 17, 2: 29, 3: 8.

## Step 6: glosses (2026-12-16)

- `tools/transcription/sys_gloss.py`, `GLOSS_PROMPT_SYS.md`, Claude Sonnet: every Greek run, and every Latin run found by vocabulary (words of the collection's Latin texts that are not in its English layers). 97 runs; 96 glosses (Latin 85, Greek 11); one run is not Latin. `layers/glosses.json`.

## Step 7: incoming links, checks (2026-12-16)

- Incoming links: none. No table of the collection has the *System* as its source.
- Translation flags: none. The text is English.
- `node tools/check_edition.js hutcheson-system-1755 work/sys/data.json`: OK. `node tools/check_links.js`: OK, 82 tables.
- `tools/link_editions.py` was not kept: it adds `toScore` to tables of other editions and moves three `toUnit`s of Thomasius's table against the *Elementorum*. The converter's `toUnit`s stand, as in the *Institutio* and Thomasius tables.

## Checklist

- [x] Step 0: base, witnesses, source text
- [x] Step 1: extraction script, running heads and editors' note calls removed, marginal titles separated, QC against the 1755 OCR
- [x] Step 2: units, manuscript layer, converter, edition.json, catalogue
- [x] Step 3: sources the collection holds; 42 mentions; the editors' 147 Institutio pairs as a check
- [x] Step 4: reuse: *Inquiry* 16, *Essay* 25, Cicero 4, Carmichael 2, *De officio* 1; *Institutio* parallels 1,123
- [x] Step 5: divergences: 54 (*De officio* 27, Carmichael 8, *Institutio* 19)
- [x] Step 6: glosses: 96 (Latin 85, Greek 11)
- [x] Step 7: incoming links (none), changelog 1.1, open problems, costs, checks, PR

## Costs

Measured with `python3 tools/agent_cost.py 'System|Parallels batches|Divergence (screen|verify) [dv]0' --since 2026-12-16`.

| Step | Agents | Model | Tokens | Cost |
|---|---|---|---|---|
| 4. Reuse check (106 rows) | 1 | Sonnet | 0.23M | $0.39 |
| 4. Institutio parallels (35 batches) | 12 | Sonnet | 7.30M | $16.83 |
| 5. Divergence screen (19 batches) | 6 | Sonnet | 1.18M | $1.99 |
| 5. Divergence verify (11 batches) | 5 | Opus | 1.03M | $5.19 |
| 6. Glosses | 1 | Sonnet | 0.06M | $0.11 |
| Total | 25 | | 9.80M | $24.51 |

Steps 0–2 used no agents.
