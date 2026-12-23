"""Actual dry survey and upper withdrawal stock views of the broad basalt shoulder."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
from outwash_basalt_shoulder import BASE,X,Z,BED,OBS,WEST,HOME,wide,solids
from verify_macro_late_landmarks import native_dry_graph,distances,ray
NEW='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
CAMS={'Rhyhorn Dry Observation':(OBS,(BED[0],BED[1],BED[2]),290),
      'Basalt Shoulder Western Return':(WEST,(X,95,Z),320)}
def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(BASE,NEW,CLIENT)
    out.mkdir();report={'schema':'origins/outwash-basalt-shoulder-stock-review/1','images':{},'nativeClient':False,'nativeSpeciesInserted':False,'visualApproval':False}
    graphs={}
    for k,p in (('before',before),('after',after)):
        with ZipFile(p) as a:cells=solids(wide(a,X,Z,160))
        graphs[k]=cells,distances(native_dry_graph(cells),HOME)
    for name,(feet,aim,steps) in CAMS.items():
        report['images'][name]={}
        for kind,p in (('before',before),('after',after)):
            cells,d=graphs[kind];assert d[feet]==steps
            eye=F(2*feet[0]+1,2),F(feet[1]*100+162,100),F(2*feet[2]+1,2)
            hits=ray(cells,eye,tuple(F(v) for v in aim))
            report['images'][name][kind]=draw(p,client,out,kind,name,feet,aim,radius=80,lens=24)|{
                'actualHomeDrySteps':d[feet],'actualNativeAimRaySolidCells':hits,'nativeClipRadiusBlocks':80}
            (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')]
    main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
