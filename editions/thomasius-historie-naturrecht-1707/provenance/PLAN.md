# Plan: Thomasius, six essays on church, state and natural law

Rank 21 of `docs/NLEC_PLAN.md`, series no. 23. Liberty Fund prints the six in English: Christian Thomasius, *Essays on Church, State, and Politics*, ed. and trans. Ian Hunter, Thomas Ahnert and Frank Grunert (Indianapolis: Liberty Fund, 2007). Six editions of the collection, one for each text:

| Edition | Text | Base | Siglum | Scans |
|---|---|---|---|---|
| `thomasius-historie-naturrecht-1707` | Vorrede "Von der Historie des Rechts der Natur bis auf Grotium" (Essay 1) | Leipzig 1707, in the German Grotius | HNR07 | 45 |
| `thomasius-mitteldingen-1705` | "Abhandlung vom Recht Evangelischer Fürsten in Mittel-Dingen" (Essay 2) | Halle 1705, *Auserlesene … Schriften*, no. II | MIT05 | 134 |
| `thomasius-kirchengehen-1725` | III. Handel, "Von der Macht der weltlichen Obrigkeit ihren Unterthanen ein fleißiges Kirchen-Gehen anzubefehlen" (Essay 3) | Halle 1725, *Gemischte Händel* III | KIR25 | 32 |
| `thomasius-an-haeresis-1697` | *Problema juridicum An haeresis sit crimen?* (Essay 4) | Halle 1697 | HAE97 | 48 |
| `thomasius-de-crimine-magiae-1701` | *Theses inaugurales de crimine magiae* (Essay 5) | Halle 1701 | MAG01 | 40 |
| `thomasius-religionssachen-1724` | I. Handel, "Kurtze Lehr-Sätze vom Recht eines Christlichen Fürsten in Religions-Sachen" (Essay 6) | Halle 1724, *Gemischte Händel* II | REL24 | 43 |

This plan is kept here for all six.

## Step 0: the base (2026-12-20)

Liberty Fund's texts: Essays 1, 3 and 6 were first printed in German. Essays 2, 4 and 5 are disputations printed in Latin and then in German under Thomasius's name; the translators drew on both versions and give major differences in notes. Each edition here takes one print, the first where it is open.

