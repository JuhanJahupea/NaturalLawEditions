# Filmer, political tracts (London 1679)

A source text for the collection: Sir Robert Filmer's political tracts other than Patriarcha, as the collected volume of 1679 prints them. Locke, Sidney and Tyrrell quote and answer these tracts beside Patriarcha (edition `filmer-patriarcha-1680`). Built by `tools/transcription/fil_tracts.py`.

| File | What it is |
|---|---|
| `FT79.json` | `nle-transcription/1`: one record per printed page of the 1679 volume (374 pages), with the pages of the 1684 collection on which the same words stand. |
| `fills.json` | The letters and words that the keyers of 1679 could not read, filled from the keyed text of the 1684 collection (571 tokens). |

## The volume

*The Free-holders Grand Inquest, touching our Sovereign Lord the King and his Parliament. To which are added Observations upon Forms of Government. Together with Directions for Obedience to Governours in dangerous and doubtful Times. By the learned Sir Robert Filmer Knight.* London, 1679 (Wing F914). Its parts, with the page sequences of the print and the record ids:

| Record ids | Pages of 1679 | Tract (first printed 1648–1653) | Pages of 1684 |
|---|---|---|---|
| F.u1–F.u15, F.1–F.88 | 15 unnumbered, 1–88 | The Free-holders Grand Inquest, with the author's preface, the argument, the writs, and "Of Privilege of Parliament" | 1–88 |
| O.u1–O.u12, O.1–O.64 | 12 unnumbered, 1–64 | Observations upon Aristotles Politiques, touching Forms of Government, with its preface | 89–151 |
| O.65–O.76 | 65–76 | Directions for Obedience to Government in Dangerous or Doubtful Times | 152–163 |
| H.u1–H.u8, H.1–H.72 | 8 unnumbered, 1–72 | Observations concerning the Original of Government: on Hobbes's Leviathan (H.1–16), on Milton against Salmasius (H.17–32), on Grotius De jure belli ac pacis (H.33–72), with the preface | 165–236 |
| A.u1–A.u6, A.257–A.312 | 6 unnumbered, 257–312 | The Anarchy of a Limited or Mixed Monarchy (on Philip Hunton), with its preface | 237–292 |
| A.u7–A.u13, A.313–A.346 | 7 unnumbered, 313–346 | An Advertisement to the Jury-men of England touching Witches, and A Difference between an English and Hebrew Witch | 313–346 |

The page numbers of 1679 are as printed: the Free-holders numbers pp. 36–39 and 54–57 twice in the film's sequence only because the film photographs those leaves twice (the second photographs are left out); the tract on witches prints 320 for 319 and 220 for 320. Tyrrell (1681) cites these pages. Locke (1690) cites the pages of the 1684 collection ("O. 155", "O. 211"), which this text gives in `pages1684`.

Not in the 1679 volume and not here: *The Power of Kings* (1680; in the 1684 collection, pp. 293–309; keyed as EEBO-TCP A41311 and in A41307) and Patriarcha (the edition `filmer-patriarcha-1680`).

## Copies

- Keyed text: EEBO-TCP A41303 (Phase I, CC0), from github.com/textcreationpartnership/A41303, keyed from EEBO image set 104419, the Harvard Law School Library copy.
- Gaps: EEBO-TCP A41307 (CC0), *Observations concerning the Original and Various Forms of Government* (London, 1696; Wing F920), keyed from the University of Illinois copy (image set 93433). Its pages are those of the 1684 collection, *The Free-holders Grand Inquest ... with Observations upon Forms of Government* (London, 1684, "the fourth impression"), whose film is archive.org `bim_early-english-books-1641-1700_the-free-holders-grand-_filmer-sir-robert_1684` (`scans1684`).
- Page images: archive.org `bim_early-english-books-1641-1700_the-free-holders-grand-i_filmer-sir-robert_1679`, an EEBO film of the 1679 volume (`scan`, `url`). Each page of the keyed text is placed on a leaf by the word pairs it shares with the leaf's OCR, in order; 9 pages with too few words (title pages, blank versos) are placed between their neighbours (`approx`).

## Method

- Reading text: the keyed text as keyed. Spelling, capitals and punctuation of 1679; italics as `<i>`; line-end hyphens joined; paragraphs on lines; marginal notes in `margin`. TCP abbreviation marks expanded as the keyers expand them. Greek, which the keyers left out, stands as "〈in non-Latin alphabet〉" (30 places; the 1684 keying leaves it out too).
- Gaps: the keyers of 1679 could not read 591 places (most at the ends of lines, in the gutter of the film): 533 runs of one or more letters, 58 words. Each page of 1679 was found in the 1684 keying by shared runs of four words, and aligned with it word by word. A gap is filled where the 1684 word fits the letters keyed around it; the letters of 1679 are kept and only the missing letters (and a stop at the end of the word) are taken from 1684, in the spelling of 1684. 571 tokens are filled (`fills.json`: the page, the token as keyed with • for the lost letters, the 1684 word, the token as it now stands). 22 places stay marked • in the text: 8 where the alignment does not reach, 10 where the 1684 word does not fit the keyed letters (some are misreadings of the keyers, as "Ia•" for "Law"), 2 others. The fills were not checked on the page images.
- `pages1684`: the 1684 pages on which the words of the 1679 page stand, from the same alignment. The Free-holders keeps its pagination in 1684.

## Limits

- The text is not collated with the page images. The keyed text is Phase I EEBO-TCP, proofread by the TCP by sample.
- The 1684 spelling of filled letters may differ from 1679 ("Virtue" against "Vertue").
