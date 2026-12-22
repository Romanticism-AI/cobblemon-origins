"""Actual dry early landmark candidate interior standing-eye review."""
from argparse import ArgumentParser
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_early_corridor_walkthrough as review
review.FULL='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
review.stock.TOP['podzol']=('podzol_side','podzol_top','dirt');review.stock.DIRECT|={'copper_block','tuff_bricks','stone_bricks'}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('candidate','client','out'):p.add_argument(k,type=Path)
    review.render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
