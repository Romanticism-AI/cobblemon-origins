"""Matched exact V3/V4 standing-eye art review, offline stock textures."""
from argparse import ArgumentParser
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_broad_corridor_eyes as review
review.BASE='2dd379e9e8efa26bdab0bfa9ea1983d0e6e2df56b9a6fa55c7631cee8078b9eb'
review.FULL='16b5ebc1c8595d6b26d3033f5e4f05e0c6e89483b237bf88ea016b8039f03889'
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','candidate','client','out'):p.add_argument(k,type=Path)
    review.render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
