# One letter in De Lolme's *Constitution of England* (London 1781 and 1784)

A footnote of De Lolme's *Constitution of England* (Book II, chapter XX) says that the Earl of Carlisle "solicited to be at the head of the solemn Commission that ...ailed for the purpose we mention". The word is "sailed" or "failed": the sense allows both. Only the letter on the page decides.

In the print of the time, long s (ſ) and f look alike. Long s has a nub or a short stroke on the left of the stem only. The f has a crossbar that runs through the stem to the right as well. Compare the first letter of the word with the f of "for", "of" or "Earl of" and with the long s of "solemn", "solicited", "Commission" in the same lines.

## Input

A JSON file with `items`. Each item has `key`, `copy` (the copy of the print) and `image`: a crop of the lines and the word itself, four times larger, under red labels. The copies: three copies of the 1784 edition (New York, Bodleian, a microfilm) and the 1781 edition (a microfilm).

## Task

Open each image with the Read tool. Look at the first letter of the word after "Commission that". Decide whether it is long s or f.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "sailed_N84", "letter": "long s", "word": "sailed", "sure": "yes", "note": "the crossbar does not cross the stem"}]}

- `letter`: "long s", "f" or "unsure".
- `word`: the word as you read it, with s for long s.
- `sure`: "yes" or "no".
- `note`: what in the image decides, briefly.

Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items, <n> long s, <n> f, <n> unsure".
