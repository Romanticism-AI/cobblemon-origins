"""Strict exact V4 official native region decoder; no server boot."""
from argparse import ArgumentParser
from pathlib import Path
import json
import verify_broad_corridor_native_codec as review
review.FULL='16b5ebc1c8595d6b26d3033f5e4f05e0c6e89483b237bf88ea016b8039f03889'
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='java')
    print(json.dumps(review.audit(**vars(p.parse_args())),sort_keys=True))
