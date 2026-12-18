"""Render F014 model from actual Java item voxels and per-face atlas, not game."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_harmony_ribbon import run

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)!=2:
        raise SystemExit('Pass exact Wickglass ART.zip and an unused output directory')
    run(*map(Path,args),prefix='assets/origins_wickglass',asset_id='wickglass_lantern',
        art_name='Wickglass Lantern',family='F014',schema='origins/wickglass-lantern-art-candidate/1',
        review_schema='origins/wickglass-lantern-blender-review/1')
