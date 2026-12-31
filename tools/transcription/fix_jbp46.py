# fix_jbp46.py [--write]: corrections to the page files of Grotius, De iure belli ac pacis (Amsterdam: Blaeu 1646; work/tr/JBP46),
# made after the second reading (apply_check_jbp46.py). Without --write it lists them. A correction already made is skipped.
#  1. Rules, applied to every page:
#     - Greek is set upright: the readers' <i> around Greek words is taken off (an italic span that holds Greek and Latin keeps
#       its Latin in italics).
#     - A space before a comma is taken out (the rules: "Do not keep an irregular space before a comma").
#     - On pages without a second reading, an italic word with ſ whose form with f is the book's usual form ("ſidei" for
#       "fidei"): the italic f and ſ look alike in the reduced images.
#     - A Cyrillic letter typed for its Latin look-alike (с, і) is set as the Latin letter.
#     - A numeral in small capitals read in mixed case ("vII", "xxIII"), or in lower case after lib., libro, c., cap., l., tit.
#       ("libro xxi"), is set in capitals, as the rules ask (the second readers found these numerals in small capitals).
#     - "sſ" inside a word is a reader's slip for "ſſ" (posſe, eſſe, iſſ...): the print sets ſſ.
#     - An annotation whose lemma has no <<NOTA>> line before it gets one: a line of the annotations that opens with a lemma
#       ("<i>words</i>]"), where the line before ends a sentence or another note, starts a new note.
#     - A catchword the reader wrote twice, as the last line of the body and as catch, is taken out of the body.
#     - A § the print numbers but the reader did not mark (a text line opening "IV. ") gets its <<§ n>> line, where the chapter
#       lacks § n and exactly one line of the chapter opens with that numeral.
#     - The paragraph starts of the dedication and the Prolegomena (work/tr/JBP46_para, PARA_PROMPT_JBP46.md) get <<P>> lines.
#     Margin notes keep their place: their line numbers move with the lines inserted or taken out above them.
#  2. FIXES: single corrections, each with its reason (from 2026-12-30 also the words the changes collation found misread,
#     tools/transcription/jbp_1631.py).
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
import qc_jbp46
write = '--write' in sys.argv
G = 'Ͱ-Ͽἀ-῿'
FIXES = [
    # (scan, field, old, new, reason)
    (436, 'body', 'cI\u0186 I\u0186 ', 'cI\u2183 I\u2183 ', 'the reversed C of "cIↄ Iↄ" (1583) typed as an open O'),
    (52, 'body', 'ſtura divinæ', 'ctura divinæ', '"conje-/ctura": the catchword of p. 19 (scan 51) reads "ctura"'),
    (456, 'body', 'ſ[?]r juſtitia', 'ſæ juſtitia', '"de cau-/ſæ juſtitia": the catchword of p. 412 (scan 455) reads "ſæ ju-"'),
    (510, 'body', '<i>bil horum', '<i>hil horum', '"ni-/hil horum": the catchword of p. 456 (scan 509) reads "hil horum"'),
    (36, 'body', '[Hebrew] quorum', 'חקים quorum', 'the Hebrew word as the catchword of p. 3 (scan 35) gives it'),
    (274, 'page', '24[?]', '240', 'the last digit is not inked; p. 240 stands between pp. 239 and 241'),
    (299, 'body', 'habeat•,', 'habeat,', 'a stray dot in the scan, not in the print'),
    (27, 'body', 'ſolantur pietatis', 'ſolantur pietatis</i>', 'the italic of the Philo passage, open from line 43, closed at the foot of the page'),
    (217, 'body', '<i>nullos\n<i>enim', '<i>nullos</i>\n<i>enim', 'an italic line left open'),
    (210, 'body', 'ctum, "Απασι', 'ctum, Ἅπασι', 'the rough breathing of Ἅπασι (Euripides, Andromache 418) typed as a quotation mark'),
    (210, 'body', '\n"Απασι δ', '\nἍπασι δ', 'the same word in the emended line'),
    (115, 'body', 'vata curentur. Xenophon', '<i>vata curentur.</i> Xenophon', 'the italic of "pri-/vata curentur" (p. 82) runs over the page'),
    (676, 'body', '<<§ 7>>\nVII.', '<<§ 6>>\nVII.', 'III.23: the text numbers § VI as "VII." (the summary has VI)'),
    (676, 'body', '<<§ 8>>\nVIII.', '<<§ 7>>\nVIII.', 'III.23: the text numbers § VII as "VIII." (the summary has VII)'),
    (676, 'body', '<<§ 9>>\nIX.', '<<§ 8>>\nIX.', 'III.23: the text numbers § VIII as "IX." (the summary has VIII)'),
    (676, 'body', '<<§ 10>>\nX.', '<<§ 9>>\nX.', 'III.23: the text numbers § IX as "X." (the summary has IX)'),
    (676, 'body', '<<§ 11>>\nXI.', '<<§ 10>>\nXI.', 'III.23: the text numbers § X as "XI." (the summary has X)'),
    (676, 'body', '<<§ 12>>\nXII.', '<<§ 11>>\nXII.', 'III.23: the text numbers § XI as "XII." (the summary has XI)'),
    # 2026-12-30 (version 1.5): words of the transcription that the print does not have, found where the readers of the changes
    # layer (job 20 of CHANGES_LAYERS, tools/transcription/jbp_1631.py) copied the 1646 print beside 1631 and 1632 on crops of the
    # scans (keys of work/jbp_changes/read: r and f Claude Sonnet, k Claude Opus; Claude Opus checked the r places in its second
    # round, and the builder, Claude Opus, the others on the scan). Misprints of the print stay (two the transcription had put right are put back: Ar, millla); turned letters (qnisque) and
    # italic æ that cannot be told from a stay as transcribed. Also three soft hyphens of the transcription.
    (17, 'body', "volu t", "voluit", "the print reads \"voluit\": the stem of the i is not inked (read on the scan by Claude Opus)"),
    (18, 'body', "dumtaxat", "duntaxat", "the print reads \"duntaxat\" (Prol.20, r0006; Claude Sonnet, checked by Claude Opus)"),
    (34, 'body', "ſic re-", "ſic rei-", "the print reads \"reipublicæ\" (I.1.6, r0020; Claude Sonnet, checked by Claude Opus)"),
    (36, 'body', "jus naturæ non", "jus naturael non", "the print reads \"naturael\", a misprint for naturale (r0021; Claude Sonnet, checked by Claude Opus)"),
    (49, 'body', "mandato", "mandatu", "the print reads \"mandatu\" (I.2.2, r0026; Claude Sonnet, checked by Claude Opus)"),
    (54, 'body', "ſecundum quam", "ſecundam quæ", "the print reads \"secundam quæ\" (I.2.6, r0036; Claude Sonnet, checked by Claude Opus)"),
    (61, 'body', "ſupplicîis afficit", "ſuppliciis affecit", "the print reads \"suppliciis affecit\" (I.2.8, r0047; Claude Sonnet, checked by Claude Opus)"),
    (64, 'body', "circumſpici poſſint", "circumſpici poſſunt", "the print reads \"possunt\" (I.2.9, r0053; Claude Sonnet, checked by Claude Opus)"),
    (67, 'body', "pender", "pendet", "the print reads \"pendet\" (I.2.9, r0057; Claude Sonnet, checked by Claude Opus)"),
    (82, 'body', "contumaciam", "contumacium", "the print reads \"contumacium\" (I.3.5, r0071; Claude Sonnet, checked by Claude Opus)"),
    (91, 'body', "poſſint", "poſſunt", "the print reads \"possunt\" (I.3.11, r0086; Claude Sonnet, checked by Claude Opus)"),
    (93, 'body', "definire", "deſinere", "the print reads \"desinere\" (I.3.16, r0088; Claude Sonnet, checked by Claude Opus)"),
    (94, 'body', "definiet", "deſinet", "the print reads \"desinet\" (I.3.16, r0089; Claude Sonnet, checked by Claude Opus)"),
    (95, 'body', "imperatum", "impetratum", "the print reads \"impetratum\" (I.3.18, r0092; Claude Sonnet, checked by Claude Opus)"),
    (95, 'body', "magiſtratum", "magiſtratus", "the print reads \"magistratus\" (I.3.18, r0093; Claude Sonnet, checked by Claude Opus)"),
    (97, 'body', "eſſet, cum rex", "eſſet, eum rex", "the print reads \"esset, eum rex\" (I.3.20, f0019; Claude Sonnet, checked on the scan by Claude Opus)"),
    (97, 'body', "perve­ctus", "pervectus", "a soft hyphen of the transcription; the print reads \"pervectus\""),
    (99, 'body', "Et ſunt apud", "Et fiunt apud", "the print reads \"Et fiunt apud\" (I.3.21, r0097; Claude Sonnet, checked by Claude Opus)"),
    (116, 'body', "exerceant", "exercent", "the print reads \"exercent\" (I.4.5, f0022; Claude Sonnet, checked on the scan by Claude Opus)"),
    (116, 'body', "alter nec", "aliter nec", "the print reads \"aliter nec\" (I.4.5, r0113; Claude Sonnet, checked by Claude Opus)"),
    (119, 'body', "compercerat", "compererat", "the print reads \"compererat\" (I.4.7, r0118; Claude Sonnet, checked by Claude Opus)"),
    (120, 'body', "injuriis", "injurius", "the print reads \"injurius\" (I.4.7, r0121; Claude Sonnet, checked by Claude Opus)"),
    (122, 'body', "juſſis", "juſtis", "the print reads \"justis\" (I.4.8, r0129; Claude Sonnet, checked by Claude Opus)"),
    (125, 'body', "ſuis civibus", "tuis civibus", "the print reads \"tuis civibus\" (I.4.19, r0135; Claude Sonnet, checked by Claude Opus)"),
    (134, 'body', "Iuſ-</i>\n<i>ſiſſimos", "Iu-</i>\n<i>ſtiſſimos", "the print reads \"Iustissimos\" (II.1.2, r0145; Claude Sonnet, checked by Claude Opus)"),
    (134, 'body', "arma abſtinebant", "armis abſtinebant", "the print reads \"armis abstinebant\" (II.1.2, r0145; Claude Sonnet, checked by Claude Opus)"),
    (135, 'body', "pugna hæc", "pugnæ hæc", "the print reads \"pugnæ hæc\" (II.1.5, r0148; Claude Sonnet, checked by Claude Opus)"),
    (136, 'body', "tamen cum facere", "tamen eum facere", "the print reads \"tamen eum facere\" (II.1.8, r0149; Claude Sonnet, checked by Claude Opus)"),
    (136, 'body', "ſalui­ſque", "ſaluſque", "the print reads \"salusque\" (II.1.8, r0150; Claude Sonnet, checked by Claude Opus)"),
    (136, 'body', "af-</i>\n<i>fiſi", "af-</i>\n<i>fici", "the print reads \"affici\" (II.1.9, r0152; Claude Sonnet, checked by Claude Opus)"),
    (137, 'body', "inæqualia ſint", "inæqualia ſunt", "the print reads \"inæqualia sunt\" (II.1.10, r0153; Claude Sonnet, checked by Claude Opus)"),
    (137, 'body', "lædi­tur", "læditur", "a soft hyphen of the transcription; the print reads \"læditur\""),
    (154, 'body', "Atheniẽſes", "Athenienſes", "the print reads \"Athenienses\" (II.2.15, r0171; Claude Sonnet, checked by Claude Opus)"),
    (163, 'body', "eſſe ſoler", "eſſe ſolet", "the print reads \"solet\" (II.3.12, r0177; Claude Sonnet, checked by Claude Opus)"),
    (166, 'body', "acceſſeret", "accederet", "the print reads \"accederet\" (II.3.18, r0182; Claude Sonnet, checked by Claude Opus)"),
    (174, 'body', "eſt, cum virum", "eſt, eum virum", "the print reads \"est, eum virum\" (II.4.8, r0188; Claude Sonnet, checked by Claude Opus)"),
    (187, 'body', "arceatur", "arcetur", "the print reads \"arcetur\" (II.5.14, r0204; Claude Sonnet, checked by Claude Opus)"),
    (191, 'body', "intereſſit", "interſit", "the print reads \"intersit\" (II.5.24, r0217; Claude Sonnet, checked by Claude Opus)"),
    (211, 'body', "liberos natura ſimul", "liberos naturæ ſimul", "the print reads \"liberos naturæ simul\" (II.7.5, r0232; Claude Sonnet, checked by Claude Opus)"),
    (220, 'body', "Ariſcam", "Arſicam", "the print reads \"Arsicam\" (II.7.28, r0243; Claude Sonnet, checked by Claude Opus)"),
    (231, 'body', "theſaurorum", "theſaurum", "the print reads \"thesaurum\" (II.8.7, r0247; Claude Sonnet, checked by Claude Opus)"),
    (232, 'body', "nimime", "minime", "the print reads \"minime\" (II.8.8, r0249; Claude Sonnet, checked by Claude Opus)"),
    (240, 'body', "cohæreret", "cohæret", "the print reads \"cohæret\" (II.9.3, r0255; Claude Sonnet, checked by Claude Opus)"),
    (240, 'body', "milla", "millia", "the print reads \"millia\" (II.9.3, r0255; read on the scan by Claude Opus)"),
    (240, 'body', "dederint", "dederunt", "the print reads \"dederunt\" (II.9.4, r0258; Claude Sonnet, checked by Claude Opus)"),
    (241, 'body', "ſive ſingulis", "ſive ſinguli", "the print reads \"sive singuli\" (II.9.6, r0259; Claude Sonnet, checked by Claude Opus)"),
    (249, 'body', "teneris", "tenearis", "the print reads \"tenearis\" (II.10.2, r0264; Claude Sonnet, checked by Claude Opus)"),
    (258, 'body', "veniet", "venient", "the print reads \"venient\" (II.11.10, r0279; Claude Sonnet, checked by Claude Opus)"),
    (260, 'body', "privatim intereſt", "privatim interſit", "the print reads \"privatim intersit\" (II.11.18, r0282; Claude Sonnet, checked by Claude Opus)"),
    (266, 'body', "recipit", "recepit", "the print reads \"recepit\" (II.12.13, r0287; Claude Sonnet, checked by Claude Opus)"),
    (270, 'body', "aut pecunia", "aut cum pecunia", "the print reads \"aut cum pecunia\" (II.12.24, r0295; Claude Sonnet, checked by Claude Opus)"),
    (276, 'body', "evites", "evitet", "the print reads \"evitet\" (II.13.1, r0299; Claude Sonnet, checked by Claude Opus)"),
    (280, 'body', "præſider", "præſidet", "the print reads \"præsidet\" (II.13.11, f0050; Claude Sonnet, checked on the scan by Claude Opus)"),
    (282, 'body', "quovis", "quoſvis", "the print reads \"quosvis\" (II.13.15, r0309; Claude Sonnet, checked by Claude Opus)"),
    (282, 'body', "traditum, cum qui", "traditum, eum qui", "the print reads \"traditum, eum qui\" (II.13.15, r0311; Claude Sonnet, checked by Claude Opus)"),
    (282, 'body', "cuiquam", "cuipiam", "the print reads \"cuipiam\" (II.13.16, r0312; Claude Sonnet, checked by Claude Opus)"),
    (283, 'body', "exerceantur", "exercentur", "the print reads \"exercentur\" (II.13.20, r0315; Claude Sonnet, checked by Claude Opus)"),
    (290, 'body', "intereſſit", "interſit", "the print reads \"intersit\" (II.14.1, r0319; Claude Sonnet, checked by Claude Opus)"),
    (293, 'body', "quavis", "quævis", "the print reads \"quævis\" (II.14.12, r0323; Claude Sonnet, checked by Claude Opus)"),
    (298, 'body', "veniant", "veniunt", "the print reads \"veniunt\" (II.15.5, r0333; Claude Sonnet, checked by Claude Opus)"),
    (302, 'body', "animos", "animus", "the print reads \"animus\" (II.15.9, r0341; Claude Sonnet, checked by Claude Opus)"),
    (304, 'body', "mimi-</i>\n<i>corum", "inimi-</i>\n<i>corum", "the print reads \"inimicorum\" (II.15.11, r0344; Claude Sonnet, checked by Claude Opus)"),
    (304, 'body', "mitti poſſint", "mitti poſſunt", "the print reads \"possunt\" (II.15.13, r0345; Claude Sonnet, checked by Claude Opus)"),
    (306, 'body', "maner", "manet", "the print reads \"manet\" (II.15.17, r0350; Claude Sonnet, checked by Claude Opus)"),
    (314, 'body', "ſuſceptus", "ſuſcepturus", "the print reads \"suscepturus\" (II.16.16, r0357; Claude Sonnet, checked by Claude Opus)"),
    (315, 'body', "impetratur", "impetatur", "the print reads \"impetatur\" (II.16.18, r0360; Claude Sonnet, checked by Claude Opus)"),
    (317, 'body', "effi-\nciter", "effi-\ncaciter", "the print reads \"efficaciter\" (II.16.22, r0364; Claude Sonnet, checked by Claude Opus)"),
    (318, 'body', "diſtrahabatur", "diſtrahatur", "the print reads \"distrahatur\" (II.16.26, r0367; Claude Sonnet, checked by Claude Opus)"),
    (318, 'body', "perſona juſtiore", "perſonæ juſtiore", "the print reads \"personæ justiore\" (II.16.26, r0367; Claude Sonnet, checked by Claude Opus)"),
    (327, 'body', "reſponder", "reſpondet", "the print reads \"respondet\" (II.17.22, r0377; Claude Sonnet, checked by Claude Opus)"),
    (330, 'body', "quo-\nſque", "quo-\nuſque", "the print reads \"quousque\" (II.18.4, r0380; Claude Sonnet, checked by Claude Opus)"),
    (331, 'body', "intenter", "intentet", "the print reads \"intentet\" (II.18.4, r0382; Claude Sonnet, checked by Claude Opus)"),
    (331, 'body', "reſponder", "reſpondet", "the print reads \"respondet\" (II.18.4, r0383; Claude Sonnet, checked by Claude Opus)"),
    (333, 'body', "pender", "pendet", "the print reads \"pendet\" (II.18.8, r0387; Claude Sonnet, checked by Claude Opus)"),
    (341, 'body', "occidiſſe", "cecidiſſe", "the print reads \"cecidisse\" (II.19.3, r0397; Claude Sonnet, checked by Claude Opus)"),
    (342, 'body', "ſepultura", "ſepulturæ", "the print reads \"sepulturæ\" (II.19.4, r0402; Claude Sonnet, checked by Claude Opus)"),
    (358, 'body', "præcipienda", "præcipiendæ", "the print reads \"præcipiendæ\" (II.20.10, r0415; Claude Sonnet, checked by Claude Opus)"),
    (358, 'body', "tam plena atque perfecta", "tam plenæ atque perfectæ", "the print reads \"tam plenæ atque perfectæ\" (II.20.10, r0415; Claude Sonnet, checked by Claude Opus)"),
    (359, 'body', "Chriſti præcepto", "Chriſtus præcepto", "the print reads \"Christus præcepto\" (II.20.10, r0418; Claude Sonnet, checked by Claude Opus)"),
    (359, 'body', "juſto licet", "juſto licebit", "the print reads \"justo licebit\" (II.20.10, r0419; Claude Sonnet, checked by Claude Opus)"),
    (361, 'body', "impendendæ", "imponendæ", "the print reads \"imponendæ\" (II.20.13, r0421; Claude Sonnet, checked by Claude Opus)"),
    (362, 'body', "reperierint", "repererint", "the print reads \"repererint\" (II.20.14, r0423; Claude Sonnet, checked by Claude Opus)"),
    (368, 'body', "doleas", "doleat", "the print reads \"doleat\" (II.20.31, r0431; Claude Sonnet, checked by Claude Opus)"),
    (373, 'body', "difficiliores", "difficiliorem", "the print reads \"difficiliorem\" (II.20.43, r0442; Claude Sonnet, checked by Claude Opus)"),
    (374, 'body', "cauſa mortalibus", "cauſæ mortalibus", "the print reads \"causæ mortalibus\" (II.20.44, r0444; Claude Sonnet, checked by Claude Opus)"),
    (380, 'body', "idcirco", "iccirco", "the print reads \"iccirco\" (II.20.50, r0452; Claude Sonnet, checked by Claude Opus)"),
    (400, 'body', "quaſcumque", "qualiſcumque", "the print reads \"qualiscumque\" (II.21.1, f0065; Claude Sonnet, checked on the scan by Claude Opus)"),
    (400, 'body', "delinqui.", "delinquere.", "the print reads \"delinquere.\" (II.21.2, r0455; Claude Sonnet, checked by Claude Opus)"),
    (400, 'body', "Prorſus aliena", "Prorſus alienæ", "the print reads \"Prorsus alienæ\" (II.21.2, r0456; Claude Sonnet, checked by Claude Opus)"),
    (401, 'body', "paticbantur", "patiebantur", "the print reads \"patiebantur\" (II.21.2, r0460; Claude Sonnet, checked by Claude Opus)"),
    (411, 'body', "Bocco", "Boccho", "the print reads \"Boccho\" (II.21.4, r0462; Claude Sonnet, checked by Claude Opus)"),
    (414, 'body', "iſtos,</i>\n<i>aut primum", "iſtos,</i>\n<i>ut primum", "the print reads \"istos, ut primum\" (II.21.5, r0469; Claude Sonnet, checked by Claude Opus)"),
    (429, 'body', "paſtorum", "pactorum", "the print reads \"pactorum\" (II.22.10, r0488; Claude Sonnet, checked by Claude Opus)"),
    (430, 'body', "Chriſtianiſimum", "Chriſtianiſmum", "the print reads \"Christianismum\" (II.22.14, r0490; Claude Sonnet, checked by Claude Opus)"),
    (431, 'body', "perculſor", "percuſſor", "the print reads \"percussor\" (II.22.14, f0070; Claude Sonnet, checked on the scan by Claude Opus)"),
    (437, 'body', "neqȝeat", "nequeat", "the print reads \"nequeat\" (II.23.2, r0494; Claude Sonnet, checked by Claude Opus)"),
    (455, 'body', "qui præfert", "quis præferat", "the print reads \"quis præferat\" (II.25.3, r0518; Claude Sonnet, checked by Claude Opus)"),
    (455, 'body', "letbum", "lethum", "the print reads \"lethum\" (II.25.3, r0522; Claude Sonnet, checked by Claude Opus)"),
    (455, 'body', "ponito", "poſito", "the print reads \"posito\" (II.25.3, r0523; Claude Sonnet, checked by Claude Opus)"),
    (463, 'body', "haber", "habet", "the print reads \"habet\" (II.26.4, r0529; Claude Sonnet, checked by Claude Opus)"),
    (463, 'body', "tantaque", "tantæque", "the print reads \"tantæque\" (II.26.4, r0530; Claude Sonnet, checked by Claude Opus)"),
    (463, 'body', "confidite cauſa", "confidite cauſæ", "the print reads \"confidite causæ\" (II.26.4, r0530; Claude Sonnet, checked by Claude Opus)"),
    (497, 'body', "Populus priſcorum", "Populis priſcorum", "the print reads \"Populis priscorum\" (III.2.2, r0556; Claude Sonnet, checked by Claude Opus)"),
    (506, 'body', "imperendi", "impetendi", "the print reads \"impetendi\" (III.3.10, r0571; Claude Sonnet, checked by Claude Opus)"),
    (511, 'body', "venient", "veniunt", "the print reads \"veniunt\" (III.4.4, f0080; Claude Sonnet, checked on the scan by Claude Opus)"),
    (511, 'body', "ſmatis", "ſinatis", "the print reads \"sinatis\" (III.4.5, r0576; Claude Sonnet, checked by Claude Opus)"),
    (518, 'body', "capientium</i>\n<i>ſunt", "capientium</i>\n<i>fiunt", "the print reads \"capientium fiunt\" (III.6.2, r0582; Claude Sonnet, checked on the scan by Claude Opus)"),
    (528, 'body', "perductæ", "perducta", "the print reads \"perducta\" (III.6.3, r0586; Claude Sonnet, checked by Claude Opus)"),
    (538, 'body', "cærimonias", "cæremonias", "the print reads \"cæremonias\" (III.5.2, f0082; Claude Sonnet, checked on the scan by Claude Opus)"),
    (542, 'body', "omnibus proſequens", "ominibus proſequens", "the print reads \"ominibus prosequens\" (III.6.1, r0581; Claude Sonnet, checked by Claude Opus)"),
    (553, 'body', "ſegnius ſunt", "ſegnius fuit", "the print reads \"segnius fuit\" (III.6.18, r0606; Claude Sonnet, checked by Claude Opus)"),
    (553, 'body', "conceſſi", "concedi", "the print reads \"concedi\" (III.6.19, r0607; Claude Sonnet, checked by Claude Opus)"),
    (554, 'body', "monerct", "moneret", "the print reads \"moneret\" (III.6.21, r0608; Claude Sonnet, checked by Claude Opus)"),
    (564, 'body', "ſoleat", "ſoleant", "the print reads \"soleant\" (III.7.6, f0086; Claude Sonnet, checked on the scan by Claude Opus)"),
    (572, 'body', "Et quod de civitate", "Ei quod de civitate", "the print reads \"Ei quod de civitate\" (III.9.9, r0628; Claude Sonnet, checked by Claude Opus)"),
    (573, 'body', "Ac lex Cornelia", "Ar lex Cornelia", "the print reads \"Ar lex Cornelia\", a misprint for At (III.9.10, r0631; Claude Sonnet, checked by Claude Opus, and on the scan by the builder, Claude Opus)"),
    (573, 'body', "At lex Cornelia", "Ar lex Cornelia", "the same: the entry above first gave the word meant, At"),
    (574, 'body', "ſua qua-</i>\n<i>que civitate", "ſua qua</i>\n<i>civitate", "the print reads \"sua qua\" (III.9.11, r0635; Claude Sonnet, checked by Claude Opus)"),
    (575, 'body', "habet, ſed", "habẽt, ſed", "the print reads \"habẽt, sed\" (III.9.14, k0040; Claude Opus)"),
    (580, 'body', "d'ſquiſitionem", "diſquiſitionem", "the print reads \"disquisitionem\" (III.10.2, r0650; Claude Sonnet, checked by Claude Opus)"),
    (585, 'body', "animi ſunt", "animi fiunt", "the print reads \"animi fiunt\" (III.11.4, r0659; Claude Sonnet, checked by Claude Opus)"),
    (588, 'body', "inmanes", "immanes", "the print reads \"immanes\" (III.11.6, r0663; Claude Sonnet, checked by Claude Opus)"),
    (588, 'body', "Catera", "Cætera", "the print reads \"Cætera\" (III.11.6, r0665; Claude Sonnet, checked by Claude Opus)"),
    (594, 'body', "ſtatuerer", "ſtatueret", "the print reads \"statueret\" (III.11.16, f0098; Claude Sonnet, checked on the scan by Claude Opus)"),
    (595, 'body', "ſævituram", "ſæviturum", "the print reads \"sæviturum\" (III.11.18, f0099; Claude Sonnet, checked on the scan by Claude Opus)"),
    (604, 'body', "beneficium ab", "beneficum ab", "the print reads \"beneficum ab\" (III.12.4, r0679; Claude Sonnet, checked by Claude Opus)"),
    (618, 'body', "eſtant", "erant", "the print reads \"erant\" (III.14.8, f0106; Claude Sonnet, checked on the scan by Claude Opus)"),
    (618, 'body', "captivus filium", "captivus filius", "the print reads \"captivus filius\" (III.14.6, r0689; Claude Sonnet, checked by Claude Opus)"),
    (618, 'body', "habiris", "habitis", "the print reads \"habitis\" (III.14.6, r0690; Claude Sonnet, checked by Claude Opus)"),
    (618, 'body', "ſervirus", "ſervitus", "the print reads \"servitus\" (III.14.6, r0692; Claude Sonnet, checked by Claude Opus)"),
    (618, 'body', "ſervirio", "ſervitio", "the print reads \"servitio\" (III.14.8, r0695; Claude Sonnet, checked by Claude Opus)"),
    (623, 'body', "cum ſuis eſt", "cum ſuis legibus eſt", "the print reads \"cum suis legibus est\" (III.15.4, r0699; Claude Sonnet, checked by Claude Opus)"),
    (628, 'body', "quoque modo", "quoquo modo", "the print reads \"quoquo modo\" (III.16.1, r0701; Claude Sonnet, checked by Claude Opus)"),
    (629, 'body', "qui hæc dignum", "qui hoc dignum", "the print reads \"qui hoc dignum\" (III.16.2, r0702; Claude Sonnet, checked by Claude Opus)"),
    (629, 'body', "co-\nlonia in", "co-\nloniæ in", "the print reads \"coloniæ in\" (III.16.4, r0703; Claude Sonnet, checked by Claude Opus)"),
    (629, 'body', "miſſa ſunt", "miſſæ ſunt", "the print reads \"missæ sunt\" (III.16.4, r0703; Claude Sonnet, checked by Claude Opus)"),
    (632, 'body', "quovis", "quoſvis", "the print reads \"quosvis\" (III.17.2, r0707; Claude Sonnet, checked by Claude Opus)"),
    (636, 'body', "lædatur", "læditur", "the print reads \"læditur\" (III.18.4, r0709; Claude Sonnet, checked by Claude Opus)"),
    (638, 'body', "jujurandum", "juſjurandum", "the print reads \"jusjurandum\" (III.19.1, r0712; Claude Sonnet, checked by Claude Opus)"),
    (639, 'body', "vitamrillis", "vitam illis", "the print reads \"vitam illis\" (III.19.2, r0713; Claude Sonnet, checked by Claude Opus)"),
    (641, 'body', "ejus intereſt", "ejus interſit", "the print reads \"intersit\" (III.19.9, r0716; Claude Sonnet, checked by Claude Opus)"),
    (642, 'body', "datarum", "daturum", "the print reads \"daturum\" (III.19.13, r0717; Claude Sonnet, checked by Claude Opus)"),
    (646, 'body', "probabilious", "probabilibus", "the print reads \"probabilibus\" (III.20.3, r0722; Claude Sonnet, checked by Claude Opus)"),
    (652, 'body', "ademta", "demta", "the print reads \"demta\" (III.20.31, r0734; Claude Sonnet, checked by Claude Opus)"),
    (652, 'body', "contraria ſæpe", "contrariæ ſæpe", "the print reads \"contrariæ sæpe\" (III.20.31, r0734; Claude Sonnet, checked by Claude Opus)"),
    (652, 'body', "exerceant", "exercent", "the print reads \"exercent\" (III.20.32, r0737; Claude Sonnet, checked by Claude Opus)"),
    (664, 'body', "in loitia", "indoitia", "the print reads \"indoitia\" (III.21.2, r0756; Claude Sonnet, checked by Claude Opus)"),
    (665, 'body', "prætericiſſe", "præteriiſſe", "the print reads \"præteriisse\" (III.21.4, f0119; Claude Sonnet, checked on the scan by Claude Opus)"),
    (671, 'body', "probabili-\ntet", "probabili-\nter", "the print reads \"probabiliter\" (III.22.3, r0761; Claude Sonnet, checked by Claude Opus)"),
    (672, 'body', "hiſque quæ", "hiſquæ", "the print reads \"hisquæ\" (III.22.6, r0763; Claude Sonnet, checked by Claude Opus)"),
    (240, 'body', "tot millia trahunt", "tot millla trahunt", "the print reads \"millla\", a misprint for millia (II.9.3, r0256; Claude Sonnet, checked by Claude Opus)"),
    (276, 'body', "\n<i>juraveris.</i>", "", "II.13.3, r0301: the catchword of p. 242 written as the last line of the text (Claude Sonnet, checked by Claude Opus)"),
    (276, 'catch', "", "juraveris.", "the catchword of p. 242, set as catch"),
]
def toroman(n):
    out = ''
    for v, r in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
