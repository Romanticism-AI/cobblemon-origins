"""Matched actual dry-body/observer eyes and static stock source water."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
from reedlock_sedge_backswale import BASE,X,Y,Z,BED,OBS,OLD_OBS,wide,solids,REEDLOCK_SEDGE_SOURCES
from verify_macro_late_landmarks import native_dry_graph,distances
NEW='2a95a0d11ff73050363764950ae8e59983b89a59aee0b5ff27175d1d448fd905'
CAMS={'Sedge Observation Bank':OBS,'Sedge Dry Landing':BED}
def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(BASE,NEW,CLIENT)
    out.mkdir();report={'schema':'origins/reedlock-sedge-backswale-stock-review/1','images':{},'nativeClient':False,
                       'liveWaterSimulation':False,'nativeSpeciesInserted':False,'visualApproval':False}
    graph={}
    for kind,p in (('before',before),('after',after)):
        with ZipFile(p) as a:r=wide(a,X,Z,80)
        wet={q for q,s in r.items() if s['Name']=='minecraft:water'}
        assert wet==(REEDLOCK_SEDGE_SOURCES if kind=='after' else set())
        graph[kind]=distances(native_dry_graph(solids(r)),OLD_OBS)
    for name,feet in CAMS.items():
        report['images'][name]={}
        for kind,p in (('before',before),('after',after)):
            d=graph[kind];assert d[feet]==(40 if feet==OBS else 48)
            row=draw(p,client,out,kind,name,feet,(X,Y+1,Z),radius=64,lens=21,static_water_review=True)
            if kind=='after':
                assert row['staticWaterReview']['actualStaticSourceColumns']==100 and row['staticWaterReview']['actualSourceCells']==156
            else:assert row['staticWaterReview'] is None
            report['images'][name][kind]=row|{'actualPriorF062ObserverDrySteps':d[feet]}
            (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')]
    main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
