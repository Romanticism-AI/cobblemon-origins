"""Actual Articuno late bed/observer/retreat safety and all signed routes."""
from argparse import ArgumentParser
from pathlib import Path
from verify_three_realm_late_hunt_terraces import verify
from articuno_late_hunt_capacity import PARENT,GROUPS,design,witnesses
import json
CANDIDATE='7d4ba033750fbd9d198822331eadbead54bad024e8c07849b6ac8548d8784756'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','review','proof','catalog'):p.add_argument(k,type=Path)
 a=p.parse_args();b,f=witnesses(a.base)
 print(json.dumps(verify(**vars(a),candidate=CANDIDATE,parent_pin=PARENT,groups=GROUPS,designer=lambda *v:design(*v,b,f),receipt_key='articunoLateHuntCapacity'),sort_keys=True,indent=2))
