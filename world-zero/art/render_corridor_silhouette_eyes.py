"""Matched exact V4/V5 native standing-eye art review."""
from argparse import ArgumentParser
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_broad_corridor_eyes as review
review.BASE='16b5ebc1c8595d6b26d3033f5e4f05e0c6e89483b237bf88ea016b8039f03889'
review.FULL='41850ef902fabff4d4a7724025c59e44319995e19a267d72e594305cb2cee55a'
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','candidate','client','out'):p.add_argument(k,type=Path)
    review.render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
