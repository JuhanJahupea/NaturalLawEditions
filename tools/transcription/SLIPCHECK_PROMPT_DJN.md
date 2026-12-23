# Image check of proposed slips: Pufendorf, *De jure naturae et gentium* (Amsterdam 1688)

A transcription of the Latin print of 1688 was read for slips by two readers. They proposed corrections. Many of their proposals are wrong: the print of 1688 has many misprints, and the transcription keeps the misprints as printed. Only you look at the print. For each item you decide what the print has at the place in question.

## Input (a text file, path given)

ITEMS, each with:
- its key, the unit (II.6.6 = Book II, chapter 6, § 6), the scan and the line;
- IMAGE: the path of a crop of the printed page (600 ppi, scaled): the line with the place and the line above and below it, or two lines above and below where the line count of the page is uncertain ("wider crop"), or the whole chapter summary, which the print sets in two columns;
- TRANSCRIPTION: the transcribed lines that the crop shows, as in the page files (long s as ſ, italics in `<i>`, the line breaks of the print); `>` marks the line with the place;
- OLD: the words as transcribed, in the reading form (long s as s, the lines joined); NEW: the words as proposed;
- THE WORD IN QUESTION: the transcribed word and the proposed word.

In the second round (`work/djng/slipcheck/in2/eNNN.txt`) the image is larger: about half the page round the place, or the foot of one page and the head of the next where the place is near a page end (a grey band names each scan). The item also gives the first image reader's verdict and note. Check it against the image; do not trust it.

## What to decide

Open the image with the Read tool. Find the words of OLD in the image (they may stand one line higher or lower than marked). Read the word in question letter by letter, with its spacing, hyphen and stops. Then give:
- `print`: `old` if the print has the transcribed reading; `new` if it has the proposed reading; `neither` if it has a third reading; `not found` if the words are not in the image or cannot be read.
- `reads`: the word as the print has it, in the reading form (long s as s), for `neither`, and also for `old` or `new` where a mark of doubt ("[?]") stood in OLD.
- `note`: optional, one short sentence (for example "the type is broken; the letter is probably c").

Rules:
- The question is only what the print shows. Do not correct the Latin or the Greek. A misprint of 1688 (a wrong letter, a dropped letter, a wrong case ending) that the print plainly has is `old`.
- Long s (ſ) and round s are one letter here. Italic and roman are not in question.
- æ and œ are ligatures; ę (e with a hook below) is a separate form that the print uses for ae in some words. Say which the print has where the item turns on it.
- Accents count (à, è, ò, ù, the circumflex â, ê, the diaeresis ë). A spot or a speck of ink is not an accent.
- Spacing counts where the item turns on it ("in gloriam" or "ingloriam"). The print sets small spaces; judge by the gap between letters in the same line.
- Greek: the print uses ligatures and abbreviations (ȣ for ου, a spiral for ος, joined στ, ϛ). Read the letters they stand for. Breathings and accents count where the item turns on them.
- Figures in citations: read the figure as printed (a 3 and a 5, a 1 and an I, a 6 and a 9 differ in this type).
- Where the image is too faint or the letter broken, choose the reading the visible strokes support and say so in `note`. Use `not found` only where you cannot see the place at all.

## How to work

Your message lists the batches: for each, an input file `work/djng/slipcheck/in/cNNN.txt` and an output file `work/djng/slipcheck/out/cNNN.json` (second round: `in2/eNNN.txt` and `out2/eNNN.json`). For each batch: read the input file with the Read tool, open each item's image with the Read tool, decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "print", "reads", "note"}]}`, one per item, `key` copied exactly; `reads` and `note` only where needed. When all batches are done, reply with one line per batch: items; old / new / neither / not found.
