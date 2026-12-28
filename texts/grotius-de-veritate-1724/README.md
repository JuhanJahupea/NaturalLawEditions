# Grotius, *De veritate religionis christianae*, ed. Le Clerc (The Hague 1724)

Page transcription of Le Clerc's third recension, made for the edition `grotius-de-veritate-1724`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `VER24.json` | 398 (5–209, 224–416) | Biblioteca Nazionale di Napoli, Google scan, archive.org bub_gb_yT1XXJjh-24C | title; Le Clerc's dedication "Veritatis et virtutis amantibus" and his two addresses to the reader; Grotius's dedication to Bignon; the Analysis; Books I–VI with Grotius's annotations and Le Clerc's notes; the printer to the reader; the Loca praetermissa; Le Clerc's *De eligenda* and *Contra indifferentiam*; the testimonies |
| `NOU55.json` | 4 (218, 219, 233, 234) | New York Public Library, Google scan, archive.org hugogrotiusdeve00clergoog | London: J. Nourse, 1755. Its pp. 201–202 and 216–217 give the text and notes of 1724 pp. 242 and 260, which the Naples copy lacks |

Scan numbers are the item's page images (n + 1). Scans: 5 title; 6 blank; 7–9 the dedication; 10–12 "Lectori" and "Eidem"; 13 Grotius to Bignon; 14–18 the Analysis; 21–342 Books I–VI (pp. 1–310); 343 "Typographus lectori" (p. 311); 344–349 Loca praetermissa (pp. 312–317); 350–389 *De eligenda* (pp. 318–357); 390–407 *Contra indifferentiam* (pp. 358–375); 408–416 the testimonies (pp. 376–384). Printed page = scan − 20 to scan 209 (p. 189); − 34 from 224 (p. 190); − 33 from 276 (p. 243); − 32 from 293 (p. 261). Scans 210–223 repeat pp. 178–189 and 192–193 and are not transcribed.

## The two lost pages

The Naples copy lacks pp. 242 and 260; neither image nor OCR has them. The catchwords show the gaps: p. 241 ends "&", p. 243 opens "§ IX"; p. 259 ends "po-", p. 261 opens "præſcriptum". The London reprint of 1755 prints Le Clerc's preface of 1724 ("de hac tertia", "Calendis Martiis Ann. MDCCXXIV") and follows the third recension. Its pp. 201–202 and 216–217 hold the text of the lost pages, from the catchword of p. 241 to the first word of p. 243, and from the catchword of p. 259 to the first word of p. 261. `NOU55.json` gives them with the 1755 page breaks; its notes carry the numbers the 1724 opening would give them (the print numbers the notes of each opening from 1). Two blotted words of the 1755 copy ("immunda", "quæ hominum") are read from the Leipzig edition of 1726 (archive.org deveritatereligi00grot_1) and marked "[?]".

## Method

- Images: the full-size page images, cut into an upper and a lower half (`tools/transcription/fetch_halves.py`), since the notes are set in very small type, the Greek above all.
- First reading: Claude Sonnet subagents by `tools/transcription/TRANSCRIBE_PROMPT_VER24.md`: two pilots, then 34 batches of about 12 scans. Diplomatic: long s as ſ, line breaks and line-end hyphens kept, italics marked, small capitals as capitals, catchwords and signatures in their own fields. Notes in reading order, each with its printed figure, a note run on from a page before as "cont". Markers: `<<TITULUS>>`, `<<DEDICATIO>>`, `<<LECTORI>>`, `<<BIGNONIO>>`, `<<ANALYSIS>>`, `<<LIBER n>>`, `<<§ n>>`, `<<TYPOGRAPHUS>>`, `<<LOCA>>`, `<<PAG n>>`, `<<ELIGENDA>>`, `<<INDIFFERENTIA>>`, `<<TESTIMONIA>>`, `<<T n>>`, `<<P>>`.
- Second reading (`tools/transcription/CHECK_PROMPT_VER24.md`): Claude Opus read every page again against the image, in 51 batches of up to 8 scans. 701 line corrections: punctuation 258 (most of them a space before a stop), other 212 (most of them a catchword copied as the last body line), Greek 74, markers 40, words 34, long s 25, italics 23, accents 21, line-end hyphens 8, calls 6. The notes of 271 pages were read again and replaced whole, most of them for the Greek: the first readers had misread the ligatures (ου, ἐπι, στ) and the abbreviations of κατά and μέν. Applied by `tools/transcription/apply_check_praedae.py --vol VER24`.
- Fixed by hand after the second reading: call figures read as other figures (scans 25, 26, 248, 249); the call of note 2 on scan 310, not seen by either reader, set before "ſermonem"; the marks of notes 3–5 on scan 180; an empty line (287); a Greek ε in a Latin word of one check log (scan 256).
- Book II: the first readers marked the unnumbered heading "Eumdem affectum morte ignominioſa" (scan 114) as § 3; the second reading took the marker away, and the heading stays inside § II.
- Checks (`tools/transcription/qc_ver24.py`): every scan has a file; printed pages in sequence (breaks only at the lost pages and at the misprinted "141" and "159"); the pieces once each, in order; §§ in order in every book (Book V lacks § 16, which stands on the lost p. 260); catchwords against the next page's first word; calls against notes. Shingles against archive.org's OCR (`tools/transcription/qc_shingle.py VER24`): median 0.79 over 309 pages; the lowest (scans 14, 26, 31, 34, 35) are pages of Greek notes or the two-column Analysis.
- Notes against calls: the edition's data script (`tools/transcription/ver24_data.py`) matches each note to its call within the opening. All 920 notes find a call or follow the note before them.
- 53 marks of doubt remained after the second reading: [?] for a letter or a word read from the sense, [...] for lost letters. Most stood in the Greek of the notes, under show-through or worn type.
- Third reading (version 1.1, `tools/transcription/ver24_doubts.py`): Claude Opus read the marks of doubt and the readings the second readers left unsettled on crops of the scan's lossless PNGs (archive.org `bub_gb_yT1XXJjh-24C_images.tar`), 113 places, and the places left open a second time on enlargements (26 places). 36 of the 50 places of the marks settled; of the 64 other places, 44 changed (35 italic æ for a or œ, 9 Greek articles and letters), 17 confirmed, 2 now marked, 1 open ("præcipuæ", scan 16). Seven more readings a reader saw on the same crops.
- 16 marks of doubt remain: a word read from the sense under a blot or worn type (scans 23, 24, 160, 167, 189, 209, 234, 244), a letter not read (25, 31, 81, 86, 159), a numeral not settled (274), a letter that did not print (124, 407).

## The print

- The page numbers 241 and 259 are printed "141" and "159".
- Notes are numbered by opening (verso and recto), not by page; a note may stand on the page before its call.
- Le Clerc's notes end with "Clericus"; a note he adds to Grotius's ends with "Idem" or "Clericus".
- The heading of the printer's address reads "TYPOGRAPUS"; the title of Le Clerc's second book reads "INDIFERENTIAM"; both kept.
- Two addenda to earlier notes ("ADDENDA SVPERIORIBVS NOTIS", p. 190, after the last § of Book III), headed "Ad Not. 2." and "Ad Not. 3."; the edition keeps them as unit III.Add.
- The Loca praetermissa give, by page, the long Greek quotations left out of the notes.
