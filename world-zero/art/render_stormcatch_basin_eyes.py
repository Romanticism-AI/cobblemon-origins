"""Actual stock eye-level Stormcatch approach, new crest and Siltwatch gauge."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE)]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
OLD='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
NEW='e1d04ca50b9304aba5e82cff28a41e01e821a30969e49f7f3ddb3bb31bfe3501'
V2='774e98c31532b3ce0c2aaf3e5126b3a758844183069ba0e78e38d2383d514c1e'
def render(before,after,client,out):
    scope=h(after);assert h(before)==OLD and scope in (NEW,V2) and h(client)==CLIENT;out.mkdir()
    r={'schema':'origins/stormcatch-basin-stock-eyes/1','before':OLD,'archive':scope,'nativeClient':False,'visualApproval':False,'images':{}}
    r['images']['Old Low Approach']={}
    for kind,a in [('before',before),('after',after)]:
        r['images']['Old Low Approach'][kind]=draw(a,client,out,kind,'Old Low Approach',(1728,70,300),(1744,74,301),80,22,plains_foliage_review=True)
    for label,feet,aim,radius,lens in [('Stormcatch Gate Crest',(1740,73,300),(1802,65,280),110,19),('Siltwatch Gauge House',(1820,68,143),(1826,74,132),80,23)]:
        r['images'][label]={'after':draw(after,client,out,'after',label,feet,aim,radius,lens,plains_foliage_review=True)}
    (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
