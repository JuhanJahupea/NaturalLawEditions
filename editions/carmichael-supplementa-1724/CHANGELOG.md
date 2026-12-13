# Changelog: carmichael-supplementa-1724

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-13)

First version. Built by `tools/transcription/car24_data.py` and `tools/convert_carmichael_supplementa_1724.py`.

- Base: Edinburgh: Mosman for Paton, 1724, the second edition, the last in Carmichael's lifetime; the British Museum copy (Eighteenth Century Collections microfilm, Internet Archive scan, archive.org bim_eighteenth-century_s-puffendorfii-de-offic_pufendorf-samuel-freih_1724). Glasgow 1718 and the Basel reprint of 1739 were the other candidates (`provenance/PLAN.md`). The Basel reprint (Marroquín copy, archive.org deofficiohominis00carguat) is the check copy.
- Transcription: 572 scans read from the images by Claude Sonnet; Claude Opus read 161 pages again and made 425 corrections, and read 49 pages against the Basel pages and supplied 366 lost letters in braces (`texts/carmichael-supplementa-1724/README.md`).
- Units: the dedication (Ded); Carmichael's preface by paragraph (Praef.1–17); Pufendorf's preface (AP.0, the unnumbered opening, then AP.1–9); Supplementa I–IV by article (S1.1 = Supplementum I, article 1; S2.0 and S3.0 are the openings before article I); Libri I–II by chapter and § (I.5.12 = Liber I, Caput V, § 12), 17 and 18 chapters; the Appendix by thesis (App.0, App.1–38). Each book and chapter has a heading unit (I.0.0, I.5.0) with its title and summary. The § number of the id is the printed § number; the first §, which the print leaves unnumbered, is § 1. Caput V resumes after Supplementum III under the same ids.
- Notes of a unit: Carmichael's observations (514), each under the § its heading names, with its number in brackets as the mark. An observation that runs over a page is one note.
- Each page carries its scan; the page links open it on archive.org. A unit lists every page its text or its notes reach.
- The Elenchus capitum and the errata are transcribed but are not units. The index is not transcribed.
- No English: Silverthorne's translation (Liberty Fund 2002) was not available.
- Not yet: reuse tables, divergences, glosses.
