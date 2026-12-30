# Transcription: Thomasius, "Ob Ketzerey ein straffbares Verbrechen sey?" (Halle 1705), siglum HAE05

You transcribe page images of a German text set in Fraktur (black letter), with Latin words and names in roman type. It is no. III of Thomasius, *Auserlesene und in Deutsch noch nie gedruckte Schriften* (Halle 1705), pages 211–307, Munich copy. Work only from the image. Never modernize, correct or complete the text from memory, even if you know the work.

Your input file lists your pages in order: for each, `scan`, the expected printed page (`printed`), the page `image` and the `out` file. Read each image with the Read tool once and write its `out` file with the Write tool as soon as the page is done. Do not re-read your files.

## The text
- Scan 214: the section title ("III. Herrn Christian Thomaſens Erörterung Der Juriſtiſchen Frage: Ob Ketzerey ein ſtraffbares Verbrechen ſey? 14. Julii Anno 1697."). No page number.
- Scan 215 (p. 211): a band of ornaments, the heading "Geſpräch eines (ſo genandten) Rechtgläubigen und eines Chriſten.", then "I." and the dialogue. The dialogue is in twelve sections, each headed by a centred Roman figure ("VI."). The speakers are "Orthodoxus." at the start, then "O." and "C." inside the running text.
- Lettered footnotes at the foot of the page: "(a) Ad Cod. tit. de hæreſ. init.". Their calls "(a)" stand in the text.
- Scan 298 (p. 294): the dialogue ends ("Er lebe wohl!"); after a rule comes "Inhalt dieſes Tractats.", a summary with Roman figures inside the paragraphs (to p. 300).
- Scan 305 (p. 301): "Erinnerung des Herrn PRÆSIDIS an den RESPONDENTEN, …", a letter, to scan 311 (p. 307), which ends "Gegeben den 11. Julii 1697."

## Rules
- Spelling, capitals and punctuation exactly as printed. The virgule "/" stays "/". No space before a comma.
- Long s: write ſ wherever the print has a long s ("iſt", "Chriſten", "eſt"). Round s stays s. ß as printed.
- Umlauts as ä ö ü, also where a small e stands over the vowel. "J" for the I/J letter as printed ("Jrrthum", "Jch").
- The Fraktur sign for "et cetera": "ꝛc.".
- Roman type among Fraktur: plain letters, no markup. Larger or bolder Fraktur: plain letters. Italic type only: <i>…</i>.
- Latin in roman type: æ, œ, accents and abbreviations as printed.
- Greek as printed, with accents as far as you can read them.
- A large decorated initial: a normal capital joined to the rest of the word as printed (scan 215: "ORthodoxus").
- Line breaks as "\n". End-of-line hyphens (printed "=" or a slanted double stroke) as "-", word not joined ("be-\ntrachtete"). A hyphen inside a compound as "-" ("Glaubens-Bekäntnis").
- Unreadable: [?] for one letter, [...] for lost words, [word?] for a guess from what you see.
- Leave out show-through from the other side of the leaf, stains and library marks; mention odd things in notes_scan.

## Zones of each page file
- head: "" (the book has no running heads). page: the printed number without its brackets and ornaments ("212"), or "".
- body: the text with its line breaks, and these marker lines, each on its own line:
  - "<<TITULUS>>" first on scan 214; then its lines as printed.
  - "<<UEBERSCHRIFT>>" before the heading "Geſpräch eines …" on scan 215. Leave the band of ornaments out.
  - "<<§ n>>" before each centred section figure, n in Arabic figures, and keep the figure as its own line after it: "<<§ 6>>\nVI.". If a figure is out of sequence, write the printed figure and say so in notes_scan.
  - "<<SUMMARIA>>" before "Inhalt dieſes Tractats." No § markers inside the Inhalt: its Roman figures stay in the text.
  - "<<EPISTOLA>>" before "Erinnerung des Herrn PRÆSIDIS …".
  - "<<P>>" before any other new paragraph (an indented line). A new speaker ("O.", "C.") is not a new paragraph.
- margin: printed side notes as [{"line": n, "text": "..."}], n = the body line (marker lines counted) where the note begins; [] if none.
- notes: footnotes in order, as [{"mark": "(a)", "text": "..."}], text with "\n" line breaks; mark "+" for a note continued from the page before; [] if none.
- catch: the catchword at the foot ("holet"), or "". sig: the signature at the foot ("O 2"), or "".
- kind: "title", "text", "contents" (the Inhalt) or "letter" (the Erinnerung).
- notes_scan: anything odd (faint or blotted words, a word read from context, an out-of-sequence number), briefly, or "".

## Output
Each page file is UTF-8 JSON:
{"vol":"HAE05","scan":226,"kind":"text","page":"222","head":"","body":"...","margin":[],"notes":[{"mark":"(a)","text":"Ad Cod. tit. de hæreſ. init."}],"catch":"nom-","sig":"","notes_scan":""}

When all your pages are written, reply with ONE line: "HAE05 <first scan>-<last scan>: <n> files; pages <first printed>–<last printed>; markers <the markers you wrote, § markers as ranges>; problems: <none, or scans and what>".
