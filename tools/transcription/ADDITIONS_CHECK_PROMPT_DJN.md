# Additions of 1684 in Pufendorf, De jure naturae et gentium: check against the first edition (Lund 1672)

Pufendorf enlarged his book in the second edition (Frankfurt 1684). The Amsterdam print of 1688 reprints that text. A machine compared the 1688 text with the OCR of the first edition, Lund 1672, and found passages that 1672 seems to lack. The OCR of 1672 is poor, so some may be misreadings. You check them on the 1672 page images.

The input file lists items. Each gives:
- IMAGE: a crop of the 1672 page (or of two pages, at a page end) around the place. Read it with the Read tool. For a whole § that 1688 has and the machine did not find in 1672, two whole pages of 1672 where the § would stand: say whether 1672 has it, or its matter, on these pages (verdict "right" if not, "not added" if it has it, "not seen" if the pages cannot tell).
- 1688 TEXT: the words before, the passage in [[ ]], the words after. A long passage is shortened with [...].
- 1672 OCR: the machine reading of the place, with [[ ]] round what it has between the same words.

For each item, find in the image the words of 1672 that match the 1688 words just before [[ and just after ]]. Then say what 1672 prints between them.

Write a JSON file (the output path in your task):

{"answers": [
 {"item": "A01", "verdict": "...", "starts": "", "ends": "", "print1672": "...", "note": ""}
]}

- verdict:
  - "right": 1672 goes straight from the words before [[ to the words after ]]; the passage is not there.
  - "shift": the passage is added, but its edges are wrong. Give in starts the first words of 1688 that 1672 lacks, and in ends the last such words (copied from the 1688 TEXT).
  - "not added": 1672 prints the passage (the OCR misread it), or most of it.
  - "not seen": the image does not show the place (give a note).
- print1672: the 1672 words at the place as you read them in the image, 5 to 15 words (with the old spelling).
- note: one short sentence where needed, else "".

Small differences of spelling, stops or word order do not count. Judge on the image, not on the OCR. Keep it short. Write only the output file.