def shift(p, at, d):
    """Body line `at` (1-based) was inserted (d=1) or taken out (d=-1): move the margin notes below it."""
    for m in p.get('margin', []):
        if (m.get('line') or 0) >= at + (1 if d < 0 else 0): m['line'] = m['line'] + d
def insert(p, i, line):
    L = p['body'].split('\n'); L.insert(i, line); p['body'] = '\n'.join(L); shift(p, i + 1, 1)
def greek_upright(s):
    def one(m):
        t = m.group(1)
        if not re.search('[' + G + ']', t): return m.group(0)
        parts = re.split(r'((?:[%s̀-ͯ][%s̀-ͯ\s,.;:·\'’᾽ʼ\-]*)+)' % (G, G), t)
        out = []
        for k, x in enumerate(parts):
            if not x: continue
            if k % 2 == 1 or not re.search(r'[A-Za-zſæœÆŒ]', x): out.append(x)
            else:
                lead = re.match(r'^[\s,.;:()]*', x).group(0); tail = re.search(r'[\s,.;:()]*$', x[len(lead):]).group(0)
                core = x[len(lead):len(x) - len(tail)]
                out.append(lead + '<i>' + core + '</i>' + tail)
        return ''.join(out)
    return re.sub(r'<i>(.*?)</i>', one, s, flags=re.S)
