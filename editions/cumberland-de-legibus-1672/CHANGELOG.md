# Changelog: cumberland-de-legibus-1672

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.2 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 109 flags read, 54 kept, 11 revised (type 2, severity 5, note only 4), 44 dropped (adequate 41, slip 2, misquote 1). The layer had 109 flags and has 65.

## 1.1 (2026-12-10)

- Reuse tables, Latin against Latin: 8 rows (6 match, 2 possible). Grotius, *De iure belli ac pacis* 1646: 2 rows (I.30 quotes II.2.2, the theatre simile; VIII.9 shares a commonplace with Prol. 14). Cicero: 3. Seneca: 3. The Grotius rows name the unit of that edition. Shared word runs gave 24 candidates; stems near the citations no run covers gave 3 more (`tools/transcription/cum_shared.py`). Claude Sonnet read all 27 and dropped 19: four-word stock phrases (`tools/transcription/cum_merge.py`). 6 of Cumberland's 20 mentions of Grotius, Cicero or Seneca have a row in the same §. Most of the Grotius mentions cite a chapter without quoting it.
- Divergences: 2, both partly, severity 2. Prol.1: Cumberland proves the laws of nature from their causes; he assigns Grotius's proof from the testimonies of authors and the consent of nations (Prol. 41) to the other route. VII.5: Cumberland grounds every right over things in the law of the common good; Grotius (II.2.2) grounds property in a pact. The pairs: the §§ that cite a section or chapter of Grotius, the reuse rows, Prol.1 with Prol. 41 and I.1.12, and the 60 §§ with the most words in common with a section of Grotius. Claude Sonnet screened 71 pairs; Claude Opus read the 5 it flagged and kept 2 (`tools/transcription/cum_div.py`).
- English: Maxwell's own remarks after Chapters I–V ("REMARK on Chap. I.", "General Remarks on Chap. II." and so on, with an extract of Wollaston after Chapter III) stood at the end of I.35, II.30, III.4, IV.4 and V.58, and the half-title before Chapter I at the end of Prol.30. They are left out now. The layer is aligned again: 2,869 groups, 2,125 one to one.
- Translation flags: 109 in 83 units (terminology 35, shift 28, mistranslation 17, false friend 13, addition 10, omission 6; severity 3: 2, 2: 25, 1: 82), read by Claude Sonnet (`tools/transcription/TRANSLATE_CHECK_PROMPT_CUM.md`). The six §§ whose English changed were read again after the cut.
- Glosses: English for 80 Greek passages (`tools/transcription/jbp_gloss.py --ed cumberland-de-legibus-1672`), Claude Sonnet. 7 carry a note; 3 of these doubt the Greek (`provenance/open.json`). VII.9 quotes Thucydides 6.89.6 with "χῆμα": the 1672 print has it, a misprint for σχῆμα.
- Incoming links: 11 of the 19 rows of the Burlamaqui 1747 table on Barbeyrac's French (1744) name the Latin § they translate, placed by hand (`tools/transcription/cum44_map.py`). The other 8 stand on Barbeyrac's preliminary discourse and notes, or quote a phrase too short to place.

## 1.0 (2026-12-10)

First version. Built by `tools/transcription/cum72_data.py` and `tools/convert_cumberland_de_legibus_1672.py`.

- Base: London: E. Flesher for N. Hooke, 1672, the first edition; the University of California, Berkeley copy (Internet Archive scan, archive.org delegibusnaturae00cumb). The Berkeley copy lacks the Prolegomena; they come from the University of Michigan copy (Google scan, archive.org delegibusnatura00cumbgoog). The Dublin 1720 edition, Barbeyrac's French (1744) and Maxwell's English were the other candidates (`provenance/PLAN.md`).
- Transcription: 485 scans read from the images by Claude Sonnet; Claude Opus read 153 pages again against the images and made 393 corrections (`texts/cumberland-de-legibus-1672/README.md`).
- Units: the dedication (Ded); the Alloquium ad Lectorem by paragraph (Allo.1–5); the Prolegomena by § (Prol.1–30); Capita I–IX by § (V.25 = Caput V, § 25): 35, 30, 4, 4, 58, 10, 13, 17 and 22 §§. The § number of the id is the printed § number. The text before § II of Capita I–V and VIII is § 1, which the print leaves unnumbered. Caput IX prints no § IX; the edition has no IX.9. The Contenta, the errata and the imprimatur are transcribed but are not units.
- Each page carries its scan; the page links open it on archive.org. A unit lists every page its text reaches.
- English: *A Treatise of the Laws of Nature* (London 1727), John Maxwell's translation (York University copy, archive.org treatiseoflawsof00cumbuoft), aligned by sentence within each § (223 units, 2,962 groups, 2,079 one to one). Where Maxwell numbers the §§ otherwise (Latin II §§ 28–30, VIII §§ 12–17, IX §§ 10–23), the alignment runs over the block of §§. The dedication and the Alloquium have no English: Maxwell left them out. Maxwell's front matter, footnotes, marginal summaries and appendices are left out.
- Not yet: reuse tables, divergences, translation flags, glosses.