- HNR07: Thomasius's Vorrede to *Hugonis Grotii Drey Bücher vom Rechte des Krieges und des Friedens* (Leipzig 1707), the first and only print of the preface. BSB copy on archive.org, `11224313bsb`, scans 13–57 (pp. 1*–45*), page images from archive.org's page service. Scan 12 ends the translator's dedication; scan 58 begins the translator's Vorrede. The copy has a reader's underlining and handwritten marginalia; the transcription leaves them out.
- MIT05: the Latin *De jure principis circa adiaphora* (Halle 1695, respondent Enno Rudolph Brenneisen) is not on archive.org; HathiTrust, Google Books and MDZ are closed to this session. Base: the German "Abhandlung vom Recht Evangelischer Fürsten in Mittel-Dingen oder Kirchen-Ceremonien", no. II of *Auserlesene und in Deutsch noch nie gedruckte Schriften* (Halle 1705). Archive.org `ThomasensChristianAuserleseneUndInDeutschNochNieGedruckteSchriften1705854S.ScanFraktur`, bitonal scans, trimmed; scans 78–211 (section title page, then pp. 77–209). Scan 212 is the title of no. III.
- KIR25: *Gemischte Händel*, Dritter Theil (Halle 1725), III. Handel, pp. 177–208. BSB copy `11246029bsb`, scans 189–220. Both end pages are shared with the II. and IV. Handel; only the III. Handel is transcribed.
- HAE97: *Problema juridicum An haeresis sit crimen?* (Halle 1697, respondent Johann Christoph Rube), the first print. Archive.org `bub_gb_tc8iWKzG2BEC` (a Google scan of the Naples copy), 48 PDF pages: title, pp. 1–42 (the dialogue, then "Summaria dissertationis"), and the praeses's letter to the respondent (4 unnumbered pages, Latin with German quotations from Luther). Liberty Fund does not print the letter; the edition keeps it, as part of the print. The German version (*Auserlesene … Schriften*, no. III, scans 212–309 of the 1705 item) is not transcribed.
- MAG01: *Theses inaugurales de crimine magiae* (Halle 1701, respondent Johann Reiche), the first print. Archive.org `per_witchcraft-in-europe-and-america_thomasius-christia_1701_965` (from the microfilm collection *Witchcraft in Europe and America*), 40 PDF pages: title, Summaria, theses, and the praeses's letter to the respondent (pp. 39–40). Liberty Fund translates from both the Latin and the German of 1704 (*Kurtze Lehr-Sätze von dem Laster der Zauberey*); the German is not transcribed.
- REL24: *Gemischte Händel*, Zweyter Theil (Halle 1724), I. Handel, pp. 1–43. BSB copy `11246028bsb`, scans 21–63. Other copies: `11301121bsb`; `per_witchcraft-in-europe-and-america_…_1724_2_968`.
- English: the translation from the Online Library of Liberty XML, title 1926 (`Thomasius_1394.xml`, from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/1926/`), saved in `work/thoess/oll/` with the PDF. It has no page marks of the originals. The introduction, the note on the texts, the editors' notes and the list of works cited are left out.

## Pipeline

- Page images: `tools/transcription/fetch_pages.py` (archive.org page service, HNR07, MIT05 with `--trim`, KIR25, REL24) and `tools/transcription/render2.py` (PDF, HAE97, MAG01) into `work/scans/img/<SIGLUM>`; djvu OCR in `work/thoess/ocr/`.
- Transcription: Claude Sonnet by `tools/transcription/TRANSCRIBE_PROMPT_THOESS.md` (one prompt for the six), a pilot of 15 pages, then batches of about 15 scans. Fraktur in plain letters with ſ. QC against the OCR; a second reading by Claude Opus.
- Units: by numbered paragraph or §, the summaries and letters as units of their own. The English layer aligned from the numbering of the translation.

## Steps 1–7 (2026-12-20 to 2026-12-22)

- 1. Transcription: Claude Sonnet, a pilot and batches of about 15 scans; second reading by Claude Opus, 23 batches: HNR07 152, MIT05 340, KIR25 272, REL24 93, HAE97 255, MAG01 226 corrections. QC by `tools/transcription/qc_thoess.py` (`texts/<edition>/README.md`).
- 2. Units by `tools/transcription/thoess_data.py`, built by `tools/convert_thomasius_essays.py`: HNR07 32, MIT05 60, KIR25 8, REL24 99, HAE97 15, MAG01 59. English layers by `tools/transcription/en_align_thoess.py` from the OLL XML.
- 3. Sources: Thomasius cites Pufendorf's *De habitu*, Grotius, his own *Institutiones* and his earlier essays. The collection holds them, with Cicero, Seneca, *De officio* and the *Elementa*. Grotius's *De imperio summarum potestatum circa sacra*, which the *Mittel-Dingen* cites, is not in the collection. Nothing to transcribe.
- 4. Reuse by `tools/transcription/thoess_shared.py`, every candidate read by hand (`thoess_merge.py`): 29 shared runs, 5 kept; 40 citation rows from the REL24 notes that cite *De habitu* by section. Tables: REL24–*De habitu* 41, HAE97–Grotius 2, KIR25–*Mittel-Dingen* 2. Incoming links: KIR25's 2 rows to MIT05. The later texts of the collection were not searched for the essays.
- 5. Divergences by `tools/transcription/thoess_div.py`: 125 pairs screened by Claude Sonnet against *De habitu*, Grotius and the *Institutiones*; 9 flagged; Claude Opus kept 2 (REL24 S.49 against *De habitu* § 40; HAE97 S.10 against *De habitu* § 27).
- 6. Glosses of the Greek: HAE97 14, MIT05 2, REL24 2, KIR25 1, MAG01 1. HNR07 has no Greek.
- 7. Changelogs 1.0; catalogue; checks.

## J27 (2026-12-31): open problems 25.4, 25.7, 25.10

- 25.4, the Summaria of *De crimine magiae*: `tools/transcription/en_align_thoess.py MAG01` splits the Summaria (Sum) into its 56 items and aligns each with the English side note of its thesis. MAG01 1.1.
- 25.7, "I" and "J" in the Fraktur essays. Build order:
  1. `python3 tools/transcription/thoess_ij.py list`: every word in "I" in HNR07, MIT05, KIR25 and REL24 (70 places on 60 scans) into `work/open_problems/thoess_ij/places.json`.
  2. `thoess_ij.py crops`: crops of the page images and 2 batches (`work/open_problems/thoess_ij/in/`); Claude Opus reads them by `tools/transcription/IJ_PROMPT_THOESS.md` (jobs: `work/open_problems/readers/thomasius_j27.json`).
  3. `thoess_ij.py fixes`: the Fraktur readings as lines for FIXES in `tools/transcription/thoess_fix.py`; a place the crop missed is cut again and read before it goes in.
  4. `python3 tools/transcription/thoess_fix.py --write`, then `thoess_fix.py --check` (rows whose passage or source holds a corrected word).
  5. For each changed volume: `thoess_data.py <VOL> <data.json>`, `cd tools && python3 convert_thomasius_essays.py <VOL> <data.json>`, `en_align_thoess.py <VOL>`.
  Result: 11 corrections (KIR25 8, HNR07 2, MIT05 1); 58 roman or italic capitals stay; REL24's decorated initial stays "ICh". `thoess_data.py` takes "Jnhalt." as a heading, which takes the heading out of the text of MIT05 H.2.0. HNR07 1.1, KIR25 1.1, MIT05 1.2; REL24 unchanged.
- 25.10, incoming links: `python3 tools/transcription/thoess_links.py screen` (names, titles and shared wording of the six in the later texts), `thoess_links.py batches` (Claude Sonnet, `tools/transcription/LINKS_PROMPT_THOESS.md`), `thoess_links.py rows`. 50 citing editions, no shared wording beyond stock phrases, 3 candidates, 1 row (KIR25 S.2 to MIT05 H.1.1). A citing essay takes its rows into its own `passes/additions.json` (step IL), and its converter adds them to its table: KIR25's table against MIT05 has 3 rows. Rows of other citing editions would wait in `work/thomasius_links/rows/<citing edition>.json`; there are none.
- Readers: 3 agents (Claude Opus 2, Claude Sonnet 1), about $2.3.

## Checklist

- [x] 0. Witness: base print, scans, page count, Liberty Fund's texts
- [x] 1. Transcription and second reader; QC report
- [x] 2. Units, ids, title pages; English layer
- [x] 3. Sources
- [x] 4. Reuse passes; incoming links
- [x] 5. Divergences
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks, PR
- [x] Cost: $55.11, 56 agents (transcription $11.56, second reading $41.34, divergences $2.14, glosses $0.07)
- [x] J27: 25.4 Summaria aligned; 25.7 I and J read (11 corrections); 25.10 incoming links screened (1 row, in KIR25's table against MIT05)
