"""Strict exact V5 official native region decoder; no server boot."""
from argparse import ArgumentParser
from pathlib import Path
import json
import verify_broad_corridor_native_codec as review
review.FULL='41850ef902fabff4d4a7724025c59e44319995e19a267d72e594305cb2cee55a'
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='java')
    print(json.dumps(review.audit(**vars(p.parse_args())),sort_keys=True))
