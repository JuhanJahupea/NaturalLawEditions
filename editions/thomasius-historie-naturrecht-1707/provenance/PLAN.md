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
- MAG01: *Theses inaugurales de crimine magiae* (Halle 1701, respondent Johann Reiche), the first print. Archive.org `per_witchcraft-in-europe-and-america_thomasius-christia_1701_965` (from the microfilm collection *Witchcraft in Europe and America*; a Harvard copy), 40 PDF pages: title, Summaria, theses, and the praeses's letter to the respondent (pp. 39–40). Liberty Fund translates from both the Latin and the German of 1704 (*Kurtze Lehr-Sätze von dem Laster der Zauberey*); the German is not transcribed.
- REL24: *Gemischte Händel*, Zweyter Theil (Halle 1724), I. Handel, pp. 1–43. BSB copy `11246028bsb`, scans 21–63. Other copies: `11301121bsb`; `per_witchcraft-in-europe-and-america_…_1724_2_968`.
- English: the translation from the Online Library of Liberty XML, title 1926 (`Thomasius_1394.xml`, from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/1926/`), saved in `work/thoess/oll/` with the PDF. It has no page marks of the originals. The introduction, the note on the texts, the editors' notes and the list of works cited are left out.

## Pipeline

- Page images: `tools/transcription/fetch_pages.py` (archive.org page service, HNR07, MIT05 with `--trim`, KIR25, REL24) and `tools/transcription/render2.py` (PDF, HAE97, MAG01) into `work/scans/img/<SIGLUM>`; djvu OCR in `work/thoess/ocr/`.
- Transcription: Claude Sonnet by `tools/transcription/TRANSCRIBE_PROMPT_THOESS.md` (one prompt for the six), a pilot of 15 pages, then batches of about 15 scans. Fraktur in plain letters with ſ. QC against the OCR; a second reading by Claude Opus.
- Units: by numbered paragraph or §, the summaries and letters as units of their own. The English layer aligned from the numbering of the translation.

## Checklist

- [x] 0. Witness: base print, scans, page count, Liberty Fund's texts
- [ ] 1. Transcription and second reader; QC report
- [ ] 2. Units, ids, title pages; English layer
- [ ] 3. Sources
- [ ] 4. Reuse passes; incoming links
- [ ] 5. Divergences
- [ ] 6. Glosses
- [ ] 7. Changelog, catalogue, checks, PR
