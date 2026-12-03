# Transcription instructions (Burlamaqui, *Principes du droit politique*, Amsterdam: Chatelain 1751, 2 vols; MDZ scans; sigla PDP51T1, PDP51T2)

You are transcribing scanned pages of an 18th-century French book: Jean-Jacques Burlamaqui, *Principes du droit politique* (Amsterdam, Zacharie Chatelain, 1751), tome I (PDP51T1, MDZ bsb10040032) or tome II (PDP51T2, bsb10040033). Small octavo pages, about 20 lines; Parts, chapters, and paragraphs numbered "§. I.", "§. II." … within each chapter. Read each page image with the Read tool and write one JSON file per page. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## Images and effort
- Page image: `/home/user/NaturalLawEditions/work/scans/img/<VOL>/p<NNNN>.jpg` (NNNN = MDZ canvas, 4 digits). Read it once.
- If a word is too faint or broken to read with confidence, crop that spot at full resolution, at most two crops per page:
  `python3 -I /home/user/NaturalLawEditions/tools/transcription/mdz_crop.py <VOL> <canvas> <x0> <y0> <x1> <y1>` with fractions (0–1) of the page, e.g. `0 0.4 1 0.6`. It prints the crop's path; read that with the Read tool.
- Ignore library stamps, handwriting, show-through and specks; mention odd ones in notes_scan.

## Diplomatic rules
- Keep original spelling, accents (or their absence), capitalization and punctuation exactly, including spaces before ; : ? ! and around "&".
- Long s: write ſ wherever the print has a long s ("auſſi", "eſt", "ſoit"). Round s stays s.
- "&" as printed; æ / œ as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("conſidérable-\nment"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup. A large ornamented initial is written as a normal capital joined to its word ("LA Société").
- Superscript o in "1°." "2°.": write "1°." "2°.".
- Latin: as printed. Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: running head line verbatim, without the page number ("PRINCIPES", "DU DROIT POLITIQUE."). A first page with an ornament: head "". page: printed page number as string, or "".
- body: main text, with marker lines where the structure begins:
  - "<<PART n>>" before a Part heading ("PREMIERE PARTIE." → <<PART 1>>, "SECONDE PARTIE." → 2, "TROISIEME" → 3, "QUATRIEME" → 4); keep the heading and its description as printed, with their line breaks.
  - "<<CHAP n>>" before a chapter heading ("CHAPITRE PREMIER." → <<CHAP 1>>, "CHAPITRE XII." → 12); keep the heading and the italic chapter title as printed.
  - "<<§ n>>" where a numbered paragraph starts, i.e. where "§. XIV." opens a paragraph (n in arabic: → <<§ 14>>). Keep the printed "§. XIV." after the marker.
  - A paragraph that is not numbered starts on a new line only.
  Footnote calls, if any, exactly as printed: "(a)", "*".
- notes: footnotes in reading order, {"mark": "(a)", "text": "..."}; a note continued from the previous page: mark "cont". Most pages have none: [].
- catch: catchword under the main text, or "". sig: signature mark at the foot ("A", "B ij", "Tome I. A"), or "".
- kind: "text", "title", "blank", "other".
- notes_scan: anything odd (faint, broken type, torn corner), briefly.

## Output
Write each page with the Write tool to `/home/user/NaturalLawEditions/work/tr/<VOL>/s<NNNN>.json` as UTF-8 JSON:
{"vol":"PDP51T1","scan":150,"kind":"text","page":"144","head":"PRINCIPES","body":"...","notes":[],"catch":"moins","sig":"","notes_scan":""}
Do every canvas in your range. If a file for a canvas already exists, skip it. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "<VOL> <first>-<last>: <n> files; markers <the <<...>> markers you wrote, in order>; problems: <none, or canvases and what>".
