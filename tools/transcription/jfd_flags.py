# jfd_flags.py: the translation check of the English layer of Jus feciale divinum (1695), Dorrington's The Divine Feudal Law (1703).
#   python3 -I tools/transcription/jfd_flags.py batches   writes work/jus_feciale_en/flags/batch_NN.json: one item per unit with its
#       aligned pairs ({"sid", "pairs": [{"k", "fr": Latin sentences of a group, "en": English sentences of the group}]}), about
#       CHARS characters a batch, one pair a line. The readers (Claude Sonnet, tools/transcription/TRANSLATE_CHECK_PROMPT_JFD.md)
#       write work/jus_feciale_en/flags/out_NN.json.
#   python3 -I tools/transcription/jfd_flags.py merge     copies the batches and the readers' files, as returned, to
#       work/jus_feciale_en/flags_merge/ (in/tNNN.json, out/tNNN.json), applies FIX there, and merges them into
#       editions/pufendorf-jus-feciale-1695/layers/english.json with tools/transcription/en_flags.py. The merge keeps a flag whose
#       Latin stands in its pair and whose English stands in the pair or in the pair before or after it.
#  - FIX (sid, k, fr, en as returned, k as merged, en as merged): a flag whose pair number the reader took from the next pair (its
#    Latin stands in the pair before), and English phrases that left out a 1703 page marker or wrote ' for ’. Checked by hand
#    (2026-12-23), with the 38 omission flags and the 27 flags of severity 3: none of these came from a pair off by one sentence
#    (Latin said to be left out whose English stands in the neighbouring pair), so none was dropped.
import glob, json, os, re, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-jus-feciale-1695'
D = os.path.join(ROOT, 'work', 'jus_feciale_en', 'flags')
LAYER = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
TEXT = os.path.join(ROOT, 'editions', ED, 'text.json')
CHARS = 40000
FIX = [
    ('Epit', 37, 'conventione Dei Patris cum Filio', 'an Agreement with God the Father, and the Son',
     36, 'an Agreement with God the Father, and the Son'),
    ('S.54', 10, 'cum is etiam finis sit redemptionis nostræ', 'forasmuch as this is the very End of the Redemption',
     9, 'forasmuch as this is the very End of the Redemption'),
    ('S.59', 1, 'in dilectissimos sibi cives adsciscit', 'he takes to be his Beloved Subjects',
     0, 'he takes to be his Beloved Subjects'),
    ('S.62', 18, 'ultrò proprie dicta omnipræsentia consequitur', 'there would follow of it self an Omnipresence of the Body properly so call’d',
     18, 'there would follow of it self <205>an Omnipresence of the Body properly so call’d'),
    ('S.68', 38, 'ex hac per præconceptam opinionem, aut ex obscuris & ambiguis dictis deformata', "as they have deform'd them",
     38, 'as they have deform’d them'),
    ('S.71', 29, 'tantùm quoque novarum virium obtulit', 'offer’d so much of Power', 29, 'offer’d so much <251>of Power'),
]
mode = sys.argv[1] if len(sys.argv) > 1 else ''
if mode == 'batches':
    L = json.load(open(LAYER))['units']; T = {u['id']: u['text'] for u in json.load(open(TEXT))['units']}
    order = [u['id'] for u in json.load(open(TEXT))['units'] if u['id'] in L]
    items = []
    for sid in order:
        u = L[sid]; fr = [T[sid][a:b] for a, b in u['fr']]
        items.append({'sid': sid, 'pairs': [{'k': k, 'fr': ' '.join(fr[i] for i in g[0]), 'en': ' '.join(u['sents'][j] for j in g[1])}
                                            for k, g in enumerate(u['align'])]})
    B = [[]]
    for it in items:
        if B[-1] and len(json.dumps(B[-1] + [it], ensure_ascii=False)) > CHARS: B.append([])
        B[-1].append(it)
    os.makedirs(D, exist_ok=True)
    for f in glob.glob(os.path.join(D, 'batch_*.json')): os.remove(f)
    for b, part in enumerate(B):
        with open(os.path.join(D, 'batch_%02d.json' % b), 'w', encoding='utf-8') as f:
            f.write('[\n' + ',\n'.join('{"sid": %s, "pairs": [\n%s]}' % (json.dumps(it['sid']), ',\n'.join(json.dumps(pr, ensure_ascii=False) for pr in it['pairs']))
                                       for it in part) + '\n]\n')
    print(len(items), 'units', sum(len(it['pairs']) for it in items), 'pairs', len(B), 'batches',
          'chars', [os.path.getsize(os.path.join(D, 'batch_%02d.json' % b)) for b in range(len(B))])
elif mode == 'merge':
    M = os.path.join(ROOT, 'work', 'jus_feciale_en', 'flags_merge')
    shutil.rmtree(M, ignore_errors=True); os.makedirs(os.path.join(M, 'in')); os.makedirs(os.path.join(M, 'out'))
    done = 0
    for f in sorted(glob.glob(os.path.join(D, 'batch_*.json'))):
        n = int(re.search(r'batch_(\d+)', f).group(1))
        shutil.copy(f, os.path.join(M, 'in', 't%03d.json' % n))
        o = os.path.join(D, 'out_%02d.json' % n)
        assert os.path.exists(o), 'no reader output for batch %d' % n
        R = json.load(open(o))
        for x in R['flags']:
            for sid, k, fr, old, k2, new in FIX:
                if (x['sid'], x['k'], x['fr'], x['en']) == (sid, k, fr, old): x['k'] = k2; x['en'] = new; done += 1
        json.dump(R, open(os.path.join(M, 'out', 't%03d.json' % n), 'w'), ensure_ascii=False, indent=1)
    assert done == len(FIX), done
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'transcription', 'en_flags.py'), 'merge', LAYER, M], check=True)
else:
    sys.exit('usage: jfd_flags.py batches | merge')
