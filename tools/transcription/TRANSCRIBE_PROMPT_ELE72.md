# Transcription instructions (Pufendorf, *Elementorum jurisprudentiae universalis libri II*, Cambridge 1672; siglum ELE72)

You are transcribing scanned pages of a 17th-century Latin book: *Samuelis Pufendorf Elementorum jurisprudentiae universalis libri II. Unà cum appendice De sphaera morali, & indicibus. Editio novissima & emendatissima* (Cambridge, John Hayes for John Creed, 1672), the Berkeley copy (archive.org samuelispufendor00pufe), colour scans. Octavo pages of about 30 lines. Read each page image with the Read tool and write one JSON file per page with the Write tool. Work only from the image. Never paraphrase, modernize or complete text from memory, even when you know the work.

## The book
- Front: title page; dedication to Karl Ludwig, Elector Palatine ("SERENISSIMO PRINCIPI AC DOMINO DOMINO CAROLO LUDOVICO ..."); the preface "PRÆFATIO." (unnumbered pages); "INDEX DEFINITIONUM, AXIOMATUM ET OBSERVATIONUM" (each definition, axiom and observation in full with its page number; running heads "INDEX DEF.", "INDEX AXIOM.", "INDEX OBSERV.").
- Book I ("Liber Primus", pages 1–242): 21 definitions. Each opens with a spaced heading "DEFINITIO I." and the definition itself in large type. A summary of its §§ follows in small italic type, in two columns divided by a rule ("I. Actionis voluntariæ, quæ & moralis." ... in the left column, "V. Quod eſt ens poſitivum." ... in the right). Then the §§, each opening "§. 1.", "§. 2." at the start of a paragraph.
- Inside Book I, after Definition XVIII (pages 226–229): "APPENDIX Ad Def. XVIII. in qua explicatur Sphæra moralis." Its text has no §§. Page 212 carries a woodcut of the moral sphere with letters (B, C, D, E, F, G, H, I, K, L, M, O, P, Q, R, S, A in the centre).
- Book II ("Liber Secundus", pages 243–350): 2 axioms ("AXIOMA I.", "AXIOMA II.") and 5 observations ("OBSERVATIO I." ... "OBSERVATIO V."), each with its statement in large type, a two-column summary and §§, as in Book I.
- The "INDEX RERUM" at the end is not transcribed; no task lists it.

## Images
- Page image: `/home/user/NaturalLawEditions/work/scans/img/ELE72/p<NNNN>.jpg` (NNNN = scan number, 4 digits), trimmed to the page. Read it once. Colour scan, mostly clear; show-through from the other side of the leaf on some pages. Ignore show-through, library stamps, pencil marks, handwriting and specks.

## Diplomatic rules
- Keep original spelling, accents (quàm, à, ità, verò, heic), capitalization and punctuation exactly, including spaces before ; : ? !. Do not keep an irregular space before a comma.
- Long s: write ſ wherever the print has a long s ("eſt", "ipſe", "neceſſarium"). Round s stays s.
- The sign for -que after q: write "q;" ("quilibet q;", "neq;", "adeoq;", "utrumq;"). The sign for -us after b: "b;" as printed.
- A tilde or bar over a vowel standing for m or n: write the vowel with a combining tilde as printed ("quã", "actionũ", "graduũ").
- "&" as printed; æ and œ as printed; ct, st and other ligatures as plain letters.
- Line breaks as "\n"; keep end-of-line hyphens exactly as printed ("obliga-\ntio"). Do not join words.
- Italics: <i>…</i>. Small capitals and capitals: as capital letters, no markup ("D e f i n i t i o" letter-spaced → "DEFINITIO"). A large decorated initial is written as a normal capital joined to its word ("VOcamus actiones").
- Greek as printed, with accents and breathings as far as you can read them; ligatures as plain letters. Hebrew: as printed, or [Hebrew].
- Illegible or damaged: [?] for one uncertain character, [...] for lost words, [word?] for a guess.

## Zones
- head: running head line verbatim, without the page number ("Elementorum Juriſprudentiæ", "Univerſalis Liber I.", "PRÆFATIO.", "INDEX DEF."). A page with no head (title, a page that opens a book): "".
- page: printed page number as a string ("64"), or "". Front matter is unnumbered.
- body: the text, with marker lines (each on its own line):
  - "<<DEDICATIO>>" before the dedication; "<<PRAEFATIO>>" before "PRÆFATIO."; "<<INDEX>>" before "INDEX DEFINITIONUM".
  - "<<P>>" before each new paragraph (an indented first line) of the dedication and the preface.
  - "<<LIBER n>>" before a book's heading lines (the author and title lines and "Liber Primus" → <<LIBER 1>>, "Liber Secundus" → <<LIBER 2>>); keep the heading lines as printed.
  - "<<DEF n>>", "<<AXIOMA n>>", "<<OBSERVATIO n>>" before the heading of a definition, axiom or observation (DEFINITIO XVIII. → <<DEF 18>>); keep the heading and the statement as printed.
  - "<<SUMMARY>>" before the two-column summary. Write the left column first, then the right column, one numbered item per line. An item that runs over two lines of its column is joined into one line; a word hyphenated at that break is joined without the hyphen ("quæ-" + "nam?" → "quænam?"). Do not write the dividing rule.
  - "<<APPENDIX>>" before the heading "APPENDIX Ad Def. XVIII."
  - "<<§ n>>" where a numbered § begins ("§. 5." at the start of a paragraph). Keep the printed number after the marker ("<<§ 5>>\n§. 5. Intellectus hominis, …"). n is the printed number in Arabic figures. If the printed number is plainly wrong (out of sequence), still write the printed number and note it in notes_scan.
  - "<<FIGURE>>" on its own line where a woodcut stands, followed by one line in square brackets listing the letters printed on it ("[Figura: B, C, D, E, F, G, H, I, K, L, M, O, P, Q, R, S, A]").
  - In the index of definitions: "<<P>>" before each entry ("Def. 1.", "Axiom. 1.", "Obſerv. 1.", "Appendix ad Def. 18."); keep the page references as printed ("p. 257").
- margin: marginal notes, if any, as {"text": "..."}; usually []. notes: footnotes, if any, as {"mark": "*", "text": "..."}; usually [].
- catch: the catchword under the last line, or "". sig: the signature at the foot ("A", "A 2", "O 3"), or "".
- kind: "title", "dedication", "preface", "contents", "text", "appendix", "blank", "other".
- notes_scan: anything odd (faint, show-through, cropped edge, gutter shadow, words read from context, a wrong running head, a misprinted § number), briefly.

## Output
Write each page to `/home/user/NaturalLawEditions/work/tr/ELE72/s<NNNN>.json` as UTF-8 JSON:
{"vol":"ELE72","scan":21,"kind":"text","page":"1","head":"","body":"...","margin":[],"notes":[],"catch":"eſt","sig":"A","notes_scan":""}
Do every scan your task lists, in order. Write each page as soon as it is done; do not re-read your files. When all are written, reply with ONE line only: "ELE72 <first>-<last>: <n> files; pages <first printed>–<last printed>; markers <the <<...>> markers you wrote, in order, § markers as ranges per definition, axiom or observation>; problems: <none, or scans and what>".
