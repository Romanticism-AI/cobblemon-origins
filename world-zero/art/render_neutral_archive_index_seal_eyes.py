"""Actual e549 vs separate native Index Seal sculptural candidate, matched stock eyes."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE)]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
from verify_neutral_archive_parallel_approaches import BASE
NEW='3a70d19ea920d503ca381f6b2009ddf706b4f55ebe591d2f860068f421438c5b'
def render(before,after,client,out):
    assert (h(before),h(after),h(client))==(BASE,NEW,CLIENT)
    out.mkdir()
    views={'Court Approach':((34,82,-14),(42,85,-5),65,20),'Exterior Portico':((42,81,17),(42,86,0),65,23),'Broken Index Tablet':((42,82,3),(42,86,-6),50,20)}
    r={'schema':'origins/neutral-archive-index-seal-stock-eyes/1','before':BASE,'archive':NEW,'nativeClient':False,'visualApproval':False,'images':{}}
    for name,(feet,aim,radius,lens) in views.items():
        r['images'][name]={}
        for kind,p in [('before',before),('after',after)]:
            r['images'][name][kind]=draw(p,client,out,kind,name,feet,aim,radius,lens,plains_foliage_review=True)
    (out/'Stock-Eyes.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
