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

## Units (planned)

- Ded: the son's dedication to Edward Synge. Pref.1–n: Leechman's preface by paragraph. Subs: the list of subscribers, one unit.
- Books I–III by chapter and section: Book I 11 chapters (Part II from chapter VI), Book II 18, Book III 11; 40 chapters, about 340 sections.
- The print repeats or skips section numbers (I.7 has no VIII; I.9 has VI and XVI twice; III.5 V twice; III.7 IV twice; III.9 X twice; III.11 III twice). Ids follow the order; the printed numeral is kept as the label and flagged.
- Hutcheson's marginal titles stand in the paste as separate lines between paragraphs. They become a field of the unit, not body text. Hutcheson's notes (*, †, ‡, §) stay as notes of the unit.

## The manuscript layer

Decided 2026-12-16 (user): the manuscript readings the editors report become a layer, `layers/manuscript.json`, kind variants, by the precedent of Turco's 1742 readings in the *Institutio*. Each item gives the 1755 words and the manuscript reading as the editors state them ("X replaces Y", "X is inserted", "X is crossed out"). Source: the 237 "GUL Ms." notes. The editors' other notes stay out. The readings are the editors'; they were not checked against the manuscript.

## English

The text is English. No translation layer.

## Checklist

- [x] Step 0: base, witnesses, source text
- [ ] Step 1: extraction script, running heads and editors' note calls removed, marginal titles separated, QC against the 1755 OCR
- [ ] Step 2: units, manuscript layer, converter, edition.json, catalogue
- [ ] Step 3: sources the collection holds
- [ ] Step 4: reuse
- [ ] Step 5: divergences
- [ ] Step 6: glosses (Latin and Greek quotations)
- [ ] Step 7: changelog, open problems, costs, checks, PR
