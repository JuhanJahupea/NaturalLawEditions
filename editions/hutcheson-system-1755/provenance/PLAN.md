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

## Checklist

- [x] Step 0: base, witnesses, source text
- [x] Step 1: extraction script, running heads and editors' note calls removed, marginal titles separated, QC against the 1755 OCR
- [x] Step 2: units, manuscript layer, converter, edition.json, catalogue
- [ ] Step 3: sources the collection holds
- [ ] Step 4: reuse
- [ ] Step 5: divergences
- [ ] Step 6: glosses (Latin and Greek quotations)
- [ ] Step 7: changelog, open problems, costs, checks, PR
