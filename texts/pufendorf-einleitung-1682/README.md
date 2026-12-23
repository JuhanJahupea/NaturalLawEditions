# Pufendorf, *Einleitung zu der Historie der vornehmsten Reiche und Staaten* (Frankfurt am Main 1682)

Page transcription of the first edition, made for the edition `pufendorf-einleitung-1682`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `PEI82.json` | 944 (932 with text) | SLUB Dresden, Hist.univ.A.951-1, as reproduced by the Deutsches Textarchiv | title, Knoch's dedication, Vorrede, chapters I–XII (pp. 1–895), Register, Errata |

Scan numbers are the DTA's image numbers (`pufendorf_einleitung_1682_<NNNN>_1600px.jpg`). Scans: 7 title page; 9–22 the publisher's dedication to Ernst Ludwig, hereditary prince of Hesse-Darmstadt, signed by Friedrich Knoch, 6 September 1682; 23–30 the Vorrede; 31–925 pages 1–895 (printed page = scan − 30); 927–939 the Register; 940 the Errata. Scans 1–6, 8, 926 and 941–944: covers and blank leaves.

## Source and licence

The text is the transcription of the Deutsches Textarchiv (DTA), Berlin-Brandenburgische Akademie der Wissenschaften: `pufendorf_einleitung_1682`, DTAID 20463, urn:nbn:de:kobv:b4-20463-5, https://www.deutschestextarchiv.de/pufendorf_einleitung_1682. The DTA keyed it twice and reconciled the two versions. The TEI file comes from the DTA core corpus for 1600–1699 (`dta_kernkorpus_1600-1699_2026-02-10.zip`). Its header (2025-02-28) gives the licence Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/). The DTA's OAI record for the same text gives CC BY-NC 3.0; the edition follows the TEI header. This page transcription, with the changes listed below, is distributed under CC BY-SA 4.0. The images are the DTA's and are not part of the repository.

## Method

- `tools/transcription/pei_dta.py` converts the TEI file to page files (format nle-transcription/1): long s as ſ, the DTA's e above a, o, u as the combining letter, line breaks and line-end hyphens kept, roman type (Antiqua) marked as italics, side notes with the body line they stand beside, catchwords and signatures. Markers: `<<TITULUS>>`, `<<DEDICATIO>>`, `<<VORREDE>>`, `<<UEBERSCHRIFT>>`, `<<CAP n>>`, `<<§ n>>`, `<<REGISTER>>`, `<<ERRATA>>`.
- Three § numbers are printed out of sequence: "§. 1." for § 12 of chapter II (scan 139), "§. 12." for § 17 of chapter VIII (scan 638), "§. 19." for § 16 of chapter XII (scan 795). The markers carry the number of the sequence; the text keeps the print.
- Second reading: Claude Sonnet compared each of 932 pages with its image and listed the differences (`tools/transcription/CHECK_PROMPT_PEI82.md`, 47 batches). Claude Opus decided each listed difference on the image (`tools/transcription/VERIFY_PROMPT_PEI82.md`): 305 changes proposed; 221 accepted, 5 amended, 79 rejected. Side notes were proposed again on 146 pages.
- Applied by `tools/transcription/pei_apply.py`: 226 changes (words 147, punctuation 30, other 28, supplied letters 10, hyphens 5, umlauts 3, long s 2, a marker 1) and the side notes of 137 pages. Many of the word changes join compounds the DTA split ("wieder umb" → "wiederumb").
- Fixed by hand after the second reading: scan 32, line 30, "zuſammen" → "zuſam̃en" (the print has the tilde).
- `tools/transcription/pei_export.py` writes `PEI82.json` from the page files in `work/pufendorf_einleitung/tr/PEI82/`.
- Checks (`tools/transcription/pei_qc.py`): every page against the archive.org OCR of two other copies, by the share of 8-letter sequences found on the best-matching leaf. The BSB copy of 1682 (`11343463bsb`): median 0.82. The 1684 issue (`11246842bsb`, page for page with 1682): median 0.67. Six pages fall below 0.4 against both (scans 214, 345, 886, 912, 914, 918); their text was read and is sound, and the OCR of both copies is poor there.

## The print

- Page numbers printed wrong: 142 for 242 (scan 272), 282 for 382 (412), 578 for 575 (605), 566 for 596 (626), 790 for 799 (829), 790 for 816 (846). The page files keep the printed number and note the right one.
- "ſeywelche" (scan 23) and "Hol- Holland" across scans 678–679 (pp. 648–649) are in the print.
- The Errata (scan 940) list misprints. They are not applied.
- Known residual problems from the DTA text: some side notes lost a line-end hyphen and show a space inside a word ("deß mensch lichen").
