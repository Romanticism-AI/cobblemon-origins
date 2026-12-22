"""Strict exact graded candidate official native decoder; never boots server."""
from argparse import ArgumentParser
from pathlib import Path
import json
import verify_broad_corridor_native_codec as review
review.FULL='2dd379e9e8efa26bdab0bfa9ea1983d0e6e2df56b9a6fa55c7631cee8078b9eb'
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--server-jar',type=Path,required=True);p.add_argument('--java',default='java')
    print(json.dumps(review.audit(**vars(p.parse_args())),sort_keys=True))
