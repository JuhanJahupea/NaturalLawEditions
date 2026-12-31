# The heads of the contents of Turnbull's *Principles of Moral and Christian Philosophy* (London 1740)

The contents of each volume of 1740 have heads over their parts: a part, an introduction, a chapter, a section, the conclusion. The edition's text is Broadie's (Liberty Fund 2005), who sets these heads in his own way ("CHAPTER I.", "PART I Introduction."). You read each head as 1740 prints it.

## Input

A JSON file with `items`. Each item has `key`, `image`, `crop`, `edition` and `next`.

- `image`: where `crop` is "lines", a crop of the 1740 page: the head and the first line after it. Where `crop` is "two pages", two whole pages side by side: find the head on them.
- `edition`: the head as the edition gives it. `next`: the first words after the head, which help you find it.
- `first_reading` (some items): what a first reader saw on a smaller crop. Check it; do not trust it.

## Task

Open the image with the Read tool. Find the head that stands just before `next`. Copy it exactly as 1740 prints it.

- Letters and stops as printed: "CHAP. I.", "SECT. II.", "PART I.". Spaced capitals ("C H A P.") written without the spaces between letters. Small capitals as capitals.
- Where the head has two lines (a part and its introduction), give both, joined by " | ": "PART I. | INTRODUCTION.".
- A rule (a line across the page) is not part of the head. Running heads ("The CONTENTS.") and catchwords at the foot of a page are not heads.
- If the head is not in the image, or a letter cannot be read, say so in `note`, and give what you can read with [?] for an unreadable letter.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"readings": [{"key": "h05", "head": "CHAP. V.", "note": ""}]}

- `head`: the head as 1740 prints it.
- `note`: short, or "".

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> items".
