# Changelog: filmer-patriarcha-1680

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-30)

First version. Built by `tools/transcription/fil_data.py`, `fil_edition.py` and `tools/convert_filmer.py`.

- Base: London 1680, the first edition, sold by Walter Davis, in the EEBO-TCP keyed text of the Bodleian copy (A41308, Wing F922). The Online Library of Liberty text (title 221) gives the other setting of 1680 (Chiswell), modernized; it is a check witness. Why: `provenance/PLAN.md`, step 0.
- Pages: the print's, each placed on its leaf of the EEBO film of the same copy. The print's "101" for p. 110 is given as 110.
- Units: the title page with the caption of the frontispiece, Heylyn's letter, the contents, the errata, chapters I to III by the print's numbered sections, each chapter opening with the list of its sections. 53 units; 3 marginal notes. The print's "(12.)" and "(15.)" for sections 11 and 14 of chapter III follow the true sequence.
- Corrections layer, 78 items: the erratum of 1680 applied (Calume to Calvin, I.1); the Greek the keyers left out, read on the page images (7 places; the misprint "χειταὶ" in II.17 kept and noted); 70 keying slips corrected on the page images (65 of them italic I keyed for the print's J). Misprints of the print stay as printed.
- Side titles: the items of the chapter lists, as corrected.
- Layer "1685 edition": Bohun's edition of 1685 against this text, 204 items (words changed 102, dropped 7, added 30; passages added 18; notes added 47). Read by Claude Sonnet, checked on the page images by Claude Opus.
- Reuse: Filmer's other tracts (`filmer-tracts-1679`), 43 rows (direction derivative); Bellarmine, *De laicis*, 14 rows; Suárez, *De legibus*, 13 rows, each with a reading of how Filmer's English renders the Latin (2 rows `alters`).
- Layer "Divergences": 12 places where Filmer answers Bellarmine or Suárez and rejects what they hold.
- Layer "Translations": 30 glosses of the Latin and Greek, by Claude Sonnet.
- Source text `filmer-tracts-1679`: Filmer's other political tracts as the collection of 1679 prints them (EEBO-TCP A41303, gaps filled from A41307), for the editions that quote them.
