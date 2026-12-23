# Convert Suárez's selections (LEG12) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_suarez_de_legibus_1612.py <data.json>
# data.json: python tools/transcription/suarez_data.py LEG12 <data.json>, from texts/suarez-de-legibus-1612/LEG12.json. The work is in tools/suarez_convert.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # for python3 -I, which leaves the script's folder off the path
from suarez_convert import convert

SIGLA = ('STH', 'CIC', 'SEN', 'DIG', 'INST', 'COD')   # the texts of the reuse and divergence passes (tools/suarez_convert.py, TEXTS)
convert('suarez-de-legibus-1612', 'LEG12', sys.argv[1], SIGLA, 'Suárez', 'Suárez, De legibus 1612', 'Suárez')