counts = collections.Counter(); log = []
P = {int(p['scan']): p for p in qc_jbp46.pages()}
order = [int(p['scan']) for p in qc_jbp46.in_order(list(P.values()))]
orig = {s: json.dumps(p, ensure_ascii=False, sort_keys=True) for s, p in P.items()}
# --- Greek upright; sſ
for s, p in P.items():
    for f in ('body',):
        v = p.get(f, ''); w = greek_upright(v)
        if w != v: counts['greek upright'] += v.count('<i>') - w.count('<i>') or 1; p[f] = w
    for m in p.get('margin', []):
        w = greek_upright(m['text'])
        if w != m['text']: counts['greek upright'] += 1; m['text'] = w
    v = p['body']; w = re.sub(r'(?<=\S) +,', ',', re.sub(r'(?<=\S) +,(?=[A-Za-zſæœÆŒ])', ', ', v))   # "dolo ,non": "dolo, non"
    if w != v: counts['space before comma'] += len(re.findall(r'(?<=\S) +,', v)); p['body'] = w
    for m in p.get('margin', []): m['text'] = re.sub(r'(?<=\S) +,', ',', m['text'])
    CYR = str.maketrans('асеіорхАСЕІОРХ', 'aceiopxACEIOPX')   # Cyrillic letters the readers typed for Latin ones
    w = p['body'].translate(CYR)
    if w != p['body']: counts['Cyrillic letter'] += sum(a != b for a, b in zip(p['body'], w)); p['body'] = w
    MIX = r'\b[ivxlc]+[IVXLC]+\b'   # a numeral in small capitals, its first letters read as lower case ("vII", "xxIII")
    CTX = r'(\b(?:[Ll]ib|[Cc]ap|[Cc]|[Ll]|[Tt]it)\.\s*|\b(?:[Ll]ibro|[Ll]ib|[Cc]ap)\s+)([ivxl]{1,7})(?=[\s.,;:]|$)'   # "lib. xxi", "c. iv": small capitals too
    v = p['body']; w = re.sub(CTX, lambda m: m.group(1) + m.group(2).upper(), v)
    if w != v: counts['numeral case'] += len(re.findall(CTX, v)); p['body'] = w
    for m in p.get('margin', []): m['text'] = re.sub(CTX, lambda x: x.group(1) + x.group(2).upper(), m['text'])
    v = p['body']; w = re.sub(MIX, lambda m: m.group(0).upper(), v)
    if w != v: counts['numeral case'] += len(re.findall(MIX, v)); p['body'] = w
    for m in p.get('margin', []):
        w = re.sub(MIX, lambda x: x.group(0).upper(), m['text'])
        if w != m['text']: counts['numeral case'] += 1; m['text'] = w
    v = p['body']; w = re.sub(r'(?<=[pP]o)sſ|(?<=[eiæ])sſ(?=[eiu])', 'ſſ', v)
    if w != v: counts['sſ'] += len(re.findall('sſ', v)) - len(re.findall('sſ', w)); log.append((s, 'sſ', re.findall(r'\w*sſ\w*', v))); p['body'] = w
