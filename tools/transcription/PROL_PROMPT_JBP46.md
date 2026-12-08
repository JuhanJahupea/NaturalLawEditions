# The §§ of the Prolegomena in Grotius, *De iure belli ac pacis* (Amsterdam 1646; siglum JBP46)

The 1646 print does not number the paragraphs of its Prolegomena. Later editions divide them into numbered §§; the English translation of 1738 has 62. You find where each of the 62 §§ begins in the Latin of 1646.

Read the batch file named in your task. It holds:
- "latin": the transcribed pages of the Prolegomena (scans 15-26) and of the annotations on them (scans 27-32, kind "annotations"; ignore these). Each line is "<line number> <text>". Marker lines such as "<<P>>" count as lines. "ſ" is long s.
- "english": for each § n, the first words of the English § ("I. The Civil Law ...").

For each § n from 1 to 62, find the Latin sentence that the English § n begins with. Give the scan, the line number, and the first Latin words of the § exactly as they stand on that line: 2 to 6 words, copied character for character (long s, accents, punctuation, <i> tags included), all on that one line and occurring only once on it. A § often begins in the middle of a line. If the English § has no Latin counterpart, give "scan": null and say why in "note".

Write ONE file with the Write tool, at the output path named in your task:
{"batch": "<batch>", "starts": [{"n": 1, "scan": 15, "line": 6, "words": "IVs civile ſive", "note": ""}]}
Reply with ONE line: "<batch>: <n> §§ placed, <n> not found".
