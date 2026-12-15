"""A single authored solid for each commission, with matching native pixel index data."""
import json,subprocess
from functools import lru_cache
from cosmetics import ROOT
@lru_cache(None)
def collection():
    return json.loads(subprocess.check_output(['node',str(ROOT/'tools/carve.mjs')]))
def form(d,state='idle'):
    return collection()[d['id']+('_'+state if state.startswith('pull') else '')]
def sculpt(d,state='idle'):
    return form(d,state)['cubes']
def palette(d):
    return [bytes.fromhex(c) for c in form(d)['pal']]