# --- italic f read as long s: on pages without a second reading, an italic word with ſ whose form with f is the book's usual
#     form (3 times or more, 3 times as often) and which never stands in roman type; line-end fragments left alone
words = collections.Counter(); roman = collections.Counter()
for p in P.values():
    b = re.sub(r'-\n\S+', ' ', p['body']); b = re.sub(r'\S+-\n', ' ', b)
    for w in re.findall(r'[A-Za-zſæœ]+', b): words[w] += 1
    for w in re.findall(r'[A-Za-zſæœ]+', re.sub(r'<i>.*?</i>', ' ', b, flags=re.S)): roman[w] += 1
KEEP = {'Hieroſolymis', 'ſata', 'ſeris', 'ſere'}
def f_for_s(m):
    w = m.group(0)
    if w in KEEP or roman[w]: return w
    for i, ch in enumerate(w):
        v = w[:i] + 'f' + w[i + 1:]
        if ch == 'ſ' and words[v] >= 3 and words[v] >= 3 * words[w]: return v
    return w
for s, p in P.items():
    if p.get('checked'): continue
    def ital(m): return re.sub(r'(?<![\w-])[A-Za-zſæœ]*ſ[A-Za-zſæœ]*(?![\w-])', f_for_s, m.group(0))
    w = re.sub(r'<i>.*?</i>', ital, p['body'], flags=re.S)
    if w != p['body']:
        d = [(a, b) for a, b in zip(re.findall(r'\S+', p['body']), re.findall(r'\S+', w)) if a != b]
        counts['italic f'] += len(d); log.append((s, 'f', d)); p['body'] = w
