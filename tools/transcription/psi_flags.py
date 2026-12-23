# psi_flags.py: merge the translation check of the English layer of De statu imperii Germanici (1667) into
# editions/pufendorf-de-statu-imperii-1667/layers/english.json. The readers' files (work/pufendorf_statu/flags/out/, Claude Sonnet,
# TRANSLATE_CHECK_PROMPT_PSI.md) stay as returned; FIX below is applied to a copy (work/pufendorf_statu/flags_fixed/), which
# tools/transcription/en_flags.py merges. The merge keeps a flag whose Latin stands in its pair and whose English stands in the
# pair or in the pair before or after it.
#  - FIX (sid, k, fr, en as returned, en as merged):
#    VI.6 k6: the English runs over a page break of the 1696 print ("to prove <144>the German Emperor absolute"); the merge did not
#      find it. Cut to the words after the break.
#    VII.1 k11 (mistranslation): the reader left en empty because the English stands in pair 10, the pair before; the merge
#      allows that pair, so the words are put in.
#  - VI.7 k15 (mistranslation, en empty): the English ("they relied more on their Swords and Armies") stands in pair 13, two
#    pairs before; the merge does not allow it, so the flag keeps en empty and marks the Latin only. The aligner is one sentence
#    off in VI.7 pairs 13-15.
# Usage: python3 -I tools/transcription/psi_flags.py
import json, os, glob, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'work', 'pufendorf_statu', 'flags')
DST = os.path.join(ROOT, 'work', 'pufendorf_statu', 'flags_fixed')
LAYER = os.path.join(ROOT, 'editions', 'pufendorf-de-statu-imperii-1667', 'layers', 'english.json')
FIX = [
    ('VI.6', 6, 'Imperatoris Germanici potestatem velle definite', 'to prove the German Emperor absolute', 'the German Emperor absolute'),
    ('VII.1', 11, 'imperii non nimis rigidi bene patiens', '', 'endure the most Rigid Government'),
]
shutil.rmtree(DST, ignore_errors=True)
shutil.copytree(os.path.join(SRC, 'in'), os.path.join(DST, 'in')); os.makedirs(os.path.join(DST, 'out'))
done = 0
for f in sorted(glob.glob(os.path.join(SRC, 'out', '*.json'))):
    o = json.load(open(f))
    for x in o['flags']:
        for sid, k, fr, old, new in FIX:
            if (x['sid'], x['k'], x['fr'], x['en']) == (sid, k, fr, old): x['en'] = new; done += 1
    json.dump(o, open(os.path.join(DST, 'out', os.path.basename(f)), 'w'), ensure_ascii=False, indent=1)
assert done == len(FIX), done
print('fixed', done, 'of', len(FIX))
subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'transcription', 'en_flags.py'), 'merge', LAYER, DST], check=True)
