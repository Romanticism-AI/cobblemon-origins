"""Stock texture actual native Frostpine Kettle review, non-client."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE)]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
OLD='171ded9458a7d158fc3e749c95d86c459b7057a22a46f9ee2567a5444affe109'
NEW='77760d5b5e7d943138bd4c8fbf4ce0c09d345f0e2f881beabc297555ccc5189e'
V2='f00337ede9d3fc3a88fc22a3a556fbfec15f86f414b5267a7493f237fe2c5dd1'
V3='5832be2ec53f3526b9c772e4a966ad491626137d0f4ff7d3f8d6980e8317d917'
V4='b0ced0244dd19a85f66596243e2ded90bb7ccc403643b0e14695ed257830bf90'
V5='883395167d3746e479e57cdcf62d7f0c9b5aba1f83b7987591615e3e6f19b3b3'
V6='423d7b084f73f071ce6298def284929e5c2fa026f7146e7314f85eb2a17dc3eb'
def render(before,after,client,out):
    scope=(h(before),h(after));assert scope in[(OLD,NEW),(NEW,V2),(V2,V3),(V3,V4),(V4,V5),(V5,V6)]and h(client)==CLIENT;out.mkdir();r={'schema':'origins/frostpine-kettle-native-stock-eyes/1','before':scope[0],'archive':scope[1],'nativeClient':False,'visualApproval':False,'images':{}}
    if scope==(V3,V4):
        for name,feet,aim,radius,lens in [('Frostpine South Old Ledge',(-1667,98,-631),(-1663,101,-631),52,22),('Frostpine Old West Eaves',(-1738,102,-642),(-1740,104,-643),52,22)]:
            r['images'][name]={}
            for kind,a in [('before',before),('after',after)]:r['images'][name][kind]=draw(a,client,out,kind,name,feet,aim,radius,lens,plains_foliage_review=True)
        (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');return
    if scope in((NEW,V2),(V2,V3),(V4,V5),(V5,V6)):
        for name,feet,aim,radius,lens in [('Frostpine Kettle South Entry',(-1671,97,-633),(-1680,92,-671),80,21),('Frostpine Kettle Grove',(-1680,88,-690),(-1682,94,-706),72,21),('Frostpine Kettle Upper View',(-1671,97,-633),(-1690,102,-708),100,19)]:
            r['images'][name]={}
            for kind,a in [('before',before),('after',after)]:r['images'][name][kind]=draw(a,client,out,kind,name,feet,aim,radius,lens,plains_foliage_review=True)
        (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');return
    for kind,a in [('before',before),('after',after)]:
        name='Frostpine Kettle South Entry';r['images'].setdefault(name,{})[kind]=draw(a,client,out,kind,name,(-1671,97,-633),(-1680,92,-671),80,21,plains_foliage_review=True)
    for name,feet,aim,radius,lens in [('Frostpine Kettle Grove',(-1680,88,-690),(-1682,94,-706),72,21),('Frostpine Kettle Upper View',(-1671,97,-633),(-1690,102,-708),100,19)]:
        r['images'][name]=draw(after,client,out,'after',name,feet,aim,radius,lens,plains_foliage_review=True)
    (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