# --- <<NOTA>> before lemmas without one
mode = 'TEXT'
for s in order:
    p = P[s]; closed = True; i = 0
    L = p['body'].split('\n')
    while i < len(L):
        ln = L[i]; m = re.match(r'<<(\w+|§)', ln)
        if m:
            k = m.group(1); mode = 'ANN' if k in ('ANNOTATA', 'NOTA') else (mode if k == 'P' else 'TEXT')
            if k == 'NOTA': closed = False
            i += 1; continue
        t = re.sub(r'\[[^\]\n]{0,40}\]', '', ln)
        if mode != 'TEXT' and re.match(r'(<i>)?[^\]<>(]{2,90}(</i>)?\s*\]', t):   # no "(" in a lemma: "(τιμὴ ]" (scan 224, J15) is a reading
            prev = L[i - 1] if i else ''
            if closed and re.match(r'(<i>)?[A-ZÆŒ]', t) and (i == 0 or re.search(r'[.;:?!\])]\s*(</i>)?\s*$', prev)):
                insert(p, i, '<<NOTA>>'); L = p['body'].split('\n'); counts['NOTA added'] += 1; log.append((s, 'NOTA', ln[:40])); i += 1
            closed = True
        i += 1
# --- kind: a page that holds annotations only (some were filed as "text")
mode = 'TEXT'
for s in order:
    p = P[s]; start = mode; ms = re.findall(r'<<(\w+|§)', p['body'])
    for k in ms: mode = 'ANN' if k in ('ANNOTATA', 'NOTA') else (mode if k == 'P' else 'TEXT')
    first = re.sub(r'\s+', '', p['body'].split('<<')[0])
    if p.get('kind') == 'text' and ms and set(ms) <= {'NOTA', 'ANNOTATA'} and (start == 'ANN' or not first):
        p['kind'] = 'annotations'; counts['kind annotations'] += 1; log.append((s, 'kind', 'annotations'))
