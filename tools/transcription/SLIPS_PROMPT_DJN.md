# Slips of the transcription: Pufendorf, *De jure naturae et gentium* (Amsterdam 1688)

The batch file holds units of a new transcription of a Latin print, made from page images (read by Claude Sonnet, checked by Claude Opus): Samuel Pufendorf, *De jure naturae et gentium libri octo*, Amsterdam 1688. A unit id is the book, chapter and § (II.6.6 = Book II, chapter 6, § 6; II.6.0 = the chapter heading; I.0.0 = the book heading); Praef2 is the preface of 1684, Praef1 the preface of 1672. Each unit has its `text`, `page` (the scan of its first page) and, for a §, `side`: its side title, taken from the summary at the head of the chapter. The transcription can hold slips made when the page images were read. Find them. Also read each mark of doubt left in the text ("[?]", "[??]", "c. 4[?]", "p[?]orum") and propose a reading where you can.

Slips to report:
- A word split by a space: "con sensus", "obli gatio".
- Two words run together: "jusnaturæ", "quodsi" where the print plainly has two words, "eamque­rem".
- A space in the wrong place: "ne quis quam" for "nequisquam" is old usage and stays; "obli gationem quea t" is a slip.
- A letter misread that leaves a non-word or plain nonsense: long s read as f ("fuum", "efse"), "c" for "e" ("cum" for "eum" where only "eum" makes sense), "rn" for "m", "u" for "n", "li" for "h", "t" for "r", a dropped or doubled letter ("obligatonem", "naturra").
- The rest of a word broken at a line end: a hyphen left inside a word ("obli-gatio", "obli- gatio").
- A Greek word split by a space or run into the next word, or a Latin letter inside a Greek word (Latin "o", "v" or "x" for Greek ο, ν or χ).

Do not report:
- The spelling and forms of the 1688 print: æ and œ; j and v (jus, vel, Juris); accents on adverbs and particles (à, è, quàm, verò, causâ, aliàs, nî, imò, tantùm, cùm, quòd, expressè) and the diaeresis (Laërtius, coërcere, Poëta, aëris); "q;" for -que ("quoq;", "neq;"); "&" for et; caussa, quum, quicquid, adparet, hautquidquam, adsero, inprimis, setius; "ss" for the print's long-s ligature. Keep them.
- Abbreviated citations: "l. 2. c. 3. §. 4.", "d. l.", "h. l.", "l. 3. D. de just. & jure", "ff.", "C.", "Inst.", "Add.", "Conf.", "Vid.", "seqq.", "p. m. 107". The figures in a citation are not slips unless a mark of doubt stands there.
- The space before ; : ? and ! is removed throughout: a stop set close to the word is not a slip.
- Style, grammar or punctuation that reads correctly as Latin of the time.
- Misprints of the original print. The transcription keeps them, and you cannot tell them from slips without the page image: report one only where the word is plain nonsense, and mark it `"sure": false`.
- The Greek accents and breathings, unless a letter is plainly wrong.

For a mark of doubt: give the reading you propose in "new" (from the sense, the grammar or the work cited), "kind": "doubt", and "sure": true only where the context leaves one reading (for example a § number that the next citation repeats). Where you cannot propose a reading, give "new" equal to "old" and "sure": false. Do not guess the figures of a citation from memory of the cited work unless you know the passage.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" (the text) or "side" (the side title), "old": "<the exact characters in the text, with a few words around them so that they occur once in that part of the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter" | "hyphen" | "greek" | "doubt", "sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text. "sure" is false where the reading is doubtful. Write [] if there is nothing.

## How to work

Your message lists the batches: for each, an input file `work/djng/slips/batch_NN.json` and an output file `work/djng/slips/out_NN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. When all batches are done, reply with one line per batch: the number of slips and of doubts read.
