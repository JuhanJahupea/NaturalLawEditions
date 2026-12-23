# Provenance

Converted by `tools/convert_pufendorf_einleitung_1682.py` from `texts/pufendorf-einleitung-1682/PEI82.json via tools/transcription/pei_data.py`:

| File | Bytes | SHA-256 |
|---|---|---|
| `data.json` | 1436081 | `ab1314c0daba905d55faf56007048ea10a0d4e0bd73eff68b330758f576850b8` |

The text derives from the transcription of the Deutsches Textarchiv (Berlin-Brandenburgische Akademie der Wissenschaften), `pufendorf_einleitung_1682`, https://www.deutschestextarchiv.de/pufendorf_einleitung_1682 (DTAID 20463, urn:nbn:de:kobv:b4-20463-5), a double-keyed transcription of the copy SLUB Dresden, Hist.univ.A.951-1. The TEI header (2025-02-28) distributes it under the Creative Commons Attribution-ShareAlike 4.0 licence (https://creativecommons.org/licenses/by-sa/4.0/). The page transcription in `texts/pufendorf-einleitung-1682/` and this text (`text.json`) are distributed under the same licence.

Changes to the DTA text: converted to page files by `tools/transcription/pei_dta.py`; read again against the DTA images of the copy (Claude Sonnet, then Claude Opus on each proposed change), 226 corrections and 137 pages of side notes applied by `tools/transcription/pei_apply.py`, one correction by hand (scan 32). See `texts/pufendorf-einleitung-1682/README.md` and `provenance/PLAN.md`.

The English layer: Jodocus Crull's translation (London 1695) in the text of Michael J. Seidler's edition (Liberty Fund, 2013), Online Library of Liberty title 2594, extracted by `tools/transcription/pei_english.py` and aligned by `tools/transcription/pei_en.py`. Crull's text of 1695 is in the public domain; the DTA licence does not cover the English layer.
