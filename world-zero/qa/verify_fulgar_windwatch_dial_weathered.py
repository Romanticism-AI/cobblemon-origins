"""Exact native hand-built quarry arch and every preserved signed route."""
from argparse import ArgumentParser
from pathlib import Path
from verify_embercrust_basalt_dike import verify
from fulgar_windwatch_dial_weathered import PARENT,BOUNDS,beds,design
import json
CANDIDATE='08a47654bb63699debce617d0a4af98f7221d3bc0a919d3f983239a31cf49310'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.base)
 print(json.dumps(verify(**vars(a),parent_pin=PARENT,candidate_pin=CANDIDATE,designer=lambda w:design(w,profiles),receipt_key='fulgarWindwatchDialWeathered',bounds=BOUNDS),sort_keys=True,indent=2))
