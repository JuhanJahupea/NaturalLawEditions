# Changelog: hutcheson-passions-1728

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-23)

- Reuse: a table on Hutcheson's letters in the exchange with Gilbert Burnet (`hutcheson-burnet-letters-1735`; London Journal, 1725, in the reprint of 1735). 12 rows: section I of the Illustrations on the Moral Sense (IV.1.2 to IV.1.36) reworks Hutcheson's letter 6. Each row links to the paragraph of the letter. The table's dating header says the letter of 1725 is the earlier text (`tools/source_dating.py`). Found by `tools/transcription/hoc_reuse.py`, written by `tools/transcription/hoc_passions.py`; Claude Opus read the 14 runs found and kept 12. Family HL.
- `tools/convert_hutcheson_passions_1728.py` names the new text and applies the dating headers. The other tables, the text and the layers are unchanged.

## 1.0 (2026-12-20)

First version. Built by `tools/transcription/pas_data.py` and `tools/convert_hutcheson_passions_1728.py`.

- Base: the first edition (London 1728) in Aaron Garrett's text (Liberty Fund 2002; Online Library of Liberty XML, title 885). Garrett's introduction, notes and index are left out (`provenance/PLAN.md`).
- Text: Garrett's spelling, punctuation and italics, which are those of 1728. Repairs of the XML: spaces lost after 141 italic runs and before 2 small-capital runs; two misreadings of the long s (slaking, III.5.5; furca, III.6.2); three Greek letters coded wrongly; two of Garrett's page marks, checked on the film. QC against the OCR of the ECCO film (archive.org `bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1728`): 91% of the words match; the differences are OCR noise, page offsets and Garrett's word division.
- Units: the title page (Tit), the preface by paragraph (Pref.1–19), the contents (Cont), Treatise III by section and article (III.2.4), Treatise IV by section and paragraph (IV.1.28) and its section VI by article (IV.6.5). 212 units. Hutcheson's 55 notes and 93 marginal titles stay with their units. Page links go to the ECCO film.
- Variants: 437 items from Garrett's textual notes, with the readings of the third edition (London 1742) (`layers/editions.json`). 416 are placed on their 1728 words. 21 are not: four notes whose lemma is not found, five remarks of Garrett and the twelve footnotes 1742 adds.
- Reuse: 29 rows (`tools/transcription/pas_sources.py`). Hutcheson's references to his *Inquiry* (20), to Grotius, *De iure belli ac pacis* (2), to Barbeyrac's notes on Grotius (1) and on Pufendorf (1), and to Cicero (5). The Pufendorf row cites Barbeyrac's French of 1734; Hutcheson does not say which edition he read.
- Divergences: 8, from Cumberland's *De legibus naturae* (6) and Pufendorf's *De officio* (2), whom Hutcheson names (IV.4.2). Claude Sonnet screened 246 pairs: the sections that name them, and the 60 sections nearest *De officio* or Cumberland in vocabulary. 10 were flagged; Claude Opus kept 9; one fell below the threshold (`tools/transcription/pas_div.py`). They concern the ultimate end of desire (IV.1.12–13), what obligation means (IV.1.28), what fitness means as a mark of good (IV.2.11), whether rewards can bring men to seek the good of others (III.1.3) and why false speech is evil (IV.3.8).
- Glosses: English for 39 Latin and Greek passages (Horace, Virgil, Lucretius, Juvenal, Persius, Lucan, Homer, Cicero, the terms of the schools). The passages were listed by hand; Claude Sonnet translated them; the sources were set by hand, and the note says where Hutcheson does not name them (`tools/transcription/pas_gloss.py`).
- Incoming links: the *System*'s 25 rows on the *Essay* now point to units of this edition (`tools/transcription/pas_incoming.py`). Burlamaqui 1747's rows still cite the archive.org text of 1730 (`hutcheson-passions-1730`).
