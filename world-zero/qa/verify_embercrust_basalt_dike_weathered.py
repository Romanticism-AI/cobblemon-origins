"""Exact independent V3 weathered context and inherited 42 global routes."""
from argparse import ArgumentParser
from pathlib import Path
from verify_embercrust_basalt_dike import verify
from embercrust_basalt_dike_weathered import PARENT,design
import json
CANDIDATE='40aa6f0c74f862fc140764db1f1c6b3a636c8398a0af2eff63b093b89c39efe0'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args()),parent_pin=PARENT,candidate_pin=CANDIDATE,designer=design,receipt_key='embercrustBasaltDikeWeathered'),sort_keys=True,indent=2))
