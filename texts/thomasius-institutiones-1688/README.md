# Thomasius, *Institutiones jurisprudentiae divinae* (Frankfurt and Leipzig 1688)

Page transcription of the first edition, made for the edition `thomasius-institutiones-1688`.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `THO88.json` | 977 (1, 3–249, 251–597, 599–980) | Bayerische Staatsbibliothek, Ph.u. 503#Beibd.2, MDZ bsb10047156 | the general title, the dedication to von Rhez, the Dissertatio prooemialis, Liber I, the title and dedication of Liber II, Liber II, the title and dedication of Liber III, Liber III |

Scan numbers are the MDZ canvases. Scans: 1 title; 3–4 dedication to Johann Friedrich von Rhez; 5–98 "Dissertatio prooemialis ad auditores" (pp. 1–94; its last § lists misprints); 99–248 Liber I (pp. 3–152); 249 title of Liber II (motto from Lactantius); 251–252 dedication to Johann Friedrich Bachoff von Echt; 253–596 Liber II (pp. 1–344); 597 title of Liber III (motto from Lactantius, *De origine erroris* c. 5); 599–600 dedication to August Heiland; 601–980 Liber III (380 pages, numbered 1–378). Not transcribed: the blank versos 2, 250 and 598, and scans 981–982.

## Method

- The images: MDZ IIIF, 1300 pixels wide (`tools/transcription/mdz_img.py`). Colour; show-through on many pages.
- The check copy: Bayerische Staatsbibliothek, 999/Jur.202(1/3), three volumes, MDZ bsb11100262, bsb11100263 and bsb11100264 (siglum THO88J). Same setting. `tools/transcription/map_tho88j.py` maps each base page to a check-copy image by the words their MDZ OCR shares: 973 pages mapped. Without a match: scan 1 (the check copy has no general title), 94–95 (it lacks Dissertatio pp. 90–91), 249 (it lacks the title of Liber II).
- First reading: Claude Sonnet subagents read each page image by `tools/transcription/TRANSCRIBE_PROMPT_THO88.md`, in 81 batches of about 12 scans. Diplomatic: long s as ſ, "qv" as printed, line breaks and line-end hyphens kept, italics marked, Greek in its script, the German quotations of the Dissertatio (Fraktur) in plain letters with ſ. Markers: `<<TITULUS>>`, `<<DEDICATIO>>`, `<<DISSERTATIO>>`, `<<LIBER n>>`, `<<CAP n>>`, `<<§ n>>` (the number as printed), `<<P>>`, `<<FINIS>>`.
- `tools/transcription/fix_tho88.py`, run after the first readers: the catchword set again as the last line of the body (301 pages); a § printed at the foot of a page or in mid-line moved to its own marker (6); soft hyphens and Cyrillic look-alike letters (2); a § marker left at the foot of a page (1).
- Second reading (`tools/transcription/CHECK_PROMPT_THO88.md`): Claude Opus read every page again, against the base image and the check-copy image, in 82 batches of 12. Letters the base copy hides (gutter, stains, show-through) are supplied from the check copy. 2,500 corrections: punctuation 881, long s 365, words 302, accents 268, italics 252, supplied 146, "qv" 131, line-end hyphens 33, Greek 9, markers 2, other 111. Applied by `tools/transcription/apply_check_car24.py` (`--vol THO88`); 4 more by hand, where a reader's "old" text did not match the line (scans 137, 277, 330, 797).
- Marks of doubt left: 4, on scans 49, 348, 542 and 789. A third reading (Claude Opus, 2026-12-28; `tools/transcription/tho_doubts.py`) compared both 1688 copies and the Halle printing of 1702 (archive.org 11224615bsb): both 1688 copies show the same broken or faint sort at each place, so the marks stay. 1702 reads "adduceret", "declarandi", "Heres" and "privigni"; each page's `notes_scan` names it.
- Checks (`tools/transcription/qc_tho88.py`): every scan has a file; printed pages in sequence; the §§ of the Dissertatio and of each chapter in order; catchwords against the next page's first word. Words of four letters or more that neither MDZ OCR has: 1.2% (1,051 of 90,456), most on the German pages of the Dissertatio (scans 77–94), where the OCR of the Fraktur fails.

## The print

- Page numbers misprinted, kept as printed: scan 25 "2" (for 21, the 1 lost at the edge), 538 "186" (for 286), 815 "115" (for 215); "336" on scans 936 and 937 and "351" on 952 and 953.
- § numbers misprinted: II.1.151 printed "§. 51" (scan 286); III.2.230 printed "§. 203" (scan 702). The edition numbers the §§ in sequence and lists both.
- A broken § read as "ſ." or "S." on scans 261 (II.1.33 and 36), 353 (II.6.44) and 791 (III.3.223).
- 15 catchwords differ from the first word of the next page; the images confirm the next page as transcribed (scan 283 "cepta" before "pta", 419 "capite" before "pite", 559 "peter" before "prete", and others).
- "Deus" set in small capitals inside italic passages (scan 852 "DEUM"): the readers wrote such words both as "DEUM" and as "Deum", in or out of the italics.
