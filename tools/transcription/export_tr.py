# export_tr.py <text id> <SIGLUM>...: copy the page transcriptions into the repository, one file per volume.
# texts/<text id>/<SIGLUM>.json: {"format": "nle-transcription/1", "text", "volume", "scan": {...}, "pages": [...]}
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
B = WORK
R = ROOT
IA = {'GRO24T1': 'le-droit-de-la-guerre-t-1-grotius', 'GRO24T2': 'le-droit-de-la-guerre-t-2',
      'PUF34T1': 'ledroitdelanatur01pufe', 'PUF34T2': 'ledroitdelanatur02pufe',
      'DEV56T1': 'bub_gb_dDKCHraV9BoC', 'DEV56T2': 'bub_gb_unXpgRJJud0C', 'OFF73': 'bub_gb_ogpvvNQzwfwC', 'JBP46': 'bub_gb_9GTcjhD3wRgC',
      'HEI38': 'gottlheineccii00hein', 'HEI38N': 'bub_gb_QeiUgZDCT_4C',
      'CUM72': 'delegibusnaturae00cumb', 'CUM72M': 'delegibusnatura00cumbgoog', 'MAX27': 'treatiseoflawsof00cumbuoft',
      'CAR24': 'bim_eighteenth-century_s-puffendorfii-de-offic_pufendorf-samuel-freih_1724', 'ELE72': 'samuelispufendor00pufe',
      'HAM68': 'HugonisGrotiiDeJurePraedaeCommentariusByH.G.Hamaker', 'MLB09': 'ned-kbn-all-00009105-001',
      'LEG12': 'tractatusdelegib00suar', 'DFI13': 'defensiofideicat00suar', 'TRV21': 'rpfranciscisuare00suar_6', 'HAB87': 'bub_gb_K5UKOICcYckC',
      'JFD95': 'samuelislibbarde00pufe', 'LOG78': 'bim_eighteenth-century_logicae-compendium-prae_hutcheson-francis_1778',
      'MET44': 'bim_eighteenth-century_synopsis-metaphysicae-o_hutcheson-francis_1744', 'SOC56': 'bim_eighteenth-century_de-naturali-hominum-soci_hutcheson-francis_1756',
      'HNR07': '11224313bsb', 'MIT05': 'ThomasensChristianAuserleseneUndInDeutschNochNieGedruckteSchriften1705854S.ScanFraktur',
      'KIR25': '11246029bsb', 'REL24': '11246028bsb', 'HAE97': 'bub_gb_tc8iWKzG2BEC', 'MAG01': 'per_witchcraft-in-europe-and-america_thomasius-christia_1701_965',
      'VER24': 'bub_gb_yT1XXJjh-24C', 'LAI20': 'bub_gb_ro9lq_bPMkEC', 'POT10': 'bub_gb_SAPwFvAuMVMC',
      'BAY86A': 'commentairephilo01bayl', 'BAY86B': 'commentairephilo02bayl', 'BAY87': 'commentairephilo03bayl', 'BAY88': 'suplementducomme00bayl'}
