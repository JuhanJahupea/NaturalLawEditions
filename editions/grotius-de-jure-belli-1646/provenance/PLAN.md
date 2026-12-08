# Plan: Grotius, *De iure belli ac pacis* (Amsterdam 1646)

Rank 5 of `docs/NLEC_PLAN.md`, series no. 14. Edition id `grotius-de-jure-belli-1646`. Text id and siglum of the transcription: `grotius-de-jure-belli-1646`, JBP46.

## Step 0: the base

Choice: the Amsterdam edition of 1646 (Johannes Blaeu), "Editio nova cum Annotatis Auctoris, ex postrema ejus ante obitum cura multo nunc auctior", octavo.

Options:

1. Paris 1625 (Nicolas Buon), the first edition. Not chosen. It lacks the annotations Grotius added in 1642 and his later changes. No scan was found on archive.org.
2. Amsterdam 1631 (Blaeu), the second edition, revised by Grotius. The Brill edition of 1939 (B. J. A. de Kanter-van Hettinga Tromp) reproduces it mainly, with variants of 1625, 1632, 1642 and 1646. Not chosen: it lacks the annotations. A scan exists (archive.org bub_gb_VIRn0A4gKxwC).
3. Amsterdam 1646. Chosen. It is the last text Grotius revised (he died in 1645), with his annotations. Barbeyrac's French of 1724 (GRO24, in the collection) translates this text with the annotations. Liberty Fund's English (1738) translates Barbeyrac. The Carnegie edition of 1913 reproduces the 1646 printing.

## Witness

- Copy: Biblioteca Nazionale di Napoli, Google scan, archive.org [bub_gb_9GTcjhD3wRgC](https://archive.org/details/bub_gb_9GTcjhD3wRgC), 743 PDF pages at about 1640 × 2500 px, OCR.
- Scans: 9 title; 11–14 dedication to Louis XIII; 15–32 Prolegomena with their annotations; 33 Liber I (p. 1) to 681 (p. 610, "FINIS Librorum de Iure Belli ac Pacis"). Each chapter ends with Grotius's annotations ("Annotata ad Caput …").
- Left out: 682 (a passage from Joinville's life of Saint Louis), 683–691 (the printer's note and Grotius's annotations on the Epistle to Philemon), 692–735 (the index of loci and the index of things), covers and blanks.
- Second copy: University of Michigan, Google scan, archive.org hvgonisgrotiide00grotgoog, 777 pages at 645 × 1157 px. Same edition. For bad pages only.

## English

- Liberty Fund 2005: *The Rights of War and Peace*, ed. Richard Tuck, 3 vols. The English of 1738 from Barbeyrac's French of 1724, with Barbeyrac's notes. PDFs: OLL titles 1425, 1947 and 1427 (`1032-01_LFeBk.pdf` 432 pp., `1032-02` 808 pp., `1032-03` 816 pp.).
- Tuck's introduction and notes, and his translation of the 1625 Prolegomena passages, stay out of the layer. Grotius's and Barbeyrac's notes are period text.

## Sources the collection holds

- Barbeyrac's French (GRO24): the same work, 996 §§ and the Prolegomena in 64. It maps the Latin to the French and the English, and through it the collection's reuse tables that point to GRO24 reach the Latin.
- Cicero and Seneca (Latin Library texts) and the Digest, book I: sources Grotius quotes.

## Checklist

- [x] 0. Witness: Amsterdam 1646, Naples copy; second copy; English PDFs found.
- [x] 1. Transcription (Claude Sonnet, `lean-reader`), QC against the OCR, second reading of sample, worst and Greek pages (Claude Opus). Done 2026-12-08: `texts/grotius-de-jure-belli-1646/`, 673 scans, 385 pages read twice, 5,164 corrections; see its README.
- [ ] 2. Units by Liber, Caput, § (I.1.1); dedication, Prolegomena; annotations; gold set: Grotius's citations of Cicero and Seneca. Units done 2026-12-08: 1,058 (Ded, Prol.0–62, 3 book and 56 chapter headings, 997 §§); version 1.0 built with the English layer (`tools/transcription/en_align_jbp.py`).
- [ ] 3. Sources: GRO24, Cicero, Seneca, Digest I.
- [ ] 4. Reuse: Cicero and Seneca (Latin against Latin).
- [ ] 5. Divergences: to decide after step 4.
- [x] 6. Incoming links: the tables that point to GRO24. Done 2026-12-08: `link_editions.py` links 1,941 of their 2,585 rows to the Latin § that GRO24 translates (`tools/transcription/jbp_map.py`). Rows on Barbeyrac's notes and preface get none.
- [ ] 7. Build; English layer and flags; glosses (Greek); catalogue; checks; changelog.
- [ ] Cost: agent calls and tokens per step.
