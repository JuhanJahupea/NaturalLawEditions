# Plan: Pufendorf, *De officio hominis et civis* (Lund 1673)

Rank 4 of `docs/NLEC_PLAN.md`, series no. 8. Edition id `pufendorf-de-officio-1673`. Text id and siglum of the transcription: `pufendorf-de-officio-1673`, OFF73.

## Step 0: the base

Choice: the first edition, Lund 1673 (Adam Junghans), 12mo, pp. [36] + 240.

Options:

1. Lund 1673. The original. Hartung's critical edition (Pufendorf, *Gesammelte Werke* 2, Akademie Verlag 1997) edits the first Latin and German editions. Hunter and Saunders point readers to it for "the original form of the work" (Liberty Fund 2003, p. ix n.). The plan proposes it. A scan exists with OCR for the checks. It must be transcribed: 240 pages of text and about 30 of front matter.
2. A later Latin printing. Pufendorf revised the *De jure naturae et gentium* for 1684; the later *De officio* printings and the English of 1716 take additions from it. The Carnegie facsimile (1927) reproduces the 1682 printing. Not chosen: the first edition is the authoritative form, and the critical edition is based on it. A later printing comes in only for a gap.
3. Barbeyrac's French of 1756 (DEV56), already transcribed. No new transcription. Not chosen: the text would be Barbeyrac's, with his notes; it is a source text of the collection already; Liberty Fund prints Tooke's English from the Latin.

DEV56 stays the working French: Barbeyrac translates § by §, and it bridges to Barbeyrac's French of Pufendorf (PUF34) and Grotius (GRO24).

## Witness

