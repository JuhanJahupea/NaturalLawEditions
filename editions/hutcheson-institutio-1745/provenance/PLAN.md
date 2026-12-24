# Plan: Hutcheson, *Philosophiae moralis institutio compendiaria* (Glasgow 1745)

Rank 9 of `docs/NLEC_PLAN.md`, series no. 24. Edition id `hutcheson-institutio-1745`.

## Step 0: the base

Choice: the second edition, Glasgow: Robert Foulis, 1745 ("Editio altera auctior et emendatior"), in Luigi Turco's text (Liberty Fund, 2007), from the OLL PDF.

Editions in Hutcheson's lifetime: Glasgow 1742 (the first), Glasgow 1745 (the second, enlarged), the English *A Short Introduction to Moral Philosophy* (Glasgow 1747), from the 1745 text. Later Latin printings (Glasgow 1755, Dublin 1787) reprint 1745.

Options:

1. Glasgow 1742. Not chosen. It is the shorter text, without chapter I.7 and many additions. Turco marks its readings in the 1745 text, so it stays in the edition as a layer. Scan: Boston copy, archive.org `philosophiaemora00hutc`.
2. Glasgow 1745, transcribed from a scan. Not chosen. No scan of 1745 was found online. The Google Books API quota was spent.
3. Glasgow 1745 in Turco's text. Chosen. It is the enlarged text Hutcheson revised, and the text the 1747 English translates. Turco marks every substantive change from 1742. OLL holds the Latin and the English in one PDF. The user supplied its text in chat on 2026-12-15; the PDF was then fetched from its known S3 path.

## Witness

- OLL PDF, title 2059, `Hutcheson_1417_EBk_v6.0.pdf`, 395 pages; page numbers here are PDF pages, which are also the footer numbers. Pages 19–178 hold the Latin: the 1745 title page (p. 19), the preface "Juventuti academicae salutem" (pp. 22–23), the mottos (pp. 23–24), Libri I–III (pp. 28–178). Pages 179–352 hold the 1747 English; pages 353 ff. Turco’s endnotes.
- Turco's marks in the Latin: {added in 1745}; <1742 text dropped in 1745>; [1745] [1742] a change; a single [1742] after words: the 1742 reading of as many preceding words. He leaves more than half of the changes of style unmarked (his note on the text).
- Check copy: Dublin 1787, "editio altera" (the 1745 text), archive.org `bim_eighteenth-century_philosophiae-moralis-ins_hutcheson-francis_1787`, 301 scans. Used for the Greek and for the QC of the PDF text.
- Left out: Turco's introduction, note on the text, endnotes and index; the 1747 title page.

## Step 1: the text

No transcription. `tools/transcription/hut_pdf.py` reads the PDF blocks; `tools/transcription/hut_data.py` builds the units, the 1742 readings and the English.

- Greek: the PDF text lost every Greek letter with a breathing, a grave or a circumflex ('?'). 49 strings restored (`provenance/greek.json`): 45 read on the 1787 scans by two Claude Opus readers (`tools/transcription/GREEK_PROMPT_HUT.md`), 4 restored without a scan (three in the English notes). Modern polytonic Greek. Turco's words kept where 1787 differs (g01, g02, g06).
- Note calls: Turco's numbered calls are removed. They were found by aligning the candidate digits with the 663 endnote entries in order (dynamic programme). Hutcheson's notes (*, †, ‡, §) stay as notes of the unit.
- QC: the Latin of the PDF collated with the archive.org OCR of the 1787 reprint (`tools/transcription/hut_data.py`, FIX list, 54 entries): 18 words run together, 22 letters misread (long s read as f and the like: "sines" for "fines", "soeda" for "foeda"), 4 broken brackets, 2 Turco comments inside Hutcheson's notes, 2 title-page small capitals, 6 misprints inside Turco's 1742 readings (no scan checked).
- Kept as printed: obversantes, beneficientiae, liquidae, fluxam, arbitratui, creentur, adimuntur, deserendus.

## Units

- Tit: the 1745 title page. Praef.1–5: the preface by paragraph (unnumbered in the print). Mot: the mottos. Libri I–III by chapter and section (II.4.3 = Liber II, Caput IV, section III). 216 units.
- A section number Turco supplies in brackets ("[III.]") marks a section the print does not number: III.1.3 is flagged unnumbered.
- Chapter I.7 is new in 1745: every section carries one "added" item.

