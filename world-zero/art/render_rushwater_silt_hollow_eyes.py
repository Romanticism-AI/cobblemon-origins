"""Matched clear native freight-bank stock views of the Rushwater Silt Hollow."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
from rushwater_silt_hollow import BASE,ANCHORS,read_local,solids
from verify_macro_late_landmarks import native_dry_graph,distances,ray
NEW='f25c35e3a352ef0ad64f97a2e0e7c4703b06da8f0d2e56dd562efa2349ed9fcb'
FEET=(1035,64,658)
AIM=(1051,58,646)
def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(BASE,NEW,CLIENT)
    out.mkdir();report={'schema':'origins/rushwater-silt-hollow-stock-review/1','images':{},'nativeClient':False,'visualApproval':False}
    eye=F(2*FEET[0]+1,2),F(FEET[1]*100+162,100),F(2*FEET[2]+1,2)
    for kind,p in (('before',before),('after',after)):
        with ZipFile(p) as a:cells=solids(read_local(a,100))
        d=distances(native_dry_graph(cells),ANCHORS[0])
        assert d[FEET]==66 and not ray(cells,eye,tuple(F(v) for v in AIM)),'actual clear freight-bank stock camera changed'
        report['images'][kind]=draw(p,client,out,kind,'Rushwater Silt Hollow',FEET,AIM,radius=80,lens=25)|{
            'actualMacroBasinMarkerDrySteps':66,'actualClearNativeAimRay':True,'nativeClipRadiusBlocks':80}
        (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')]
    main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
