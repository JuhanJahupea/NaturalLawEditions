# The 1672 wording at places Pufendorf changed: De jure naturae et gentium, Lund 1672 against Amsterdam 1688

Pufendorf revised his book for the second edition (Frankfurt 1684). The Amsterdam print of 1688 reprints that text. A machine compared the 1688 text with the OCR of the first edition, Lund 1672, and found places where 1672 seems to print words that 1688 does not have. The OCR of 1672 is poor, so many of these are only misreadings. You read the 1672 page images and say what 1672 prints.

The input file lists items. Each gives:

- ITEM: the key, the 1688 unit (book.chapter.§) and the kind of place: "reworded" (both prints have words there, and they seem to differ), "dropped" (1672 seems to have words that 1688 lacks), or "at an addition" (1688 adds the passage in ⟦ ⟧; 1672 may print other words in its place).
- IMAGE: a crop of the 1672 page (two crops at a page break) around the place. Open it with the Read tool.
- 1688: the 1688 text, with the stretch in ⟦ ⟧ where the prints may differ. A long stretch is shortened with [...].
- 1672 OCR: the machine reading of what 1672 has between the same words. It only helps you find the place.

For each item, find in the image the 1688 words just before ⟦ and just after ⟧. Then read what 1672 prints between them.

Verdicts:

- "same": 1672 has the same words as 1688. Differences of spelling (quoq; for quoque, æ for e, j for i), abbreviation, stops, capitals, italics or line breaks do not count. Most items are like this: the OCR misread the print.
- "different": 1672 has other words than 1688, or more words, or fewer.
- "not seen": the image does not show the place.

Write one JSON file, at the output path in your task. The two answers here are made-up examples:

```json
{"answers": [
 {"item": "V9998", "verdict": "same", "print1672": "suſtinuiſſem", "words1688": "", "note": ""},
 {"item": "V9999", "verdict": "different", "print1672": "homini", "words1688": "ei, quem creaturus erat,", "note": ""}
]}
```

- print1672: what 1672 prints between the two 1688 words, as printed: long ſ, æ, the q; abbreviation, & as printed. Copy it in full, however long, line by line as one string (join a word broken at a line end, without the hyphen). Mark italic with <i> and </i>. For "same", a few words are enough.
- words1688: for "different", the 1688 words that the 1672 words stand in place of, copied from the 1688 text (empty if 1688 has nothing there). For "at an addition", the words of 1688 that 1672 lacks or replaces, at the start or end of the ⟦ ⟧ stretch only, are enough.
- note: one short sentence where it helps (for example "1672 has this sentence later, in § 4", or "page break: the running head is not text"). Else "".

Rules:

- Report the print. Do not correct Pufendorf. A misprint stays as printed.
- Judge on the image, not on the OCR.
- Running heads, page numbers, catchwords and signatures are not text: leave them out.
- If you cannot read a word, write [?] for it.

Write only the output file. Reply with one line: the number of items, and how many are "different".
