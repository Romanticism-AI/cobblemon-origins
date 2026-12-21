"""Actual extra two realm landform, eight profiles, exact 42 preserved routes."""
from argparse import ArgumentParser
from pathlib import Path
from verify_three_realm_mid_hunt_landforms import verify
from cinderline_fulgar_hunt_fans import PARENT,SITES
import json
CANDIDATE='c5414de1da6ee1f592832a7eb12ab9644e2281ba3ce154ad669d86e8a363059a'
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('base','review','proof','mask','catalog'):p.add_argument(n,type=Path)
 print(json.dumps(verify(**vars(p.parse_args()),sites=SITES,parent_pin=PARENT,candidate_pin=CANDIDATE,receipt_key='cinderlineFulgarHuntFans'),sort_keys=True,indent=2))
