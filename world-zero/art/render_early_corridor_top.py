"""Exact early landform top comparison, actual native occupancy and stock mean textures."""
from argparse import ArgumentParser
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_broad_corridor_top_compare as review
from early_corridor_landform_infill import BASE,SITES
review.BASE=BASE;review.SITES=SITES;review.FULL='723e9b1b9cd8981648bf96be22c3784fb0a1f083b83a43361fa53929ac586a3a'
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','client','out'):p.add_argument(k,type=Path)
    review.render(**vars(p.parse_args()))
