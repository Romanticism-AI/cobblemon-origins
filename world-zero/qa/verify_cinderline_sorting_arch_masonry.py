"""Exact native hand-built quarry arch and every preserved signed route."""
from argparse import ArgumentParser
from pathlib import Path
from verify_embercrust_basalt_dike import verify
from cinderline_sorting_arch_masonry import PARENT,BOUNDS,beds,design
import json
CANDIDATE='02acea13379500fa410723395612c7a6c5821934a539be1f0ff545863c0bc164'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof'):p.add_argument(k,type=Path)
 a=p.parse_args();profiles=beds(a.base)
 print(json.dumps(verify(**vars(a),parent_pin=PARENT,candidate_pin=CANDIDATE,designer=lambda w:design(w,profiles),receipt_key='cinderlineSortingArchMasonry',bounds=BOUNDS),sort_keys=True,indent=2))
