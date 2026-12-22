"""Matched V4/V5 standing eyes advanced along actual dry entry, offline only."""
from argparse import ArgumentParser
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_broad_corridor_eyes as review
review.stock.DIRECT|={'diorite'}
review.BASE='16b5ebc1c8595d6b26d3033f5e4f05e0c6e89483b237bf88ea016b8039f03889'
review.FULL='41850ef902fabff4d4a7724025c59e44319995e19a267d72e594305cb2cee55a'
# Actual V4 newly-visible native dry targets, not free camera coordinates.
EYES={'articuno':(-2020,100,-1361),'zapdos':(2255,103,448),'moltres':(-2096,89,1447)}
TARGETS={'articuno':(-1905,96,-1375),'zapdos':(2140,110,430),'moltres':(-2160,90,1455)}
for r,p in EYES.items():
    x,y,z=p;review.SITES[r]['eye']=p;review.CAMERAS[r]=((x-155,z-105,x+155,z+105),TARGETS[r])
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','candidate','client','out'):p.add_argument(k,type=Path)
    review.render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
