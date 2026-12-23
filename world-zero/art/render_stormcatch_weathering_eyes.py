"""Actual same-eye comparison of Stormcatch focused material weathering."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE)]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
OLD='774e98c31532b3ce0c2aaf3e5126b3a758844183069ba0e78e38d2383d514c1e'
NEW='75f6a1069066f1ade63de2c9ecd35e618306e99e26bd2466728b580d355a828c'
V4='8730bb8765c1ad7eb9960a88254cac2945db1331154367e4098af393f698b5fa'
V5='9eb0f87a281a54a290f62f867d1950fe95351023044865061705462671ea758d'
V6='4ac05523217dd39d6334a84ae5078ed21ee83f53d8d5116727ab75548b09b63b'
def render(before,after,client,out):
    scope=(h(before),h(after));assert scope in [(OLD,NEW),(NEW,V4),(V5,V6)] and h(client)==CLIENT;out.mkdir();r={'schema':'origins/stormcatch-focused-weathering-stock-eyes/1','before':scope[0],'archive':scope[1],'nativeClient':False,'visualApproval':False,'images':{}}
    cameras=[('Old Low Approach',(1728,70,300),(1744,74,301),80,22),('Stormcatch Gate Crest',(1740,73,300),(1802,65,280),110,19),('Silt Floor Walk',(1775,65,289),(1825,82,270),90,20)]
    if scope==(V5,V6):cameras=[('Stormcatch Rim Lower Approach',(1825,85,287),(1870,122,299),95,20),('Rim Foot Southern Spur',(1842,100,303),(1869,125,299),85,21),('Rim Foot Northern Spur',(1853,102,278),(1880,125,280),85,21)]
    for name,feet,aim,radius,lens in cameras:
        r['images'][name]={}
        for kind,a in [('before',before),('after',after)]:
            r['images'][name][kind]=draw(a,client,out,kind,name,feet,aim,radius,lens,plains_foliage_review=True)
    (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
