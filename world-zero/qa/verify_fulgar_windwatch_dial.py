"""Exact native hand-built quarry arch and every preserved signed route."""
from argparse import ArgumentParser
from pathlib import Path
from verify_embercrust_basalt_dike import verify
from fulgar_windwatch_dial import PARENT,BOUNDS,beds,design
import json
CANDIDATE='d74cc9b7a4d3c887e4f405fd212c48881b62ce4e683fb1dcc8ea68a105df01b9'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.base)
 print(json.dumps(verify(**vars(a),parent_pin=PARENT,candidate_pin=CANDIDATE,designer=lambda w:design(w,profiles),receipt_key='fulgarWindwatchDial',bounds=BOUNDS),sort_keys=True,indent=2))
