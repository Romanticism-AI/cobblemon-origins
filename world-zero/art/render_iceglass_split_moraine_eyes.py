"""Matched actual survey-terrace stock views of two filled glacial troughs."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_main_route_rock_relief_eyes import draw,h,CLIENT,mesh
from render_iceglass_lamp_shaped_roof import native_shapes,shape_mesh
from iceglass_split_moraine import BASE,X,Z,LOOK,DUNGEON,wide,solids
from verify_macro_late_landmarks import native_dry_graph,distances,ray
NEW='422979297de4a5b9033ef426e78f8fdb26d3f4b26614c767e3e01f407fcd9812'
CAMS={'West Moraine from Survey Terrace':(X-31,110,Z-12),'North Moraine from Survey Terrace':(X-25,109,Z-45)}
def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(BASE,NEW,CLIENT)
    out.mkdir();report={'schema':'origins/iceglass-split-moraine-stock-review/1','images':{},'nativeClient':False,'visualApproval':False}
    original=mesh.create_mesh;graphs={}
    for k,p in (('before',before),('after',after)):
        with ZipFile(p) as a:graphs[k]=solids(wide(a,100))
        d=distances(native_dry_graph(graphs[k]),DUNGEON);assert d[LOOK]==86
    eye=F(2*LOOK[0]+1,2),F(LOOK[1]*100+162,100),F(2*LOOK[2]+1,2)
    for name,aim in CAMS.items():
        report['images'][name]={}
        for kind,archive in (('before',before),('after',after)):
            assert not ray(graphs[kind],eye,tuple(F(v) for v in aim)),'actual matched survey view obstructed'
            states=native_shapes(archive,True);stats={}
            def render_mesh(blocks,ref):
                n=original(blocks,ref);p,half=shape_mesh(states,blocks,ref);n.update(p)
                stats.update({'exactNativePartialShapeCount':len(states),'actualPartialHalfCells':half,'actualExposedPartialHalfFaces':sum(p.values())})
                return n
            mesh.create_mesh=render_mesh
            try:report['images'][name][kind]=draw(archive,client,out,kind,name,LOOK,aim,radius=96,lens=27)|stats|{'actualDungeonDrySteps':86,'actualClearNativeEyeRay':True,'nativeClipRadiusBlocks':96}
            finally:mesh.create_mesh=original
            (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')]
    main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