# --- catchword written twice
for s, p in P.items():
    L = p['body'].split('\n'); c = (p.get('catch') or '').strip()
    if c and L and L[-1].strip() == c and len(L) > 1:
        p['body'] = '\n'.join(L[:-1]); counts['catchword out of body'] += 1; log.append((s, 'catch', c))
# --- § markers the reader left out
chap = None; lines = collections.defaultdict(list); have = collections.defaultdict(set); book = 0
for s in order:
    p = P[s]; mode = 'TEXT'
    for i, ln in enumerate(p['body'].split('\n')):
        m = re.match(r'<<([A-Z§]+)(?: (\d+))?>>', ln)
        if m:
            k = m.group(1)
            if k == 'LIBER': book = int(m.group(2))
            elif k == 'CAPUT': chap = (book, int(m.group(2))); mode = 'TEXT'
            elif k == '§': have[chap].add(int(m.group(2))); mode = 'TEXT'
            elif k in ('ANNOTATA', 'NOTA'): mode = 'ANN'
            elif k == 'SUMMARIUM': mode = 'SUM'
            continue
        if chap and mode == 'TEXT':
            r = re.match(r'([IVXL]+)\.\s+\*?\s*[A-ZÆŒ]', ln)
            if r: lines[chap].append((s, i, r.group(1)))
