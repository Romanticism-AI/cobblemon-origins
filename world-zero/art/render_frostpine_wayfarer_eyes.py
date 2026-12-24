"""Stock-textured exact new OFF shelter exterior/interior views (not client)."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from render_main_route_rock_relief_eyes import draw,h,CLIENT
OLD='423d7b084f73f071ce6298def284929e5c2fa026f7146e7314f85eb2a17dc3eb'
NEW='3a6233531c29778a57119169b3b6aaa2b14f95638524ac0ebdb48da7e8e31859'
def render(before,after,client,out):
    assert (h(before),h(after),h(client))==(OLD,NEW,CLIENT);out.mkdir()
    r={'schema':'origins/frostpine-wayfarer-shelter-stock-eyes/1','before':OLD,'archive':NEW,'nativeClient':False,'visualApproval':False,'images':{}}
    for name,feet,aim,lens in [('Wayfarers Rest Trailward',(-1680,85,-655),(-1693,88,-660),21),('Wayfarers Rest Entrance',(-1684,85,-660),(-1693,87,-660),19),('Wayfarers Rest Interior',(-1695,84,-659),(-1689,85,-660),19)]:
        r['images'][name]={}
        for kind,a in [('before',before),('after',after)]:
            r['images'][name][kind]=draw(a,client,out,kind,name,feet,aim,42,lens,plains_foliage_review=True)
    (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
