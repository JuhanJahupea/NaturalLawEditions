# Bayle, *Commentaire philosophique sur ces paroles de Jésus-Christ, Contrain-les d'entrer* (1686–1688)

Page transcription of the first editions, made for the edition `bayle-commentaire-1686`. All four volumes bear false imprints ("Cantorbery: Thomas Litwel", "Hambourg: Thomas Litwel"); they were printed at Amsterdam.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `BAY86A.json` | 294 (3–296) | Toronto, Kelly Library, archive.org `commentairephilo01bayl` | Tome I (1686): title; *Le Libraire au lecteur*; *Discours préliminaire* (pp. i–lxx); the table of both tomes; the errata note; Part I, chapters I–X (pp. 1–192) |
| `BAY86B.json` | 398 (7–404) | `commentairephilo02bayl` | Tome II (1686): title; Part II, chapters I–XI (pp. 193–584) |
| `BAY87.json` | 274 (7–280) | `commentairephilo03bayl` | Part III (1687): title; the author's letter to his publisher; the preface; the commentary on Augustine's letters (40 extracts, each with a *Réponse*, pp. 1–233); the table; the errata |
| `BAY88.json` | 468 (5–472) | `suplementducomme00bayl` | *Suplément du Commentaire philosophique* (1688): title; the preface; the table of chapters; chapters I–XXXI (pp. 1–395); the errata |

Scan = archive.org page image n + 1. Printed page = scan − 102 in BAY86A (from scan 103), scan + 184 in BAY86B (from scan 9), scan − 14 in BAY87 (from scan 15), scan − 72 in BAY88 (from scan 73). Misprinted page numbers: p. 208 of BAY86B is printed "108" (scan 24); p. 164 of BAY88 is printed "64" (scan 236).

## Method

- Images: the page images (`tools/transcription/fetch_pages.py <item> <siglum> <first> <last>`).
- First reading: Claude Sonnet subagents by `tools/transcription/TRANSCRIBE_PROMPT_BAY.md`, a pilot, then batches of 20 scans. Diplomatic: long s, accents, `&`, italics, capitals, line breaks and line-end hyphens as printed. Markers: `<<TITULUS>>`, `<<LIBRAIRE>>`, `<<DISCOURS>>`, `<<LETTRE>>`, `<<PREFACE>>`, `<<TABLE>>`, `<<PARTIE>>`, `<<CHAP n>>`, `<<AUG n>>` (an extract of Augustine), `<<REPONSE>>`, `<<H>>` (another heading), `<<P>>`, `<<ERRATA>>`. Notes are listed with their marks; calls are `[^mark]` in the text.
- Mechanical repairs (`tools/transcription/bay_fix.py`): catchwords copied as the page's last line moved to `catch` (73); look-alike Cyrillic and Armenian letters (4); `<<P>>` set on its own line (271); the space before a comma or a full stop removed (1,242). The print sets a space before `;`, `:`, `?` and `!`; it is kept.
- Second reading (`tools/transcription/CHECK_PROMPT_BAY.md`): Claude Opus read the 1,418 pages again against the images, in 58 batches of 25 pages. 521 corrections: long s 117, accents 105, word 79, markers 74, italics 46, punctuation 45, other 39, hyphens 9, lines 7. Applied by `tools/transcription/apply_check_praedae.py --vol <siglum>`.
- Accent vote (`tools/transcription/bay_accent_vote.py`): an accent change of the second reading is set against archive.org's OCR of the same page; where the OCR has the first reading's form and not the second reader's, the first reading stands. 85 accent changes were turned down this way; they are kept in the check logs as "rejected".
- Witnesses for lost letters: the Toronto copy of tome I repeats pp. 26–27 and lacks pp. 28–29 (the opening of chapter II); those two pages are read from the copy in Early English Books (`bim_early-english-books-1641-1700_commentaire-philosophiqu_bayle-pierre_1686`, images 132–133; the page files say `"witness": "EEBO"`). Letters hidden in the gutter of BAY88 scans 146 and 438 and two words under a stain on BAY86B scan 71 are supplied from the edition of Rotterdam 1713 (archive.org `bub_gb_dhg__JPlTH8C`, `bub_gb_E1cCm1pvqfIC`); each page's `notes_scan` says so.
- Checks (`tools/transcription/qc_bay.py <siglum>`): every scan has a file; page numbers in sequence (breaks only at the two misprints); chapters, Augustine's extracts and answers in order; note calls against notes (one note on BAY87 scan 144 has no call); catchwords against the next page's first word (17 differ, slips of the print or the reader's spelling of a damaged word).
- 36 marks of doubt remain: "[?]" for a letter not read, "[...]" for letters lost.

## The print

- Tome I's errata note (scan 102) says that the title of chapter X of Part II ends at "quoi qu'elle ne le faſſe pas toûjours"; the rest, set as part of the title, begins the chapter. Part III's errata (scan 278) correct one reading (p. 208, "a aimé" for "a armé"). The *Suplément*'s errata (scan 468) correct seventeen readings and say that a paragraph of p. 205 is a heading.
- Part III numbers its extracts I–XL. The numeral of extract XXIV (scan 172) is misprinted.
