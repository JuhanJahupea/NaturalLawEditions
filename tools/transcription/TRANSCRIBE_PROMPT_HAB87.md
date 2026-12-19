# Transcription instructions (Pufendorf, *De habitu religionis christianae ad vitam civilem*, Bremen: Schwerdfeger 1687; siglum HAB87)

You are transcribing scanned pages of a 17th-century Latin book: Samuel Pufendorf, *De habitu religionis christianae ad vitam civilem, liber singularis. Accedunt Animadversiones ad aliqua loca è Politica Adriani Houtuyn* (Bremen, Anthonius Guntherus Schwerdfeger, 1687), archive.org copy bub_gb_K5UKOICcYckC (a Google scan of the Rome copy). Small pages of about 26 lines, with short side notes in italics in the outer margin. Front matter: title page, a dedication in italics to the Elector of Brandenburg, an "EPITOME" listing the 54 §§ (pp. 1–4). The text: paragraphs numbered "§. 1.", "§. 2." … to 54 (pp. 5–195). Then an appendix, "APPENDICIS loco … Animadversiones ad aliqua loca … Politicæ … Adriani Houtuyn" (pp. 196–224). Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/HAB87/p<NNNN>.jpg` (NNNN = scan number, 4 digits), trimmed to the printed area. Read it once.
- Ignore the "Digitized by Google" mark, library stamps, handwriting, show-through and specks; mention odd ones in notes_scan.

## Diplomatic rules
- Keep original spelling, accents (quàm, à, ità, è), capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- The sign for -que after q: write "q;" ("plerisq;", "neq;").
- A tilde or bar over a vowel standing for m or n: write the vowel with a combining tilde as printed ("quã", "omniũ").
- "&" as printed; æ and œ as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("obligatio-\nnis"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup. A large decorated initial is written as a normal capital joined to its word ("INter quæſtiones").
- Quotation marks the print sets beside quoted lines (“ at the start or end of a line): write “ where printed, at the line's start or end as on the page.
- Greek and Hebrew as printed. Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: the running head without the page number; usually "" (the head is only the number between ornaments).
- page: printed page number as a string ("10"), or "". Pages 1–224; the title page and the dedication are unnumbered.
- body: the text, with marker lines (each on its own line):
  - "<<DEDICATIO>>" before the dedication's first line; "<<EPITOME>>" before the heading "DE HABITU RELIGIONIS … EPITOME"; "<<TEXTUS>>" before the heading that opens the text on p. 5, if there is one, else before its first line; "<<APPENDIX>>" before the heading "APPENDICIS loco …".
  - "<<§ n>>" where a numbered paragraph begins: the print opens it with "§. 5." Keep the printed number after the marker ("<<§ 5>>\n§. 5. Ex hoc autem, …"). n is the printed number in arabic figures. If the printed number is plainly wrong (out of sequence), still write the printed number and note it in notes_scan. The first paragraph of the text has no number: no marker.
  - In the appendix, where a paragraph names the § of Houtuyn it answers ("Ad §. LXIV." or "§. LXIV." in the text), no marker: write the line as printed.
  - In the Epitome, the numbers of the list stay in the text as printed ("1. De Religione ante civitates. 2. …"); no markers.
- margin: the side notes, as [{"line": n, "text": "..."}]: n = the 1-based body line (marker lines counted) beside which the note begins; text with its line breaks as "\n" and its hyphens as printed, italics without markup. [] if none.
- notes: footnotes, if any, as {"mark": "*", "text": "..."}; usually [].
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A 3", "B 2"), or "".
- kind: "title", "dedication", "contents" (the Epitome), "text", "appendix", "blank", "other".
- notes_scan: anything odd (faint, cropped edge, gutter shadow, words read from context), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/HAB87/s<NNNN>.json` as UTF-8 JSON:
{"vol":"HAB87","scan":30,"kind":"text","page":"10","head":"","body":"...","margin":[{"line":12,"text":"Id quomodo ſe\nhabeat in\nlibertate\nnaturali."}],"notes":[],"catch":"re","sig":"","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "HAB87 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges>; problems: <none, or scans and what>".
