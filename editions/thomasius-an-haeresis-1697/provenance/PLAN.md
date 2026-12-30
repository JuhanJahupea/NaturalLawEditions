# Plan: Thomasius, *Problema juridicum An haeresis sit crimen?* (Halle 1697)

Rank 21 of `docs/NLEC_PLAN.md`, one of the six Thomasius essays. Edition id `thomasius-an-haeresis-1697`. Text ids and sigla of the transcriptions: `thomasius-an-haeresis-1697`, HAE97 (the Latin), and `thomasius-ketzerey-1705`, HAE05 (the German).

## The base

- The first print, defended on 14 July 1697 (praeses Christian Thomasius, respondent Johann Christoph Rube). Naples copy, Google scan, archive.org [bub_gb_tc8iWKzG2BEC](https://archive.org/details/bub_gb_tc8iWKzG2BEC), 48 PDF pages.
- The foot of scans 41, 43 and 47 is cut or damaged. The text keeps the gaps as marks of doubt. The German supplies them (below).

## The German of 1705

- "Ob Ketzerey ein straffbares Verbrechen sey?", no. III of Thomasius's *Auserlesene und in Deutsch noch nie gedruckte Schriften* (Halle 1705), pp. 211–307. Munich copy, archive.org [11129540bsb](https://archive.org/details/11129540bsb), scans 214–311. Scan = page image n + 1.
- Contents: the section title (scan 214); the dialogue in sections I–XII (pp. 211–294); the "Inhalt dieses Tractats" (pp. 294–300); the "Erinnerung des Herrn PRÆSIDIS an den Respondenten", dated 11 July 1697 (pp. 301–307). Scan 312 opens no. IV.
- Liberty Fund's English (2007) follows this German principally (its editors' note 1).
- The same volume is also on archive.org as a Fraktur scan (the copy of MIT05). It was not read for no. III.

## Layers

- `english`: Liberty Fund's translation, 13 units (`tools/transcription/en_align_thoess.py HAE97`). The first translation layer, the edition's main one.
- `german`: the German of 1705, 15 units, aligned by unit and sentence (`tools/transcription/hae_de.py`). Text in `texts/thomasius-ketzerey-1705/`.
- `glosses`, `divergences`: as in version 1.0.

## Build order

1. Latin page transcription: `texts/thomasius-an-haeresis-1697/HAE97.json` (Claude Sonnet, checked by Claude Opus; see its README).
2. `python3 tools/transcription/thoess_data.py HAE97 <data.json>`, then `python3 tools/convert_thomasius_essays.py HAE97 <data.json>`: text.json, the reuse tables, divergences, provenance README and the catalogue entry.
3. `python3 tools/transcription/en_align_thoess.py HAE97`: `layers/english.json`.
4. The German, `python3 -I tools/transcription/hae_de.py <step>`, in this order:
   1. `crops`: page crops of the printed area from the item's full-size images (`work/hae_de/bsb_img/`), with the item's OCR (`work/hae_de/bsb_djvu/`) for the area.
   2. `jobs`: batches and the jobs file of the first reading (Claude Sonnet, `tools/transcription/TRANSCRIBE_PROMPT_HAE05.md`). The readers write `work/tr/HAE05/s<scan>.json`.
   3. `longs`: long s restored on scans 234–253, where the reader wrote round s.
   4. `compare`: the reading against the OCR, word by word (`work/hae_de/compare.json`).
   5. `check`: the pages and places of the second reading (Claude Opus, `tools/transcription/CHECK_PROMPT_HAE05.md`). The checkers write `work/tr/HAE05_check/c<k>.json`.
   6. `apply`: the second reading applied to the page files.
   7. `qc`: checks of the page files.
   8. `export`: `texts/thomasius-ketzerey-1705/HAE05.json` and its README.
   9. `layer`: `layers/german.json` (report in `work/hae_de/layer_report.json`).
   10. `manifest`: the version and the layer's entry in `edition.json`.
5. Glosses and passes as in version 1.0.
6. Checks: `node tools/check_links.js`, `node tools/check_edition.js thomasius-an-haeresis-1697 <data.json> <server>`.

## Open

- The German alignment is by machine. 5 groups are Latin with no German and 7 German with no Latin, besides the two headings. Most come from length, not from omissions. One omission is real: S.12, "Equidem Pontificiorum minûs astuti …" (p. 292 of the German).
- The German was not collated word by word with the Latin.
- 66 of the 98 German pages rest on one reading and the comparison with the OCR.
