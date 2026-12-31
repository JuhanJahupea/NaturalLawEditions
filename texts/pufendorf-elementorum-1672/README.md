# Pufendorf, *Elementorum jurisprudentiae universalis libri II* (Cambridge 1672)

Page transcription of the Cambridge edition, made for the edition `pufendorf-elementorum-1672`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `ELE72.json` | 365 (5, 7–370) | University of California, Berkeley (Robbins Collection), Internet Archive scan, archive.org samuelispufendor00pufe | title, dedication, preface, the index of definitions, axioms and observations, Liber I (Definitions I–XXI and the appendix on the moral sphere), Liber II (Axioms I–II, Observations I–V) |

Scan numbers are the pages of the item's PDF (402 pages). The item has 410 images: image n (counted from 0) is scan n up to scan 245; images 246–247 repeat scans 244–245; after them image n is scan n − 2. Scans: 5 title ("Unà cum appendice De sphaera morali, & indicibus. Editio novissima & emendatissima", Cambridge: John Hayes for John Creed, 1672); 7–10 the dedication to Karl Ludwig, Elector Palatine; 11–16 the preface (unnumbered pages); 17–20 the index of definitions, axioms and observations (transcribed, not in the edition); 21–262 Liber I (pp. 1–242); 246–249 the appendix "Ad Def. XVIII. in qua explicatur Sphæra moralis" (pp. 226–229); 263–370 Liber II (pp. 243–350). Printed page = scan − 20 throughout. Not transcribed: the title verso (6) and the index of things (371–396).

## Method

- The copy: colour scans, clear type. The archive.org PDF is rendered at its own resolution by `tools/transcription/render2.py`.
- Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_ELE72.md`, in a pilot and 30 batches of about 12 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked, the -que sign as "q;", the space the print sets before ";" and ":" kept, Greek in its script. Markers: `<<DEDICATIO>>`, `<<PRAEFATIO>>`, `<<INDEX>>`, `<<P>>`, `<<LIBER n>>`, `<<DEF n>>`, `<<AXIOMA n>>`, `<<OBSERVATIO n>>`, `<<SUMMARY>>` (the two-column summary of a definition's §§, the left column first), `<<APPENDIX>>`, `<<§ n>>`, `<<FIGURE>>` with a line "[Figura: …]" for the woodcut of the moral sphere (scan 232).
- `tools/transcription/fix_ele72.py`, run after the first readers: the catchword or signature copied as the last line of the body deleted (255 pages); a space before a comma deleted (363); single corrections: a § marker misread (scan 212), the markers of two misprinted §§ (below), two second-reading changes whose line an earlier change had altered, the 13 marks of doubt the second reading left and a broken Greek sort (braces, below). Added 2026-12-31 (J34): scan 12 "pravatrium" read "prava trium" (a narrow space in the print, read on the image by Claude Opus; archive.org's OCR of this copy has the space).
- Second reading (`tools/transcription/CHECK_PROMPT_ELE72.md`): Claude Opus read every transcribed page again against the image, in 30 batches. 575 corrections: punctuation 186, words 137, italics 69, long s 43, accents 38, line-end hyphens 20, the -que sign 7, Greek 3, markers 1, other 71 (most of them spaces inside numbers, "1 1." for "11."). Applied by `tools/transcription/apply_check_car24.py --vol ELE72`; 4 changes did not apply because an earlier change had altered the line, and 2 of them were made by hand.
- Braces: `tradi{t}io` = letters the print does not show (type that did not ink, on the same places in the British Library copy, whose OCR reads "dit o" and "in uirere"), supplied from the sense. 14 on 7 pages (scans 111, 112, 163, 182, 189, 222, 249). On scan 249 a broken sort stands for the epsilon of "παρ{έ}ργῳ".
- Checks (`tools/transcription/qc_ele72.py`): every listed scan has a file; printed pages 1–350 in sequence; Definitions I–XXI, Axioms I–II and Observations I–V present and in order; the §§ of each in sequence; the summary items against the §§; catchwords against the next page's first word. Words of four letters or more that neither OCR has (archive.org's OCR of this copy and of the British Library copy on microfilm, archive.org bim_early-english-books-1641-1700_elementorum-jurisprudent_pufendorf-samuel_1672, both poor): 3.7%.

## The print

- Misprinted § numbers, kept in the text: Observation IV, § 14 printed "§. 4." (scan 317, p. 297) and § 35 printed "§. 39." (scan 338, p. 318). The markers carry the number of the sequence.
- § numbers set loosely, kept: "§.4" (scan 29), "§. 3 8." (155), "§ 3" (190).
- The summary of Definition VI numbers its one item "1."; the summary of Observation III sets items III–V on one line.
- Catchwords that differ from the next page: scan 55 "mates" ("matas"), 69 "bant," ("hant"), 247 "dum" ("dũ").
- The preface (scans 11–16) is one paragraph: no line after the first is set in, and no line ends short before a new sentence (read on the images by Claude Opus, 2026-12-30). Wide spaces between sentences in the middle of a line are not paragraph marks.
- "CIↃ IↃ CLX" (scan 10) and "cIↃ IↃc LII" (247): years with the reversed C, as printed.