## The 1742 layer

`layers/changes-1745.json`, kind variants, 883 items: added in 1745 451, changed 330, dropped 102. The 1742 readings (432) stand struck through where 1745 drops them. The readings are Turco's; they were not checked against a 1742 copy.

## English

- *A Short Introduction to Moral Philosophy* (Glasgow 1747), in Turco's text, from the same PDF. The 1747 reading: Turco's {additions} of the translator kept, the Latin he prints in <angle brackets> (omitted by the translator) and his [renderings] dropped.
- Turco's comments inside the English notes (52 brackets) are removed. 110 English notes.
- 215 units; the title page has none. Five sections the 1747 print starts inside a paragraph are cut at their number (I.2.6, II.6.4, II.9.12, III.7.12, III.8.12).
- Aligned by sentence length (`tools/transcription/en_align_hut.py`): 1,742 groups, 1,244 one to one.

## Sources the collection holds

- Carmichael's *De officio* with Supplementa and Observationes (1724): the preface names Carmichael as the best commentator on Pufendorf's smaller book.
- Pufendorf, *De officio* 1673: named in the preface as a source of the compend.
- Cicero: named in the preface (*De officiis*, *De finibus*, the Tusculans).
- Grotius 1646 and Cumberland 1672: named in the notes.
- Hutcheson's *Inquiry* (1726) and *Essay on the Passions* (1730) are in the collection as English OCR texts; English against Latin, not run.
- Not in the collection: Aristotle, Marcus Aurelius, Epictetus, Locke, Shaftesbury. Hutcheson's *System* came in on 2026-12-16 (`hutcheson-system-1755`); its parallels with the *Institutio* are a table of that edition.

## Checklist

- [x] 0. Witness: Turco's 1745 text in the OLL PDF; check copy Dublin 1787.
- [x] 1. Text from the PDF; Greek restored from 1787; QC against the 1787 OCR.
- [x] 2. Units, the 1742 layer, the English layer.
- [x] 3. Sources. Hutcheson names Cicero (8 mentions), Grotius (7), Pufendorf (8), Carmichael (4), Cumberland (3); Aristotle, Plato, Harrington, Hobbes, Shaftesbury, Barbeyrac are not in the collection.
- [x] 4. Reuse, Latin against Latin (`tools/transcription/hut_shared.py`, `hut_merge.py`, `hut_segments.py`): Carmichael's own words, *De officio* 1673, Grotius 1646, Cumberland 1672, Cicero, Seneca. 92 candidates; Claude Sonnet read all of them (`LEAN_CHECK_PROMPT_HUT.md`) and dropped 24. Cicero 47 rows (44 match, 3 possible); Carmichael 17 (13, 4); *De officio* 4. Grotius, Cumberland and Seneca: none kept.
- [x] 5. Divergences from *De officio* and Carmichael (`tools/transcription/hut_div.py`): 220 pairs on 80 sections screened by Claude Sonnet (the 70 sections nearest *De officio* by vocabulary and the sections with reuse rows); 39 flagged; Claude Opus kept 32 (*De officio* 25, Carmichael 7).
- [x] 6. Incoming links. None: no table of the collection has the *Institutio* as its source.
- [x] 7. Glosses (50 Greek passages); translation flags (114 in 82 units); catalogue; checks (`node tools/check_edition.js`, `node tools/check_links.js`); changelog.
- [x] Cost: agent calls and tokens per step (below). 3.3M agent tokens with cache reads, $8.09.

## Costs

| Step | Agents | Model | Cost |
|---|---|---|---|
| 1. Greek check on the 1787 scans | 2 | Opus | $1.68 |
| 4. Reuse check (4 batches) | 2 | Sonnet | $0.42 |
| 5. Divergence screen (10 batches) | 5 | Sonnet | $1.09 |
| 5. Divergence verify (5 batches) | 3 | Opus | $2.75 |
| 7. Glosses | 1 | Sonnet | $0.08 |
| 7. Translation flags (24 batches) | 8 | Sonnet | $2.07 |
| Total | 21 | | $8.09 |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 114 flags read, 70 kept, 19 revised, 25 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/hutcheson-institutio-1745/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_hut.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
