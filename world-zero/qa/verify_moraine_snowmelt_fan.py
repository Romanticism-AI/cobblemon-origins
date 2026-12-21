"""Actual extra two realm landform, eight profiles, exact 42 preserved routes."""
from argparse import ArgumentParser
from pathlib import Path
from verify_three_realm_mid_hunt_landforms import verify
from moraine_snowmelt_fan import PARENT,SITES
import json
CANDIDATE='97956364de151b92baf91f6f20320037b8b2b6fa3756aa96215650f7de36a318'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('base','review','proof','mask','catalog'):p.add_argument(n,type=Path)
 print(json.dumps(verify(**vars(p.parse_args()),sites=SITES,parent_pin=PARENT,candidate_pin=CANDIDATE,receipt_key='moraineSnowmeltFan'),sort_keys=True,indent=2))
