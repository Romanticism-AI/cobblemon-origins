"""Exact native hand-built quarry arch and every preserved signed route."""
from argparse import ArgumentParser
from pathlib import Path
from verify_embercrust_basalt_dike import verify
from cinderline_sorting_arch import PARENT,BOUNDS,beds,design
import json
CANDIDATE='fb52b37d5b21b121152659f6c3cf43ba709c641b93fd59542c7dbb0523245c61'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.base)
 print(json.dumps(verify(**vars(a),parent_pin=PARENT,candidate_pin=CANDIDATE,designer=lambda w:design(w,profiles),receipt_key='cinderlineSortingArch',bounds=BOUNDS),sort_keys=True,indent=2))
