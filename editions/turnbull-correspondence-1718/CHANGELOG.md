# Changelog: turnbull-correspondence-1718

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/tel_data.py`, `tel_qc.py`, `tel_edition.py`, `tel_reuse.py`, `tel_slips.py`, `tel_gloss.py` and `tools/convert_turnbull_life.py`. One of eight editions made from *Education for Life* (`editions/turnbull-correspondence-1718/provenance/PLAN.md`).

- Base: twenty letters of Turnbull, 1718–1741, and Andrew Millar's postscript to letter 15, in M. A. Stewart and Paul Wood's text as Liberty Fund prints it in *Education for Life* (2014), from the Online Library of Liberty XML (title 2830). The manuscripts are in the British Library, Edinburgh University Library and the National Library of Ireland. The editors' notes are left out. Their angle brackets, which supply letters and words lost or left out in the manuscripts, are kept (33).
- No scan of the manuscripts is open. The edition has no page breaks and no page links.
- QC: no witness beyond the editors' text. Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus): 1 proposal ("other wise", L.16.1), not taken: Liberty Fund's printed text reads so.
- Units: one division, the letters, by letter and paragraph (L.1.1 to L.20.1). The head of each letter (number, addressee, place, date, manuscript) is its title. A paragraph under 300 characters joins the next. 42 units; no notes.
- Reuse (`tools/transcription/tel_reuse.py`): 13 candidates read; none kept. Letter 16 (7 April 1739) sums up the plan of the *Principles of Moral and Christian Philosophy* (1740); the rows go from the *Principles* to the letter and belong to that edition.
- Glosses: 3 English translations of the Latin in the letters (Claude Sonnet).
- No divergences and no English layer: the text is English.
