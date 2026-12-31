# Changelog: millar-historical-view-1803

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.2 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 5 rows labelled citation, in 4 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Tacitus 5 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Tacitus and Caesar (A).

## 1.1 (2026-12-28)

Built by the same scripts and `tools/transcription/mhv_early.py write`. One unit added (II.0.1); no unit id retired.

- New layer `changes-1787-1790` (variants, off by default): the readings of London 1787 (the first edition) and London 1790 (the second) where their words or letters differ from this text, in the dedication, the introduction and Books I and II, the parts they share with 1803. 279 items: 103 where 1787 and 1790 agree against 1803 (changed after 1790); 63 where 1787 alone has other words (45 places of a few words, 18 longer passages that 1787 words otherwise); 45 places where 1787 has words that 1790 and 1803 drop, and 34 where it lacks words of 1803 (three whole sentences among them, one of them in a note); 11 readings of 1790 alone; 14 and 9 places where both early prints have words more or fewer than 1803. Each item names the prints, gives their pages and links to the page of 1787 (the ECCO film) or of 1790 (the Toronto copy). Found by a collation of the OCR of both prints with the text (`tools/transcription/mil_collate.py`) and read on the page images: Claude Sonnet read 683 places in two rounds; Claude Opus checked 152 readings of the first round and all 102 of the second; Claude Opus read the last four places on the pages. Misprints of 1787, 1790 and 1803 stay as printed (1790 "tie" for "time", I.8.12; 1803 "herished", II.8.27).
- New unit II.0.1: Millar's opening paragraph of Book II (vol. II, pp. 1 and 2, "The political history of this extensive period may be subdivided into three parts"). The XML gives it in the head of Book II, after the contents of vol. II, and 1.0 put it at the end of the contents unit Cn2 with the label "BOOK II" and without its page breaks. It is now a unit of its own, with the breaks of pp. 1 and 2. 1,765 units.
- Contents: the page breaks inside the four contents are set, as read on the BSB scans: vol. I, p. xii; vol. II, pp. vi and vii (p. viii is blank); vol. III, p. iv; vol. IV, p. iv, inside "contri-buted", whose hyphen goes. Cn4 no longer ends with "BOOK II", the head of vol. IV, p. 1.
- Vol. II, pp. 263 and 482, placed between their neighbours in 1.0, were seen on the scans: leaves 270 and 489 print them.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/mhv_data.py`, `mhv_edition.py` and `tools/convert_millar_view.py`.

- Base: London 1803, the posthumous edition in four volumes, in Mark Salber Phillips and Dale R. Smith's text as Liberty Fund prints it (2006), from the Online Library of Liberty XML (title 1886). Their introduction, numbered notes, double square brackets, appendices and index are left out. Millar's notes are kept.
- Page breaks of 1803 from the XML. Page links to the Bayerische Staatsbibliothek copy on archive.org; vol. I, pp. 96 and 97, wanting there, to the copy of the Digital Library of India.
- QC: the text against the OCR of two copies of 1803, and Books I and II against 1787 and 1790, word by word (`tools/transcription/mhv_qc.py`). The places where both copies of 1803 agree against the text were read, and the doubtful ones looked at on the scans. Two readings for slips, by Claude Sonnet and Claude Opus (104 proposals), each checked on the scans of 1803 (`tools/transcription/mhv_slipcheck.py`). 44 corrections: wording and period spellings the XML changed, the editors' "[from]", and slips of the XML where the 1803 print reads otherwise (`provenance/PLAN.md`). 24 "=" signs of the XML dropped. Liberty Fund's corrections of plain misprints are kept. Misprints of 1803 that Liberty Fund prints are kept. A note the XML gives twice is given once.
- Units: title pages and contents of the four volumes; the advertisement of 1803, the dedication, the introductions of vols. I and III; vol. I, Book I; vol. II, Book II; vol. III, Book I; vol. IV, Book II; by chapter, section and paragraph. A paragraph under 300 characters joins the next. 1,764 units; 388 notes.
- Reuse (`tools/transcription/mhv_reuse.py`): 198 candidates read; 19 rows kept. Millar's *Origin of the Distinction of Ranks* 17 (Millar repeats his own sentences); Cicero, *De officiis* 1.150 and 1.151, 2.
- Glosses: 110 English translations of the Latin (109) and Greek (1) in the text and the notes, by Claude Sonnet, not checked by hand (`layers/glosses.json`).
