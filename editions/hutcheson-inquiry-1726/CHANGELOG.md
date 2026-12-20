# Changelog: hutcheson-inquiry-1726

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-20)

First version. Built by `tools/transcription/inq_data.py` and `tools/convert_hutcheson_inquiry_1726.py`.

- Base: the second edition (London 1726), "corrected and enlarg'd", in Wolfgang Leidhold's text (Liberty Fund 2008; Online Library of Liberty XML, title 2462). Leidhold's introduction and explanatory notes are left out (`provenance/PLAN.md`).
- Text: Leidhold's spelling and punctuation. He drops most of the italics of the print; the text follows him. Seven fractions, images in the XML, are read from the Boston copy (pp. 183–188, 290). One slip of the XML is corrected from the scan (p. 184). QC against the OCR of the Boston copy (archive.org `inquiryintoorigi1726hutc`): 91.5% of the words match; no run of three words or more is missing from the print.
- Units: the title page with Cicero's motto (Tit), the dedication (Ded), the preface by paragraph (Pref.1–14), the contents (Cont), Treatise I and Treatise II by section and article (I.2.3; the text before article I is .0). 183 units. Hutcheson's 73 notes and 135 marginal titles stay with their units. Page links go to the Boston copy.
- Variants: 1,220 items from Leidhold's 1,216 textual notes, with the readings of 1725, the *Alterations and Additions* (1726), 1729 and 1738 (`layers/editions.json`). Six notes stand on a marginal title or a heading and are not placed.
- Reuse: 2 rows. The motto of the title page quotes Cicero, *De officiis* I.14 and I.15, with cuts (`tools/transcription/inq_sources.py`). Hutcheson quotes no other text of the collection.
- Divergences: 13, from Pufendorf's *De officio* (5) and Cumberland's *De legibus naturae* (8), the two writers on natural law Hutcheson names. Claude Sonnet screened 244 pairs: the sections where he names them, and the 60 sections nearest *De officio* or Cumberland in vocabulary (the collection's English layers). 18 were flagged; Claude Opus kept 13 (`tools/transcription/inq_div.py`). Most concern obligation and law (II.7.1, II.7.5) and whether the moral sense or interest moves us to approve virtue (Treatise II, sections I–III).
- Glosses: English for 21 Latin and Greek passages (Cicero, Horace, Virgil, Homer, Lucretius, the maxims of the schools). The passages were listed by hand; Claude Sonnet translated them; the sources were checked by hand, and the note says where Hutcheson does not name them (`tools/transcription/inq_gloss.py`).
- Incoming links: the *System*'s 16 rows on the *Inquiry* now point to units of this edition (`tools/transcription/inq_incoming.py`). Burlamaqui 1747's 4 rows still cite the archive.org text: the input of its converter is not in the repository.
