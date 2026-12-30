# Changelog: delolme-constitution-1784

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-30)

- New layer "1775 edition" (`layers/changes-1775.json`, a variants layer, off by default): the readings of De Lolme's first English edition, London 1775, where its words differ from this text, each dated by London 1777 and London 1781. Built by `tools/transcription/dlc_1775.py write`, which also writes the layer's marks into `work/delolme/data.json`; `tools/convert_delolme.py` reads them back and checks them against the layer. `text.json` is unchanged.
- 1,709 items:
  - 778 changed, 392 added and 287 dropped words in the parts 1775 shares with 1784;
  - 241 paragraphs and notes not in 1775: 116 added in 1781, 95 in 1784, 15 by 1781, 15 not dated (13 notes and 2 paragraphs that the OCR of 1777 and 1781 does not place);
  - 6 passages of 1775 that 1784 drops: its note to I.3 ¶ 8 (dropped in 1781, its argument moved to II.20), a note and a paragraph after II.17 ¶ 28, the last paragraphs of II.17 (after ¶ 50), the end of II.18 ¶ 16 and a note to II.18 ¶ 22 (all dropped in 1784);
  - the title page of 1775, and its dedication to Willoughby Bertie, Earl of Abingdon, which 1777 and 1781 lack;
  - II.20 ¶ 10–11, which stand in I.3 after ¶ 7 in 1775 and 1777 and moved in 1781;
  - one place where the two copies of 1775 differ.
- Dating: the type names the edition that first reads as 1784, by the OCR of two copies of 1777 and the film of 1781. Of the 1,465 items of words, passages and front matter, 686 date to 1777, 239 to 1781 and 409 to 1784; for 131 one print or both do not decide.
- How it was found:
  - each part of a unit (its text, then each note) was aligned word by word with the OCR of two copies of 1775 (the ECCO film and the Google copy, one setting);
  - 1,343 places where both OCRs read the same words, other than this text's, are taken by script;
  - 216 places were read on crops of both copies by Claude Sonnet: 166 where the OCRs differ, and 50 of more than six words;
  - Claude Opus read a blind sample of 36 places, then 73 more: the places the crops did not show, the Sonnet readings no OCR supports, a sample of those that read as 1784, the places at a part's edge, the places where 1775 lacks only short words, and the long 1775 note to I.3 ¶ 8;
  - two places that round could not place (II.18 ¶ 6 and ¶ 22) were read from the images of pp. 413–414 and 421–422 in the write step;
  - a reading of higher priority sets aside those of lower priority in the words it covers (write step, then Claude Opus, then Claude Sonnet, then the script): 139 readings set aside;
  - 6 places are left out because a copy of 1784 reads as 1775 there (the base text or a shared OCR fault).
- Error measured:
  - The script against Claude Opus's blind reading of 36 places it confirms: 2 wrong (5.6%). In I.2 ¶ 18 1775 adds "Aristocracy, and", which the script reads as a change of "Despotism"; in I.4 ¶ 18 1775 reads as 1784.
  - Places the script confirms at a part's edge: 3 of 14 wrong. Places where 1775 lacks only words of one or two letters: 4 of 30 wrong (1775 has the word), and 5 more are part of a larger change. All 44 were read again by Claude Opus, and the layer follows its readings.
  - Claude Sonnet's readings that read as 1784: 0 wrong in a sample of 6.
- The two copies of 1775:
  - The dedication is a press variant. The film reads "BY HIS MOST OBEDIENT HUMBLE SERVANT"; the Google copy reads "BY HIS LORDSHIP'S MOST OBEDIENT HUMBLE SERVANT".
  - In the note to I.2 ¶ 6 the film reads "pro bono Publico", as 1784; the Google copy reads "Publica". The layer follows the film and gives the Google reading as an item.
- The note to II.17 ¶ 46 is not on p. 403 of 1775. It is taken as not in 1775; p. 402, where the paragraph begins, was not seen.
- Not compared: capitals, punctuation, italics, figures, word division, the chapter headings and the contents. Not found: places where neither OCR of 1775 differs from this text, and differences the OCR rules set aside as noise. Misprints of 1775 stay as printed ("regugular", "Poople", "Fredom").
- Glosses (`layers/glosses.json`, 124 items):
  - 5 French glosses added: "Pays de Droit écrit" (I.1 ¶ 18, note) and the royal answers to bills in I.4 ¶ 18. Claude Sonnet translated them. The 5 French passages that De Lolme translates himself are not glossed.
  - The 26 sources the 1.0 merge dropped are back. The present `sys_gloss.py` merge keeps 12. `tools/transcription/dlc_glossfix.py` restores the other 14, each checked against De Lolme's short citation forms ("Tit. Liv.", "Cic.", "Tully", "Stat.", "Dig.", "Mag. Char.") in its note or paragraph.
- "sailed" (II.20 ¶ 19, note): the three copies of 1784 and the film of 1781 have a long s, read by Claude Opus (sure on two of them). The reading stays "sailed".

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/dlc_data.py`, `dlc_edition.py` and `tools/convert_delolme.py`.

- Base: London 1784, the fourth edition, De Lolme's last revision of his English version, in David Lieberman's text as Liberty Fund prints it (2007), from the Online Library of Liberty XML (title 2089). His introduction, notes, double square brackets, guide to further reading and index are left out. De Lolme's notes are kept.
- The French original (Amsterdam 1771) is not in the collection (`provenance/PLAN.md`, step 0).
- Pages: the 1784 page breaks of the XML; each page linked to its leaf of the New York Public Library copy on archive.org (`constitutioneng06lolmgoog`).
- QC: the text against the OCR of three copies of 1784, word by word (`tools/transcription/dlc_qc.py`). 131 places where two or three copies agree against the text were read. Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal checked against the three copies. 15 slips corrected from the print (`provenance/PLAN.md`). The misprints of 1784 are kept ("resolulution", "beomes").
- Units: the title page, the dedication, the contents; the advertisement, its postscript and the introduction; Book I, chapters I–XIV; Book II, chapters I–XXI. A paragraph under 300 characters joins the next. 761 units; 263 notes.
- Reuse (`tools/transcription/dlc_reuse.py`): 68 candidates read; 10 rows kept, all Cicero, whom De Lolme names in his notes.
- Glosses: 119 English translations of the Latin and the Greek in the text and the notes (Claude Sonnet). The French is not glossed.
- No divergences and no English layer: the text is English.
