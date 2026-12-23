# Convert Suárez's selections (DFI13) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_suarez_defensio_fidei_1613.py <data.json>
# data.json: python tools/transcription/suarez_data.py DFI13 <data.json>, from texts/suarez-defensio-fidei-1613/DFI13.json. The work is in tools/suarez_convert.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # for python3 -I, which leaves the script's folder off the path
from suarez_convert import convert

SIGLA = ('LEG', 'STH', 'CIC', 'SEN', 'DIG', 'INST', 'COD', 'LAI', 'POT')   # the texts of the reuse and divergence passes (tools/suarez_convert.py, TEXTS)
convert('suarez-defensio-fidei-1613', 'DFI13', sys.argv[1], SIGLA, 'Suárez', 'Suárez, Defensio fidei 1613', 'Suárez')
