# Changelog: culverwell-light-of-nature-1652

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-19)

First version. Built by `tools/transcription/culverwell_data.py` and `tools/convert_culverwell_light_of_nature_1652.py`.

- Base: the first edition (London: T. R. and E. M. for John Rothwell, 1652; Wing C7569), published by William Dillingham after Culverwell's death (`provenance/PLAN.md`). Text: the EEBO-TCP keyed text (A35416, CC0) of the Huntington Library copy.
- Gaps: the 586 Greek, Hebrew and Arabic passages the keyers left out and 65 illegible spots, read from the archive.org scans of the EEBO microfilm by Claude Sonnet; 353 read again on close crops by Claude Opus, who changed 166. 170 readings stay marked not sure; two blots are left unread (`texts/culverwell-light-of-nature-1652/README.md`).
- Errata: 27 of the 28 entries for the Discourse applied; the entry for p. 145 gives only a Greek word and is not placed. The erratum to p. 62 changes the title of chapter VIII to "How the Law of Nature is discovered? not by Tradition." (the print: "… not by Tradition, nor an Intellectus agens.").
- Reading text: long s as s, line-end hyphens joined, italics as keyed; spelling and punctuation as keyed. 34 punctuation marks the keyers could not name stand as a full stop before a capital, else a comma.
- Units: the title page (Tit), the dedication (Ded.1–2), To the Reader (Rdr.1–2), Courteous Reader (CR.1–12), the text, Proverbs 20.27 (Text), and chapters I–XVIII. A unit is a paragraph of the print; a paragraph under 200 characters joins the unit before it (the one after, where it ends with a colon or opens its chapter); one over 5,000 characters is cut at the first sentence end after a page break, if both parts keep 1,500. 329 units, median 913 characters, longest 4,888. Verse quotations stay in their unit, a paragraph start for each line.
- Pages: the printed page numbers; the unpaged front matter counted from the title page in brackets ([i] … [xv]). Page links open the same page of the archive.org copy.
- Corrections layer: every reading of a gap and every applied erratum, with the words of the TCP text (669 items).
- Reuse tables, the Latin Culverwell quotes against Latin sources (`tools/transcription/suarez_shared.py`, base ln): Suárez's *De legibus* (22 rows), Grotius's *De iure belli ac pacis* 1646 (7), Aquinas's *Summa theologiae* (3), Cicero (14), Seneca (4), the Digest (2), the Institutes (1). Claude Sonnet read every row: 48 kept, 5 weak (`LEAN_CHECK_PROMPT_CULVERWELL.md`).
