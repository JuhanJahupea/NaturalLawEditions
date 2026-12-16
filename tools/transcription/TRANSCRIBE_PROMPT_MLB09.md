# Transcription instructions (Grotius, *Mare liberum*, Leiden 1609; siglum MLB09)

You are transcribing scanned pages of a 17th-century Latin book: [Hugo Grotius], *Mare liberum sive de iure quod Batavis competit ad Indicana commercia dissertatio* (Leiden: Louis Elzevir, 1609), the Koninklijke Bibliotheek copy 893 G 6 (archive.org ned-kbn-all-00009105-001). Small quarto pages of about 26 lines. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- Scan 12: the title page (title, printer's device, imprint). Scan 13: "CAPITA DISSERTATIONIS.", the list of the thirteen chapters ("Cap. I. ..."). Scans 14–23: the dedication "AD PRINCIPES POPVLOSQVE LIBEROS ORBIS CHRISTIANI", in italic, unnumbered pages.
- Scans 24–89: the text, pages 1–66 (some page numbers are misprinted; write them as printed). The first page repeats the title ("MARE LIBERVM SIVE DE IVRE QVOD BATAVIS ...") above "CAPVT I." and the chapter title in italics. Each later chapter opens with "CAPVT II." and an italic title. Running heads: "MARE" on left pages, "LIBERVM." on right pages, with the page number. The last page ends "FINIS.".
- Scans 90–91: an italic notice ("Cum sub hoc tempus plurimæ Regis Hispaniarum literæ ...") and the letters of the King of Spain in Latin.
- Marginal notes stand in the outer margin: references ("Vide Inſt. de rerum diviſ. §. per tradit.", "Luc. 12. 14.") and summaries.
- The images show a dark border, the edge of the facing page and a banner "Early European Books, Copyright © 2011 ProQuest LLC ... 893 G 6" at the foot. Ignore the border, the facing page and the banner.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/MLB09/p<NNNN>.jpg` (NNNN = scan number, 4 digits). Read it once.
- Ignore library stamps, handwriting, show-through and specks; mention odd ones in notes_scan.
- Where letters are lost in the gutter or at the edge, write the letters you see and [?] for each lost letter; give a guess as [word?]. Note the lines in notes_scan.

## Diplomatic rules
- Keep original spelling, accents (à, è, quàm, verò as printed), capitalization and punctuation exactly, including the spaces the print sets before ; : ? !. Do not keep an irregular space before a comma.
- U and V, I and J as printed ("CAPVT", "Iure", "jus", "vult").
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "poſſeſſio"). Round s stays s.
- The -que abbreviation: "q;" as printed ("atq;", "idq;"). A tilde or bar over a vowel standing for m or n: write the vowel with a combining tilde as printed ("Diſputationẽ", "tamẽ", "quandoquidẽ"). Do not expand.
- "&" as printed; æ and œ as printed (also the e with a hook, ę: write "ę"); ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("brevi-\nter"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup. A large decorated initial is written as a normal capital joined to its word ("PROPOSITVM eſt").
- Greek as printed, with accents and breathings as far as you can read them.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: the running head without the page number ("MARE", "LIBERVM."), or "".
- page: the printed page number as a string ("8"), or "". Write the number as printed, even out of sequence, and note it in notes_scan.
- body: the text, with marker lines (each on its own line):
  - "<<TITULUS>>" before the lines of the title page (keep every line, the imprint included; describe the device in notes_scan).
  - "<<CAPITA>>" before "CAPITA DISSERTATIONIS."; "<<P>>" before each chapter line of that list.
  - "<<DEDICATIO>>" before "AD PRINCIPES ..." (its first page only); "<<P>>" before each new paragraph of the dedication.
  - "<<CAP n>>" before a chapter heading ("CAPVT V." → <<CAP 5>>); keep the heading and the italic chapter title as printed. On the first text page keep the title lines above it.
  - "<<P>>" before any other new paragraph (an indented line).
  - "<<FINIS>>" before "FINIS.".
  - "<<APPENDIX>>" before the first line of scan 90; "<<P>>" before each new letter or paragraph there.
- margin: marginal notes, in order from the top: {"line": k, "text": "..."}, k = the number of the body line (counting the lines of body from 1, marker lines included) beside which the note's first line stands. Keep its own line breaks as "\n" and its italics as <i>…</i>.
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A", "B 2", "E 2"), or "".
- kind: "title", "contents", "dedication", "text", "appendix", "blank", "other".
- notes_scan: anything odd (faint, cropped edge, gutter shadow, words read from context, a misprinted page number), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/MLB09/s<NNNN>.json` as UTF-8 JSON:
{"vol":"MLB09","scan":31,"kind":"text","page":"8","head":"MARE","body":"...","margin":[{"line":1,"text":"<i>Vide Oſorium.</i>"}],"catch":"alias","sig":"","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "MLB09 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order>; problems: <none, or scans and what>".
