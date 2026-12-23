"""Matched survey-path native stock views of the Ashen Crown fault floors."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
from ashen_crown_triple_fault import BASE,ANCHORS,read_local,solids
from verify_macro_late_landmarks import native_dry_graph,distances,ray
NEW='c3e31580d2968eb6ee908ff9be676c9842ab89fab9bf0b8dbd649064def6aa07'
CAMS={
    'Cinder Fault Survey Shoulder':((106,161,2148),(119,152,2153),True),
    'Obsidian Fault Survey Ridge':(ANCHORS[2],(147,156,2150),False),
    'Crown Fault Survey Ridge':(ANCHORS[3],(177,156,2157),False),
}
def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(BASE,NEW,CLIENT)
    out.mkdir();report={'schema':'origins/ashen-crown-triple-fault-stock-review/1','images':{},'nativeClient':False,'visualApproval':False}
    graphs={}
    for kind,p in (('before',before),('after',after)):
        with ZipFile(p) as arc:cells=solids(read_local(arc,100))
        graphs[kind]=cells,distances(native_dry_graph(cells),ANCHORS[1])
    for name,(feet,aim,clearRequired) in CAMS.items():
        report['images'][name]={}
        for kind,p in (('before',before),('after',after)):
            cells,d=graphs[kind];assert feet in d
            eye=F(2*feet[0]+1,2),F(feet[1]*100+162,100),F(2*feet[2]+1,2)
            hits=ray(cells,eye,tuple(F(v) for v in aim))
            if clearRequired:assert not hits,'known actual Cinder survey eye ray obscured'
            report['images'][name][kind]=draw(p,client,out,kind,name,feet,aim,radius=80,lens=24,allow_sea_lantern_frame=True)|{
                'actualStartSurveyAnchorDrySteps':d[feet],'actualClearNativeAimRay':not hits,
                'actualNativeAimRaySolidCells':hits,'nativeClipRadiusBlocks':80}
            (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')]
    main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
