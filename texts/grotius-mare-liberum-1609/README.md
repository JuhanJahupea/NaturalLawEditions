# Grotius, *Mare liberum* (Leiden: Elzevir, 1609)

Page transcription of the first edition, made for the edition `grotius-mare-liberum-1609`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `MLB09.json` | 80 (12–91) | Koninklijke Bibliotheek, The Hague, 893 G 6 (archive.org ned-kbn-all-00009105-001, Early European Books) | title page, list of chapters, dedication with errata, text (pp. 1–66), the letters of the King of Spain |

Scan = page of the item's PDF = archive.org image (leaf) + 1. Scans: 12 title page; 13 "CAPITA DISSERTATIONIS."; 14–23 the dedication "AD PRINCIPES POPVLOSQVE LIBEROS ORBIS CHRISTIANI" (unnumbered), the errata at the foot of 23; 24–89 the text, pp. 1–66, chapters I–XIII (chapter starts: I 24, II 27, III 30, IV 32, V 36, VI 59, VII 61, VIII 75, IX and X 78, XI 80, XII 82, XIII 85), "FINIS." on 89; 90–91 a notice and the letters of the King of Spain in Latin. Not transcribed: the binding, blank leaves and the leaves after 91.

## Method

- Images: the item's PDF, rendered by `tools/transcription/render2.py`. Colour, with the facing page's edge and a ProQuest banner.
- First reading: Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_MLB09.md`, in 4 batches of 20 scans. Diplomatic: long s as ſ, u/v and i/j as printed, the -que abbreviation as "q;", a bar over a vowel as the vowel with a combining tilde, "&", æ, œ and ę as printed, line breaks and line-end hyphens kept, italics marked, Greek in its script. Markers: `<<TITULUS>>`, `<<CAPITA>>`, `<<DEDICATIO>>`, `<<ERRATA>>`, `<<CAP n>>`, `<<P>>`, `<<FINIS>>`, `<<APPENDIX>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_MLB09.md`): Claude Opus read every page again against the image, in 8 batches of 10. No OCR of the 1609 print is good enough to check against (the words the archive.org OCR and the 1618 edition's OCR lack: 19.6%, most of them the OCR's misreadings of ſ, ligatures and abbreviations). 262 corrections: punctuation 119 (mostly a space before a comma), tildes 52 (the first readers wrote precomposed macrons), long s 21, italics 20, words 16, Greek 15, u/v 12, accents 5, other 2; side notes replaced on 22 pages. Applied by `tools/transcription/apply_check_praedae.py --vol MLB09`; `tools/transcription/fix_praedae.py` took out 244 more spaces before commas.
- Marks of doubt left: 7, on scans 12 (the date of the imprint), 13 (3, letters lost at the right edge), 27, 61 and 72.

## The print

- Page 66 is printed "42" (scan 89). The errata at the end of the dedication (scan 23) correct the text; they are listed, not applied here; the edition applies all sixteen (`tools/transcription/mlb09_data.py`). The print has no paragraph breaks inside the dedication or a chapter; ten places set two words without a space (perſuadereconantur, multaChriſtum, Adutrumq; ...), spaced in the edition.
- The italic ß-shaped ligature of ſs: the first readers wrote it ſſ in the dedication (scans 13–21); the second readers wrote ſs on scans 27–71 where they read it. Both read as "ss".
- A swash italic capital I in the chapter titles is written "J" on scans 32, 36 and 75 ("Jndos", "Jure") and "I" on 78 and 80.
