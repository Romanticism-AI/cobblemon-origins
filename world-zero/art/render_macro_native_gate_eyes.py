"""Matched native old/new macro eyes at actual early central-side and late gates."""
from argparse import ArgumentParser
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_broad_corridor_eyes as review
review.BASE='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
review.FULL='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39'
SITES={'articuno-central':((-455,95,-341),(-508,91,-378)), 'zapdos-central':((289,69,-123),(324,75,-160)), 'moltres-central':((-270,86,389),(-233,88,427)),
'articuno-late':((-913,168,-2467),(-960,164,-2484)), 'zapdos-late':((1954,139,-894),(2007,149,-929)), 'moltres-late':((-1,154,2161),(72,156,2163))}
review.SITES={k:{'eye':a} for k,(a,b) in SITES.items()};review.CAMERAS={}
for k,(a,b) in SITES.items():
    x,y,z=a;review.CAMERAS[k]=((x-140,z-130,x+140,z+130),b)
review.stock.DIRECT|={'stone_bricks','tuff_bricks','cobbled_deepslate','deepslate_bricks','diorite','bedrock','obsidian','polished_granite','polished_diorite','copper_block','sea_lantern'};review.stock.TOP['podzol']=('podzol_side','podzol_top','dirt')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','candidate','client','out'):p.add_argument(k,type=Path)
    review.render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
