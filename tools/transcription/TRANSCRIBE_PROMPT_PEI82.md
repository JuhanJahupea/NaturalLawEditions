# Transcription instructions (Pufendorf, *Einleitung zu der Historie der vornehmsten Reiche und Staaten*, Frankfurt am Main 1682; siglum PEI82)

You are transcribing scanned pages of a German book set in Fraktur (black letter): Samuel Pufendorf, *Einleitung zu der Historie der Vornehmsten Reiche und Staaten/ so itziger Zeit in Europa sich befinden* (Frankfurt am Main: Friedrich Knoch, 1682), the SLUB Dresden copy (Hist.univ.A.951-1) as the Deutsches Textarchiv shows it. Small pages of about 32 lines, with short side notes in the outer margin (names, dates, topics). Foreign words and names are often set in roman type (Antiqua) among the Fraktur. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- Scan 7: title page. Scans 9-22: the publisher's dedication to Ernst Ludwig, hereditary prince of Hessen, signed "Friderich Knoch" (no page numbers). Scans 23-30: "Vorrede/ An den Günſtigen Leſer." (Pufendorf's preface; running head "Vorrede."; signatures ")( )(" and the like).
- Scans 31-925: pages 1-895 (page = scan - 30). Scan 31 opens with the heading "Samuelis Pufendorff Einleitung zu der Hiſtorie der vornehmſten Reiche und Staaten/ ſo jetziger Zeit in Europa ſich befinden." and "Das Erſte Capitel." Twelve chapters ("Das Zweyte Capitel. Vom Königreich Spanien.", … "Das zwölffte Capitel/ Von der Geiſtlichen Monarchie des Stuhls zu Rom."), each in numbered §§ ("§. 1.", "§. 2." …) that begin at the head of a line. The page number stands at the top beside the running head ("Das II. Capitel" on the left pages, a short title such as "von Spanien." on the right pages); on a chapter's first page it stands between ornaments ("(1)").
- Scans 927-939: "Regiſter/ Der vornehmſten Sachen." (index by letters, page numbers after each entry). Scan 940: "Errata." Scans 1-6, 8, 926, 941-944: covers and blank leaves.

## Images
- Each page in two parts at high resolution: `/home/user/NaturalLawEditions/work/pufendorf_einleitung/scans/img/PEI82h/p<NNNN>a.jpg` (upper 55% of the page) and `.../p<NNNN>b.jpg` (lower 55%), NNNN = scan number, 4 digits. The parts overlap: the lines in the overlap appear in both; transcribe them once. Read each part once. The whole page at lower resolution, if you need it to place a side note: `/home/user/NaturalLawEditions/work/pufendorf_einleitung/scans/img/PEI82/p<NNNN>.jpg`.
- Ignore show-through (the faint mirrored text of the other side of the leaf), stains, the dark edge of the book, the library's label "SLUB Dresden, Hist.univ.A.951-1" at the foot of the image, and any handwriting. Mention odd things in notes_scan.

## Diplomatic rules
- Keep original spelling, capitalization and punctuation exactly. The virgule "/" stays "/" (it is the main comma of this print) and is followed by a space ("gelebet/ und"), also where the print sets the next word close to it; a real comma stays ",". No space before , . ; : ? ! even where the print sets one.
- Long s: write ſ wherever the print has a long s ("iſt", "deſſen", "Hiſtorie"). Round s stays s. ß as printed ("daß", "Haußvater").
- Umlauts: ä ö ü, also where the print sets a small e over the vowel. Capital umlauts as printed ("Ae", "Ue", "Ä").
- r: the round r (r rotunda, after o and some other letters) is written r. The abbreviation for "et cetera" ("rc." with a round r) is written "ꝛc.".
- A tilde or bar over a letter for m or n: the letter with a combining tilde, as printed ("kom̃t", "Uñ", "Polẽ", "welchẽ").
- "J" for I and J as printed ("Jndien", "Jſabella", "Jn").
- Roman type (Antiqua) among the Fraktur: plain letters, no markup. Italic type: <i>…</i>, opened and closed on each line. Small capitals and capitals: as capital letters, no markup. Letter-spaced words without the spaces. A large decorated initial is written as a normal capital joined to its word ("ES kan …", "DAß die …").
- Ligatures (ch, ck, tz, ſt, ſſ, ff) as plain letters.
- Line breaks as "\n". Keep end-of-line hyphens: the print uses a double stroke "=" (or a short stroke); write "-" ("Ge-\nſchlechts"). Do not join words. A hyphen inside a compound ("Erb-Printz", "Oſt-Jndien") is written "-".
- Greek as printed, with accents and breathings as far as you can read them.
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a reading from the sense. A letter the print failed to ink (a blank where the type should be) is [?].

## Zones
- head: the running head without the page number ("Das II. Capitel", "von Spanien.", "Vorrede.", "Regiſter."), or "".
- page: the printed page number as a string ("109"); a page number printed wrongly stays as printed (note it in notes_scan). "" where none is printed.
- body: the text, with marker lines (each on its own line):
  - "<<TITULUS>>" before the first line of the title page; keep every line as printed.
  - "<<DEDICATIO>>" before the first line of the dedication ("Dem Durchleuchtigſten Für-").
  - "<<VORREDE>>" before "Vorrede/" (scan 23).
  - "<<UEBERSCHRIFT>>" before "Samuelis Pufendorff" on scan 31 (the heading of the whole work).
  - "<<CAP n>>" before "Das … Capitel" and its title lines; n = the chapter in Arabic figures (1-12).
  - "<<§ n>>" before the line where a § begins. Keep the printed number after the marker ("<<§ 2>>\n§. 2. Daß aber die Haußväter …"). n is the printed number in Arabic figures. If the printed number is out of sequence or damaged, still write what is printed in the text, give n the number the sequence requires, and say so in notes_scan ("§. 1. printed for § 12").
  - "<<P>>" before a new paragraph inside a § or in the dedication and the preface (an indented first line). Not before a § (that has its marker) and not for a line that only looks short.
  - "<<REGISTER>>" before "Regiſter/" (scan 927); "<<ERRATA>>" before "Errata." (scan 940). In the Register, one entry or sub-entry per line as printed, with its page numbers.
- margin: the side notes, as [{"line": n, "text": "..."}]: n = the 1-based body line (marker lines counted) beside which the note begins; text with its line breaks as "\n" and its hyphens as printed. Only printed notes. [] if none.
- notes: [] (the book has no footnotes).
- catch: the catchword under the last line (often a syllable, "auſſer", "Amt", "§. 12. Phi-"), or "". sig: the signature at the foot ("A", "A ij", "Lll"), or "".
- kind: "title", "dedication", "preface", "text", "index", "errata", "blank".
- notes_scan: anything odd (faint or blotted letters, a cropped edge, letters read from context, a misprinted page or § number), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/pufendorf_einleitung/tr/PEI82V/s<NNNN>.json` as UTF-8 JSON:
{"vol":"PEI82","scan":139,"kind":"text","page":"109","head":"von Spanien.","body":"<<§ 12>>\n§. 1. Philippo III. hatte zwar ſein Va-\nter Friede …","margin":[{"line":2,"text":"Philippus\nIII."}],"notes":[],"catch":"mattet/","sig":"","notes_scan":"§. 1. printed for § 12"}
Do every scan your task lists, in order. If a file for a scan already exists, skip that scan. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "PEI82 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges>; problems: <none, or scans and what>".