# volumes transcribed from a first scan other than 1 (the leaves before it are the binding and blank leaves)
FIRST = {'JBP46': 9, 'HEI38': 5, 'MAX27': 205, 'MLB09': 12, 'JFD95': 5}
# archive.org volumes of which only some scans are transcribed (pages missing from the base copy)
PART = {'HEI38N', 'CUM72', 'CUM72M', 'CAR24', 'ELE72', 'HAM68', 'LEG12', 'DFI13', 'TRV21', 'HAB87', 'HNR07', 'MIT05', 'KIR25', 'REL24', 'VER24', 'LAI20', 'POT10', 'BAY86A', 'BAY86B', 'BAY87', 'BAY88'}
# volumes whose scan numbers are not the item's images
SCANNOTE = {'JFD95': 'scan = page of the item\'s PDF = scandata leaf (leaf 0, a colour card, is not in the PDF); printed page = scan - 4 from scan 10', 'LEG12': 'scan = archive.org image n, counted from 0', 'DFI13': 'scan = archive.org image n, counted from 0',
            'TRV21': 'scan = archive.org image n, counted from 0', 'HAM68': 'scan = page of the item\'s PDF = image (leaf) + 1', 'MLB09': 'scan = page of the item\'s PDF = image (leaf) + 1', 'HAB87': 'scan = page of the item\'s PDF = image (leaf) + 1; printed page = scan - 20 from scan 21; scans 246-254 repeat pp. 216-224 and are not transcribed', 'ELE72': 'scan = page of the item\'s PDF; image n (0-based) is scan n up to 245 and scan n - 2 after it (images 246-247 repeat scans 244-245)',
            'LOG78': 'scan = page of the item\'s PDF = image (leaf) + 1; printed page = scan - 4 from scan 5',
            'MET44': 'scan = page of the item\'s PDF = image (leaf) + 1; printed page = scan - 8 from scan 9, but pp. 119-120 (scans 119-120) are bound between pp. 110 and 111 (scans 118 and 121)',
            'SOC56': 'scan = page of the item\'s PDF = image (leaf) + 1 = printed page; the title page is wanting',
            'HNR07': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 12, with a star (1*-45*)',
            'MIT05': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 2 from scan 80',
            'KIR25': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 12; scans 189 and 220 are shared with the II. and IV. Handel',
            'REL24': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 20',
            'HAE97': 'scan = page of the item\'s PDF; printed page = scan - 2 from scan 3 to 44; scans 45-48 (the praeses\'s letter) are unnumbered',
            'MAG01': 'scan = page of the item\'s PDF = printed page',
            'VER24': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 20 '
                     'from scan 21 (p. 1) to 209 (p. 189); scans 210-223 repeat pp. 178-189 and 192-193 and are not transcribed; scan - 34 from '
                     '224 (p. 190) to 275 (p. 241, printed "141"); scan - 33 from 276 (p. 243) to 292 (p. 259, printed "159"); scan - 32 from '
                     '293 (p. 261) to 416 (p. 384). Pp. 242 and 260 are wanting in this copy (see NOU55.json)',
            'LAI20': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); one page = two columns; '
                     'scans 270-295 = coll. 505-556 of tom. II (De laicis); col. 528 is printed "518"',
            'POT10': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 2 '
                     'from scan 5 (p. 3) to 183 (p. 181); scans 184-185 repeat pp. 180-181 (kind "other"); scan - 4 from 186 (p. 182) to 281 '
                     '(p. 277); pp. 184 and 262 are printed "182" and "261"',
            'BAY86A': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 102 from scan 103 (p. 1) to 294 (p. 192); the Discours is pp. i-lxx (scans 7-72); '
                      'scans 130-131 of the item repeat pp. 26-27 and lack pp. 28-29: their files hold pp. 28-29 from the copy in Early English Books '
                      '(bim_early-english-books-1641-1700_commentaire-philosophiqu_bayle-pierre_1686, images 132-133; "witness": "EEBO")',
            'BAY86B': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan + 184 from scan 9 (p. 193) to 400 (p. 584); p. 208 is printed "108"',
            'BAY87': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 14 from scan 15 (p. 1) to 247 (p. 233)',
            'BAY88': 'scan = archive.org page image n + 1 (https://archive.org/download/<item>/page/n<scan - 1>.jpg); printed page = scan - 72 from scan 73 (p. 1) to 467 (p. 395); p. 164 is printed "64"'}
# volumes from MDZ, of which only some canvases are transcribed (scan = MDZ canvas)
MDZ = {'OFF73B': 'bsb11706778', 'THO88': 'bsb10047156'}
KEYS = ['scan', 'kind', 'page', 'head', 'margin', 'body', 'notes', 'catch', 'catch_notes', 'sig', 'notes_scan']
tid, vols = sys.argv[1], sys.argv[2:]
os.makedirs('%s/texts/%s' % (R, tid), exist_ok=True)
for vol in vols:
    pages = []
    for f in sorted(glob.glob('%s/tr/%s/s*.json' % (B, vol))):
        d = json.load(open(f))
        p = {k: d.get(k, '' if k not in ('margin', 'notes') else []) for k in KEYS}
        p['scan'] = int(d['scan'])
        if 'repeat_of' in d: p['repeat_of'] = d['repeat_of']
        if d.get('witness'): p['witness'] = d['witness']
        if d.get('foot'): p['foot'] = d['foot']
        p['margin'] = [m if isinstance(m, dict) else {'mark': '', 'text': str(m)} for m in p['margin']]
        p['notes'] = [{'mark': n.get('mark', ''), 'sec': n.get('sec', ''), 'by': n.get('by', ''), 'text': n.get('text', '')} for n in p['notes']]
        pages.append(p)
    scans = [p['scan'] for p in pages]
    if vol in MDZ:
        src = {'source': 'MDZ', 'item': MDZ[vol], 'url': 'https://www.digitale-sammlungen.de/view/' + MDZ[vol], 'pages': len(pages)}
    elif vol in PART:
        src = {'source': 'archive.org', 'item': IA[vol], 'url': 'https://archive.org/details/' + IA[vol], 'pages': len(pages), 'scans': scans}
        if vol in SCANNOTE: src['note'] = SCANNOTE[vol]
    else:
        f0 = FIRST.get(vol, 1)
        assert scans == list(range(f0, f0 + len(scans))), (vol, 'gap')
        src = {'source': 'archive.org', 'item': IA[vol], 'url': 'https://archive.org/details/' + IA[vol], 'pages': len(pages)}
        if vol in SCANNOTE: src['note'] = SCANNOTE[vol]
    out = {'format': 'nle-transcription/1', 'text': tid, 'volume': vol, 'scan': src, 'pages': pages}
    with open('%s/texts/%s/%s.json' % (R, tid, vol), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    print(vol, len(pages), 'pages', sum(1 for p in pages if p['body']), 'with body', sum(len(p['notes']) for p in pages), 'notes')
