"""Matched exact combined/landmark candidate native standing eyes, stock only."""
from argparse import ArgumentParser
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_early_corridor_eyes as prior
review=prior.review
review.BASE='26c2773e3a4fa7be5825e8bdd3032dbea3249d426052eaef13268988c0d14d1a'
review.FULL='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
review.stock.TOP['podzol']=('podzol_side','podzol_top','dirt')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','candidate','client','out'):p.add_argument(k,type=Path)
    review.render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
