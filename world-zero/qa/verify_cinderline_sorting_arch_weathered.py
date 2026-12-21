"""Exact native hand-built quarry arch and every preserved signed route."""
from argparse import ArgumentParser
from pathlib import Path
from verify_embercrust_basalt_dike import verify
from cinderline_sorting_arch_weathered import PARENT,BOUNDS,beds,design
import json
CANDIDATE='aef4e56268c8f4f69efea344d9f6562f51b7ef74510653d90a05e51145749bdf'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.base)
 print(json.dumps(verify(**vars(a),parent_pin=PARENT,candidate_pin=CANDIDATE,designer=lambda w:design(w,profiles),receipt_key='cinderlineSortingArchWeathered',bounds=BOUNDS),sort_keys=True,indent=2))
