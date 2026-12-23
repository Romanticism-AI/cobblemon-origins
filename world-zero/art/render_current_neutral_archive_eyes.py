"""Stock-texture raw e549 Archive route/arrival viewpoints; not a native screenshot."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE)]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
from verify_neutral_archive_parallel_approaches import BASE

def render(candidate,client,out):
    assert (h(candidate),h(client))==(BASE,CLIENT)
    out.mkdir()
    views={'Court Approach':((34,82,-14),(42,85,-5),65,23),'Exterior Portico':((42,81,17),(42,86,0),65,23),'Broken Index Tablet':((42,82,3),(42,86,-6),50,25)}
    r={'schema':'origins/current-neutral-archive-eyes/1','archive':BASE,'nativeClient':False,'visualApproval':False,'images':{}}
    for name,(feet,aim,radius,lens) in views.items():
        r['images'][name]=draw(candidate,client,out,'current',name,feet,aim,radius,lens)
    (out/'Stock-Eyes.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('candidate','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
