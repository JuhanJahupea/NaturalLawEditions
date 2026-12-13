# Letters lost on the film: supply pass for Carmichael's Pufendorf (Edinburgh 1724; siglum CAR24)

The pages of your list were transcribed and read twice, but the second reading could not see the Basel reprint. Your task is the letters and words the 1724 film does not show. Read `/home/user/NaturalLawEditions/tools/transcription/CHECK_PROMPT_CAR24.md` first: its log format, its zones, its line numbering and its brace rule are yours. Write your log to `/home/user/NaturalLawEditions/work/tr/CAR24_supply/<batch>.json` (not CAR24_check).

For each scan in your list:
1. Read the two images of the 1724 page (`/home/user/NaturalLawEditions/work/scans/img/CAR24h/p<NNNN>a.jpg` and `b.jpg`), then the Basel page or pages your list gives (`/home/user/NaturalLawEditions/work/scans/img/CAR39/p<MMMM>.jpg`; colour, clean, another setting), then the file `/home/user/NaturalLawEditions/work/tr/CAR24/s<NNNN>.json`.
2. Find every place where the file has a mark of doubt: `[?]`, `[...]`, `[word?]`, or letters in square brackets.
3. Find every line whose first or last letters fall in the gutter, under a blot or off the cut edge of the 1724 page. The first reader often completed such letters from context without marking them; some guesses are wrong ("adeò" where Basel has "ideò").
4. For each of these, find the same words on the Basel page. Write the letters the 1724 film does not show inside braces, as Basel spells them: "{con}ſenſum", "{qui} poſſent", "{id}eò". Letters the 1724 film shows stay outside the braces, as the 1724 print has them. Remove the square brackets you resolve. Where Basel does not have the passage either (Basel omits or rewords it), keep the mark of doubt.
5. Correct anything else you see wrong on the way (kind as in the check prompt), but do not reread the whole page.

Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (supplied <n>, word <n>, other <n>); unresolved: <scans and words, or none>".
