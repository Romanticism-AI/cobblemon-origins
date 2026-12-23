"""Actual prior and rear-depth stock-texture views from dry district routes."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
from late_industrial_depth import BASE,ANCHORS,SITES,wide,solids,native_dry_graph,distances
from verify_macro_late_landmarks import ray
NEW='59071a7ab035fc3bc0faaf327e692ed080007e3f0da135375c695fa050e76525'
CAMS={
    'Fulgar Storm Wheel - Front':('Fulgar Storm Wheel',(2295,95,251),(2315,105,251)),
    'Fulgar Storm Wheel - Rear Quarter':('Fulgar Storm Wheel',(2329,101,264),(2318,106,251)),
    'Blackglass Furnace Stack - Front':('Blackglass Furnace Stack',(-1165,121,2112),(-1152,132,2128)),
    'Blackglass Furnace Stack - Rear Quarter':('Blackglass Furnace Stack',(-1149,127,2143),(-1150,132,2128)),
}

def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(BASE,NEW,CLIENT)
    out.mkdir();report={'schema':'origins/industrial-depth-stock-review/1','images':{},
                       'nativeClient':False,'visualApproval':False}
    for label,(name,feet,aim) in CAMS.items():
        report['images'][label]={}
        _,(x,y,z),*_=SITES[name];anchor=ANCHORS[name][0]
        for kind,archive in (('before',before),('after',after)):
            with ZipFile(archive) as a:cells=solids(wide(a,x,z))
            d=distances(native_dry_graph(cells),anchor);assert feet in d,'native stock camera not district reachable'
            eye=F(2*feet[0]+1,2),F(feet[1]*100+162,100),F(2*feet[2]+1,2)
            hits=ray(cells,eye,tuple(F(v) for v in aim))
            if 'Rear Quarter' in label:
                assert all(x-2<=X<=x+6 and abs(Z-z)<=7 and Y>=y+3 for X,Y,Z in hits),'rear camera obscured by unrelated terrain'
            report['images'][label][kind]=draw(archive,client,out,kind,label,feet,aim,radius=64,lens=27)|{
                'actualDungeonDrySteps':d[feet],'aimRayNativeSolidCells':hits,'nativeClipRadiusBlocks':64,'offlineLens':27}
            (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')]
    main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
