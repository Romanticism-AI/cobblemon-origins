"""Matched exact V2/V3 eye diagnosis of new corridor grade, not native client."""
from argparse import ArgumentParser
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_broad_corridor_eyes as review
review.BASE='76582ba2b946f2ea1f1703202e3daa57b1d1d71f556873cd2c3757f789c788ab'
review.FULL='2dd379e9e8efa26bdab0bfa9ea1983d0e6e2df56b9a6fa55c7631cee8078b9eb'
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','candidate','client','out'):p.add_argument(k,type=Path)
    review.render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
