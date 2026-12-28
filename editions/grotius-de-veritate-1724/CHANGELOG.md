# Changelog: grotius-de-veritate-1724

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-28)

Readings settled on the scan's original page images (`tools/transcription/ver24_doubts.py`).

- Images: the Google scan's lossless PNGs (archive.org bub_gb_yT1XXJjh-24C, `_images.tar`), which read better than the JPEG halves of the first readings. Round 1: 113 places on 77 pages, 97 crops, read by Claude Opus. Round 2: the 25 places round 1 left open and the second "Abrama" of scan 86, on enlargements three times or on the whole notes, read by Claude Opus again.
- Marks of doubt: 36 of the 50 places (53 marks) settled, 31 of them in the Greek of the notes: compendia of κατά, μετά, μέν, περί and the articles τὸν, τῶν, τῆς, ligatures (κτ, σθ, ου), and blotted letters. 14 places remain marked. At 8 of them the mark now stands where the print has the doubt: a word read from the sense under a blot or worn type ("[tanquam?]", "[potuit?]", "[Germanorum?]", "[Habet?] id", "[Hexaëmeron?]", "[ἀδεξίβιν?]"), "[?]φ" for "[ὑφ'?]" (no apostrophe printed), "I[?]I." for "I. [?]." (a middle I that barely printed). 4 are unchanged; at 2 a letter did not print.
- The second readers' remarks: 64 places read again. 44 readings changed: 35 in the italic of the notes (a read as æ 33 times, œ as æ twice), 9 Greek articles and letters (Κάδμου, σήματα, ἕτεραι, Δανιῆλον, παρὰ τὸν, διὰ τῆς, τὸν δὲ τυραννοῦντα). 17 confirmed. 2 now carry a mark of doubt ("τῶν Βαιτυλί[?]ν", the article read and the ending not; "[Hebræas?]"); 1 is open ("præcipuæ", scan 16: æ or a).
- Seven readings outside these places, seen on the same crops (scans 59, 135, 265, 319, 344): "munere vitæ", "ſæculorum certis", "ea quæ capiant", "ἐκ Βυζαντίου", "τε τῆς Ἐφέσου", "ἐκ τῶν ἐν Μακεδόσι", "τὸν δὲ ἀέρα".
- Misprints stay as printed: "χωρίτας" (for χωρίσας), "ἐπιχαρίοισι" (for ἐπιχωρίοισι), "οὖκ" (for οὖν), "με" (for μεθ᾽), "rominibus" (scan 311) for "[nominibus?]"; "hamanæ", "Bræiverat" and "Praterea" confirmed; "ἐκλελῦσθαι" with its circumflex.
- 16 marks of doubt remain in 16 places.
- Glosses: 87 moved to the new text; the passage of 19 changed with the readings; 6 translations and 47 notes revised by Claude Opus where a reading changed the sense or settled a doubt they spoke of. Several glosses are still runs cut at the old marks.
- English layer: rebuilt; only offsets move. Reuse: two rows against *De iure belli ac pacis* (I.2, I.16 note 20) moved to the new text.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/ver24_data.py` and `tools/convert_grotius_de_veritate_1724.py`.

- Base: Le Clerc's third recension (*Editio adcuratior*, The Hague: Vaillant and Prevost, 1724), the text John Clarke translated and Liberty Fund prints in English. Naples copy, Google scan (archive.org bub_gb_yT1XXJjh-24C). Grotius's own last edition (Paris 1640) lacks Le Clerc's notes and books (`provenance/PLAN.md`).
- The Naples copy lacks pp. 242 and 260. Their text and notes come from the London reprint of 1755 (archive.org hugogrotiusdeve00clergoog), which follows the recension of 1724; their page breaks link to that copy.
- Transcription: 398 pages read from the images by Claude Sonnet; Claude Opus read all of them again: 701 line corrections, and the notes of 271 pages read again whole, most of them for the Greek (`texts/grotius-de-veritate-1724/README.md`). 53 marks of doubt remain.
- Reading text: long s as s; line-end hyphens joined; no space before a comma, colon, semicolon, question or exclamation mark; spelling, accents, ligatures and italics as printed. Running heads, signatures and catchwords are left out.
- Units: the title page (Tit); Le Clerc's dedication (Ded) and his two addresses to the reader (Lect.1, Lect.2); Grotius's dedication to Bignon (Big); the Analysis (Anal); the sections of Books I–VI (I.1 … VI.11); the addenda to the notes of Book III (III.Add); the printer to the reader (Typ); the Loca praetermissa, one unit for each page of the notes it completes (Loca.1 … Loca.8); Le Clerc's *De eligenda inter dissentientes Christianos sententia* (El.1 … El.13) and *Contra indifferentiam religionum* (In.1 … In.5); the testimonies on Grotius and the Church of England (Test.0 … Test.3). 145 units, 920 notes. The print numbers the notes by opening, so a unit's notes may run 1, 2, 1, 2, 3.
- English layer: Clarke's translation with Le Clerc's notes and additions, London 1829, from the Christian Classics Ethereal Library, aligned by sentence to 132 units (1,079 sentences). The title page, the dedication, the Analysis, the addenda, the printer's address and the Loca praetermissa have none; Clarke's own dedication and preface have no Latin. Liberty Fund's edition (2012) prints Clarke's text of 1743 and is not used.
- Reuse (`tools/transcription/praedae_shared.py ver`, every row read by Claude Sonnet in `praedae_merge.py ver`): 49 rows. Grotius's *De iure belli ac pacis* 18 (repeated quotations and Latin versions; its notes, printed in 1642, are later than the annotations of 1640, as the table's `dating` says); *De jure praedae* 4; Cicero 17; Seneca 10. Left out: 60 rows of shared stock words or quotations of a third author.
- Divergences: none. Claude Sonnet screened 56 pairs of a section of Books I–VI and a section of *De iure belli ac pacis* (shared wording or vocabulary): 7 follow, 1 partly diverges at low confidence (II.12 against I.3.3, on revenge), the rest treat other questions (`tools/transcription/praedae_div.py ver`).
- Incoming links: none. No text of the collection cites Grotius's *De veritate*.
- Glosses: English for 472 Greek passages of the text and the notes.
