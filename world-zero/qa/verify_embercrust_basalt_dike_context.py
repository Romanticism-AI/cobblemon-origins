"""Exact independent V2 mineral context and inherited 42 global routes."""
from argparse import ArgumentParser
from pathlib import Path
from verify_embercrust_basalt_dike import verify
from embercrust_basalt_dike_context import PARENT,design
import json
CANDIDATE='76c3ed4143dd7db88167f1caebccb9d5b47e133ab37d6eed1db53269c287dcba'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args()),parent_pin=PARENT,candidate_pin=CANDIDATE,designer=design,receipt_key='embercrustBasaltDikeContext'),sort_keys=True,indent=2))
