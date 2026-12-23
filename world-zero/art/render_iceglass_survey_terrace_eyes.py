"""Actual dry feet stock-texture views of Iceglass Survey Terrace (not Minecraft screenshots)."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'continental'),str(HERE.parent/'platform'),str(HERE.parent/'qa')]
from render_iceglass_lamp_shaped_roof import MODEL_PINS,native_shapes,shape_mesh
from render_main_route_rock_relief_eyes import draw,mesh,stock,CLIENT,h
from iceglass_survey_terrace import BASE,ENTRY,LOOK,X,Z
from iceglass_lamp_house import wide,DUNGEON
from main_route_rock_relief import solids
from verify_macro_late_landmarks import native_dry_graph,distances
NEW='1b8020bc88f8ba2a5a82f25c1caea15b1664a233809c815b016f09dc220223b3'
CAMS={
    'Relay North Shoulder':((X-4,129,Z-4),(X-1,127,Z-14),('before','after'),56,23),
    'Opposite Iceglass Bank':((X+17,124,Z-16),(X,123,Z-14),('before','after'),76,28),
    'Survey Lookout':(LOOK,(X-20,128,Z-25),('after',),96,25),
}

def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(BASE,NEW,CLIENT)
    out.mkdir();report={'schema':'origins/iceglass-survey-terrace-stock-eyes/1','images':{},
                       'nativeStockGeometryModelHashes':MODEL_PINS,'nativeClient':False,'visualApproval':False}
    with ZipFile(client) as a:
        for n,s in MODEL_PINS.items():assert sha256(a.read('assets/minecraft/'+n+'.json')).hexdigest()==s
    stock.DIRECT|={'spruce_planks','dark_oak_planks','stone_bricks'}
    original=mesh.create_mesh
    archives={'before':before,'after':after};routes={}
    for k,p in archives.items():
        with ZipFile(p) as a:routes[k]=distances(native_dry_graph(solids(wide(a))),DUNGEON)
    for name,(feet,aim,kinds,radius,lens) in CAMS.items():
        report['images'][name]={}
        for kind in kinds:
            arc=archives[kind];assert feet in routes[kind],'native camera not reached from signed dungeon'
            states=native_shapes(arc,True);stats={}
            def render_mesh(blocks,ref):
                n=original(blocks,ref)
                c,half=shape_mesh(states,blocks,ref)
                stats.update({'exactNativePartialShapeCount':len(states),'actualPartialHalfCells':half,
                              'actualExposedPartialHalfFaces':sum(c.values())})
                n.update(c);return n
            mesh.create_mesh=render_mesh
            try:report['images'][name][kind]=draw(arc,client,out,kind,name,feet,aim,radius=radius,lens=lens)|stats|{'actualDungeonDrySteps':routes[kind][feet],'nativeClipRadiusBlocks':radius,'offlineLens':lens}
            finally:mesh.create_mesh=original
            (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')]
    main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
