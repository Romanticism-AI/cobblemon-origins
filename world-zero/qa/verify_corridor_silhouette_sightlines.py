"""Exact V5 still exposes the graded dry approach versus blocked V2."""
from argparse import ArgumentParser
from pathlib import Path
import json
import verify_graded_corridor_sightlines as v3
v3.FULL='41850ef902fabff4d4a7724025c59e44319995e19a267d72e594305cb2cee55a'
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate'):p.add_argument(k,type=Path)
    result=v3.verify(**vars(p.parse_args()));assert all(result['realms'][r]['clearRaysV3']>=n for r,n in {'articuno':200,'zapdos':200,'moltres':160}.items())
    for row in result['realms'].values():row['clearRaysV5']=row.pop('clearRaysV3')
    result['reference']=result['reference'].replace('V3','V5');print(json.dumps(result,sort_keys=True,indent=2))
