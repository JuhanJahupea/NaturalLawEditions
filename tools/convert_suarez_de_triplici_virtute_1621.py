# Convert Suárez's selections (TRV21) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_suarez_de_triplici_virtute_1621.py <data.json>
# data.json: python tools/transcription/suarez_data.py TRV21 <data.json>, from texts/suarez-de-triplici-virtute-1621/TRV21.json. The work is in tools/suarez_convert.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # for python3 -I, which leaves the script's folder off the path
from suarez_convert import convert

SIGLA = ('LEG', 'DFI', 'STH', 'CIC', 'SEN', 'DIG', 'INST', 'COD', 'LAI', 'POT')   # the texts of the reuse and divergence passes (tools/suarez_convert.py, TEXTS)
convert('suarez-de-triplici-virtute-1621', 'TRV21', sys.argv[1], SIGLA, 'Suárez', 'Suárez, De triplici virtute 1621', 'Suárez')