for ch in have:
    top = max(have[ch]); n = 1
    while True:
        n += 1; hit = [(s, i) for s, i, r in lines[ch] if r == toroman(n)]
        if n > top and len(hit) != 1: break
        if n in have[ch]: continue
        if len(hit) == 1 and hit[0][1] and P[hit[0][0]]['body'].split('\n')[hit[0][1] - 1].startswith('<<§'): continue   # marked as another §
        if len(hit) == 1:
            s, i = hit[0]; insert(P[s], i, '<<§ %d>>' % n); counts['§ marker added'] += 1; log.append((s, '§', '%d.%d § %d' % (ch[0], ch[1], n)))
        else: log.append((None, '§ not placed', '%d.%d § %d: %d candidates' % (ch[0], ch[1], n, len(hit))))
# --- <<P>> in the dedication and the Prolegomena
for f in sorted(glob.glob(WORK + '/tr/JBP46_para/*.json')):
    for pg in json.load(open(f))['pages']:
        p = P.get(int(pg['scan']))
        for st in sorted(pg['starts'], key=lambda x: -int(x['line'])):
            L = p['body'].split('\n'); w = re.sub(r'<[^>]+>', '', st['words']).strip()
            hit = [i for i, ln in enumerate(L) if re.sub(r'<[^>]+>', '', ln).strip().startswith(w)]
            if len(hit) == 1 and not (hit[0] and L[hit[0] - 1] == '<<P>>'):
                insert(p, hit[0], '<<P>>'); counts['P added'] += 1; log.append((p['scan'], 'P', w))
            elif len(hit) != 1: log.append((p['scan'], 'P not placed', w))
# --- single corrections
for scan, field, old, new, why in FIXES:
    p = P[scan]
    if field == 'margin':
        hit = [m for m in p['margin'] if m['text'] == old[1] and m['line'] == old[0]]
        if not hit: log.append((scan, 'skip', repr(old)[:40])); continue
        hit[0]['line'], hit[0]['text'] = new
    else:
        v = p.get(field, '')
        if old not in v or (field != 'body' and v != old) or (old in new and new in v):
            log.append((scan, 'skip', repr(old)[:40])); continue
        p[field] = v.replace(old, new, 1)
    counts['single'] += 1; log.append((scan, why, repr(old)[:30] + ' -> ' + repr(new)[:30]))
changed = [s for s, p in P.items() if json.dumps(p, ensure_ascii=False, sort_keys=True) != orig[s]]
for x in log: print(*x)
print(dict(counts), len(changed), 'pages changed', '(written)' if write else '(not written)')
if write:
    for s in changed:
        p = P[s]; p['margin'] = sorted(p.get('margin', []), key=lambda m: m.get('line') or 0)
        json.dump(p, open('%s/tr/JBP46/s%04d.json' % (WORK, s), 'w', encoding='utf-8'), ensure_ascii=False)
