"""V4 preserves newly opened visible dry approach relative to exact ungraded V2."""
from argparse import ArgumentParser
from pathlib import Path
import json
import verify_graded_corridor_sightlines as v3
v3.FULL='16b5ebc1c8595d6b26d3033f5e4f05e0c6e89483b237bf88ea016b8039f03889'
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate'):p.add_argument(k,type=Path)
    result=v3.verify(**vars(p.parse_args()));assert all(result['realms'][r]['clearRaysV3']>=n for r,n in {'articuno':200,'zapdos':100,'moltres':160}.items())
    for row in result['realms'].values():row['clearRaysV4']=row.pop('clearRaysV3')
    result['reference']=result['reference'].replace('V3','V4')
    print(json.dumps(result,sort_keys=True,indent=2))
