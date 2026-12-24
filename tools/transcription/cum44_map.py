# cum44_map.py: the § of Cumberland, De legibus naturae (London 1672), that each reuse row on Barbeyrac's French (CUM44,
# Amsterdam 1744) translates. The CUM44 text layer is archive.org djvu text in chunks of about 3,000 characters, with no § marks
# to go by, so the rows were placed by hand (2026-12-10): the French source passage against the Latin and Maxwell's English (1727).
# Rows on Barbeyrac's preliminary discourse (1105, 1112, 1127, 1160) and on his note on ius naturale and ius gentium (1121)
# have no Latin. Three rows (1113, 1120, 1149) quote a phrase too short or too loose to place by the text layer; they were placed
# (2026-12-24) by the archive.org djvu text of the 1744 print (traitphilosophi00cumbgoog), the French passage against the Latin:
# 1113 and 1149 below. Row 1120 ("Il veut certainement le bien de ses Créatures") stands in Barbeyrac's note (r) on V.21, his
# answer to Maxwell's note on God's honour; like 1121 it has no Latin.
ROWS = {'reuse/burlamaqui-1747__cumberland-barbeyrac-1744.json': {
    '1089': 'V.1',    # the shortest way to the end is called right, by the metaphor of the straight line
    '1098': 'I.28',   # Hobbes's definition of right, quoted by Cumberland
    '1100': 'V.25',   # God wills the common good, which holds his honour and the happiness of all rational beings
    '1139': 'V.25',   # God gives the dictates of reason the force of law
    '1117': 'V.21',   # God wills that men honour him
    '1125': 'V.6',    # the health and strength of bodies, the knowledge and prudence of minds
    '1136': 'V.11',   # the connection of rewards and punishments with human actions is natural and necessary
    '1166': 'V.11',   # the goods joined to the observance of the natural laws make man's chief happiness
    '1142': 'V.42',   # the mind a substance of another kind from the body
    '1110': 'VII.7',  # God's honour and the happiness of rational beings, as far as the nature of things allows
    '1161': 'VII.7',  # the dictate of divine wisdom concerning the best end and the means to it
    '1113': 'II.18',  # passions that put an animal out of its natural state, like the madness of a dog ("intemperies quaedam sanguinis")
    '1149': 'V.18',   # the need to act requires that the mind be not left in suspense ("non sit indifferenter pendula")
}}