- Copy: Biblioteca Nazionale Centrale di Roma, Google scan, archive.org [bub_gb_ogpvvNQzwfwC](https://archive.org/details/bub_gb_ogpvvNQzwfwC), 320 PDF pages, ABBYY OCR.
- Scans: 5 title; 7–13 dedication to Gustav Otto Stenbock; 14–33 "Lectori benevolo salutem" (the preface); 34–36 Elenchus capitum; 37–316 Liber I (p. 1) to Liber II ch. XVIII § 15 (p. 240, "FINIS. SOLI DEO GLORIA."); 1–4, 6, 317–320 covers, label, blanks.
- Google scanned some sheets twice. Scans 42–51 repeat 32–41; 122–133 and 140–148 repeat 110–121 and 130–139; 201–210 repeat 191–200. These 41 scans are not transcribed. Found by the overlap of their OCR (8-letter sequences, 0.37–0.86).
- After the repeats, 239 scans remain for 240 printed pages. The Rome scan lacks p. 160.
- Second copy: Staatsbibliothek Bamberg, MDZ bsb11706778, for p. 160 (canvas 192). That copy numbers the page 162: its pp. 160–161 carry the Rome copy's pp. 158–159, with the same page breaks.

## English

- Liberty Fund 2003: *The Whole Duty of Man, According to the Law of Nature*, tr. Andrew Tooke, 5th ed. 1735 (= 4th ed. 1716), ed. Ian Hunter and David Saunders. OLL title 888, `0217_LFeBk.pdf` (PDF pp. 45–268: Book I from p. 27, Book II from p. 166).
- The 1716 editors revised Tooke from Barbeyrac's French of 1707 and added notes from it. Their notes (asterisks, daggers) are period text. Hunter and Saunders's notes (numbered) and their bracketed comments inside the 1716 notes stay out of the layer.
- The 1716 margins add references to the *De jure naturae et gentium* ("L. N. N. l. 1. c. 3. §5."): a gold set for the reuse of PUF34.

## Order of the later text

DEV56 and the English of 1716 follow Barbeyrac's French of 1707, from a later Latin text. Its § order differs from 1673 in seven chapters. Claude Sonnet read the openings of every § (`work/off_map`); the map is `tools/transcription/off_map.py`.

- I.5: DEV56 and the English insert §§ 3–9 from the *De jure naturae et gentium*; Latin §§ 3–9 are their §§ 10–16, Latin § 10 their § 19, §§ 11–12 their §§ 17–18, §§ 13–24 their §§ 20–31.
- I.12: Latin § 15 (usucapio) is their § 12; Latin §§ 12–14 are their §§ 13–15.
- I.13: DEV56 marks only §§ 1–5: its § 4 holds Latin §§ 4–10, its § 5 Latin § 11. The English keeps the Latin §§.
- I.15: Latin §§ 5–7 are their §§ 3–5, Latin §§ 3–4 their §§ 6–7. The English joins Latin §§ 15–16.
- I.16: Latin §§ 8 and 9 change places.
- II.1: Latin §§ 10 and 11 change places.
- II.3: Latin §§ 8–9 are their §§ 9–10; Latin § 10 is DEV56 § 8 and the second half of English § 7.

## Structure (from DEV56)

Liber I: 17 chapters; Liber II: 18 chapters. DEV56 has 440 §§ in the text (Liv. I ch. II § 6 falls on two pages its scan lacks). The 1673 count is to be checked against it.

## Checklist

- [x] 0. Witness: Lund 1673, Rome copy; repeats mapped; English PDF found.
- [x] 1. Transcription (Claude Sonnet, `lean-reader`), QC against the OCR (`qc_shingle.py`), second reading of sample and worst pages (Claude Opus). Done 2026-12-08: `texts/pufendorf-de-officio-1673/README.md`.
- [x] 2. Units by Liber, Caput, § (I.1.1); preface and dedication; gold set. Done 2026-12-08: 479 units (Ded, Praef, 2 book and 35 chapter headings, 440 §§). Gold set: the 328 references to the *De jure naturae et gentium* in the 1716 margins (`work/off_reuse/gold.json`). Hunter and Saunders's notes were not used.
- [x] 3. Sources: PUF34 (the abridged work), GRO24, DEV56 as working French. Hobbes's *De cive* is not held.
- [x] 4. Reuse: through DEV56 against PUF34 and GRO24 (shared wording, then lean judges and a Sonnet check). Done 2026-12-08: 842 rows (775 PUF34, 67 GRO24; 792 match, 50 possible). Step S 615 rows, judges 286 rows; the check read every row and dropped 59 S rows. Kept rows cover 256 of the 328 gold references (±3 §§: the margins number the §§ of 1672).
- [x] 5. Divergences from the *De jure naturae et gentium*: lean screen (Sonnet), verify (Opus). Done 2026-12-08: 589 pairs screened; 25 flagged at confidence 0.3 or more (the screen cuts each source at 3,000 characters, and its readers lowered their confidence where the cut hid the rest); 13 kept (7 PUF34, 6 GRO24). Five of the 13 had screen confidence below 0.5.
- [x] 6. Incoming links: the tables that point to DEV56 (Burlamaqui 1747, Vattel's *Essai*, Burlamaqui 1751). Done 2026-12-08: `link_editions.py` links 386 of their rows to the Latin § that DEV56 translates (`tools/transcription/off_map.py`).
- [x] 7. Build; English layer and flags; glosses; catalogue; checks; changelog. Version 1.0 built 2026-12-08 with the English layer (`tools/transcription/en_align_off.py`). Version 1.1 the same day: the English in the order of the Latin, 127 translation flags, 13 Greek glosses, reuse tables, divergences, the marks of doubt settled; `check_edition.js` OK; `check_links.js` reports only the duplicate row ids of the two Wolff tables, which predate this edition.
- [x] Cost: agent calls and tokens per step (below).

## Cost (estimate)

About 270 pages to transcribe (about 1.8M tokens). Total for the book about 10M agent tokens, $30–40 in API prices with the lean rules.

## Costs (measured)

`python3 tools/agent_cost.py '<regex>' --since 2026-12-08`, API-equivalent prices. Tokens include cache reads.

| Step | Agents | Tokens | Cost |
|---|---|---|---|
| 1. Transcription (Claude Sonnet, `lean-reader`, about 20 pages each) | 14 | 5.47M | $7.56 |
| 1. Second reading, 55 pages (Claude Opus, `lean-reader`) | 5 | 2.39M | $4.93 |
| 2. Section order of the later text (Claude Sonnet) | 2 | 0.42M | $0.58 |
| 4. Judges (Claude Sonnet) | 10 | 4.84M | $7.35 |
| 4. Check of every row (Claude Sonnet) | 9 | 10.17M | $6.81 |
| 5. Divergence screen (Claude Sonnet) | 7 | 3.14M | $4.22 |
| 5. Divergence verify (Claude Opus) | 2 | 0.32M | $1.58 |
| 7. Translation flags (Claude Sonnet) | 4 | 1.06M | $1.89 |
| 2, 7. Units, English layer, glosses, marks of doubt, build | main loop | — | — |
| Total (agents) | 53 | 27.8M | $34.92 |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 127 flags read, 83 kept, 19 revised, 25 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/pufendorf-de-officio-1673/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_off.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.

## Earliest witness of the PUF34 rows (2026-12-28, version 1.5)

- `tools/transcription/off_earliest.py` writes `earliest` into the rows of `passes/pufendorf-barbeyrac-1734.json`, from the Latin § of each row (`repeats.unit` in the reuse table, `tools/transcription/djn_map.py`), the 1684 changes layer of `pufendorf-de-jure-naturae-1688` and the OCR of Lund 1672 (`work/djng/collate/lines_1672.json`). The method and the thresholds are in the script's header.
- Counts: Pufendorf 1672 684 (§ without additions 232, placed outside the additions 452); not found 2 (rows 1096, 1446); no witness 78 (not placed 72; across an edge, or under five shared words, 6: rows 1093, 1103, 1208, 1265, 1716, 1770); no Latin § 11.
- Rebuild: `python3 -I tools/transcription/off_earliest.py`, `python3 tools/convert_pufendorf_de_officio_1673.py work/off73_data.json`, `python3 tools/link_editions.py --to pufendorf-barbeyrac-1734` and `--to grotius-barbeyrac-1724` (the converter writes both tables from their passes; the linker puts back `repeats` and `dating`).
- The `dating` note of the table (`tools/source_dating.py`) still says the rows do not tell the additions apart. It is a shared tool; the new wording is in the job's report.


## French layer (2026-12-30, version 1.6)

- Source: DEV56, the page transcription of Barbeyrac's *Devoirs* in the printing of 1756 (`texts/pufendorf-devoirs-barbeyrac-1756`; archive.org `bub_gb_dDKCHraV9BoC`, `bub_gb_unXpgRJJud0C`). Not corrected.
- Build: `python3 -I tools/transcription/fr_off.py`. It reads the pages with `tools/transcription/fr_pages.py`, aligns with `tools/transcription/fr_align.py` (Gale-Church by sentence length, the costs of `off_map.align`), maps the §§ with `tools/transcription/off_map.py`, takes the Latin sentence spans of `layers/english.json`, and writes `layers/french.json` and `work/fr_off/report.json`. The converter does not touch the layer; `edition.json` carries its entry.
- Reading text: long s as s, line-end hyphens joined unless the volume prints the hyphenated form inside a line, spacing inside note calls closed up, catchwords dropped where a reader also wrote them into the body or a note, the end-of-volume line of vol. I and the title pages of vol. II left out. Spelling, accents, punctuation and the readers' marks of doubt as transcribed.
- Counts: 478 units with French; 1,846 sentences; 1,601 groups after the readings (1,085 one to one; 30 Latin only; 105 French only, 71 of them the §§ Barbeyrac adds in I.5); 576 notes; summaries in 430 units; 644 pages. Before the readings: 1,543 groups (961 one to one; 42 Latin only; 123 French only).
- Gap: the scan of vol. I lacks pp. 78-79. The text from p. 80 is moved from DEV56 § 5 to § 6 of Liv. I ch. II; both units align with the Latin outside the French left free.
- Report (`work/fr_off/report.json`): 10 readers' marks of doubt (I.4.3, I.9.18, I.13.3, I.15.3, I.15.7, II.5.9); 7 page numbers out of sequence (vol. I scans 61-64 in the Préface du traducteur, scan 160 after the gap; vol. II scans 169-170); no call without its note.
- Reader round: `python3 -I tools/transcription/fr_readers.py batches off` wrote the doubtful units (198) to `work/fr_off/readers/in/` and the jobs to `work/open_problems/readers/fr_off_round1.json` (Claude Sonnet, `tools/transcription/FR_ALIGN_PROMPT.md`). Run 2026-12-30: 17 jobs, about 1.0M tokens; the readers changed 127 units. `check off` wrote the 127 units for a check (Claude Opus, `FR_ALIGN_CHECK_PROMPT.md`, `work/open_problems/readers/fr_off_opus1.json`, 13 jobs). Then `merge off` (writes `provenance/fr_align_readings.json`) and `fr_off.py` again, which applies the readings. Done 2026-12-30: all 127 units kept a change, 124 as the reader gave it and 3 as the checker gave it. In two units (I.13.2, I.14.3) the checker's list stopped short with the verdict `reader`; the reader's groups were taken. Each unit so aligned names its reader in `alignBy`.
