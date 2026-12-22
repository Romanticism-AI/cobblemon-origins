"""Matched early native standing gate eyes, offline official texture block preview."""
from argparse import ArgumentParser
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_broad_corridor_eyes as review
from early_corridor_landform_infill import BASE,SITES
review.BASE=BASE;review.SITES=SITES;review.FULL='723e9b1b9cd8981648bf96be22c3784fb0a1f083b83a43361fa53929ac586a3a';review.stock.DIRECT|={'diorite','quartz_block','cut_copper','stone_bricks'}
review.CAMERAS={'articuno':((-1610,-735,-1445,-575),(-1490,97,-685)),'zapdos':((1110,450,1305,620),(1240,66,560)),'moltres':((-1815,1000,-1650,1160),(-1710,89,1090))}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','candidate','client','out'):p.add_argument(k,type=Path)
    review.render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
