"""Stock texture actual native Kilnfall review (not a Minecraft client)."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE)]
from render_main_route_rock_relief_eyes import draw,h,CLIENT
OLD='4ac05523217dd39d6334a84ae5078ed21ee83f53d8d5116727ab75548b09b63b'
NEW='09aadb011aa5f92e9399a75eaa9b65c75854cf90f9297440cc3ad6becd940add'
V2='ead20485acc42ab74ee467123eb22c55a017fa9b34b40df823f90a2dc1f11ef6'
V3='c5eb2d54c5b88a6439b952f18555d540c541a3d32a437d883ec0e3f434f5e3da'
V4='a55ba20164135a1e794c397fe14fb7e04952eaf36d3801b6ba6b07837938b360'
V5='41f5593a4fe146e934207d73844ddb5525378b156f54a610406b430e64547e8d'
V6='fb1915b3988cb5299528cadbf901aaf0f63f650ae11e851bc526bcd981eefcd5'
V7='171ded9458a7d158fc3e749c95d86c459b7057a22a46f9ee2567a5444affe109'
def render(before,after,client,out):
    scope=(h(before),h(after));assert scope in[(OLD,NEW),(NEW,V2),(V2,V3),(V3,V4),(V4,V5),(V5,V6),(V6,V7)]and h(client)==CLIENT;out.mkdir();r={'schema':'origins/kilnfall-native-stock-eyes/1','before':scope[0],'archive':scope[1],'nativeClient':False,'visualApproval':False,'images':{}}
    if scope==(V6,V7):
        for name,feet,aim,radius,lens in [('Kilnfall Gate Crest',(-1377,112,1908),(-1400,95,1850),110,21),('Western Basalt Escarpment',(-1430,100,1840),(-1441,112,1818),85,24),('Blackglass Basalt Approach',(-1400,94,1854),(-1440,110,1818),95,20)]:
            r['images'][name]={}
            for kind,a in [('before',before),('after',after)]:r['images'][name][kind]=draw(a,client,out,kind,name,feet,aim,radius,lens,plains_foliage_review=True)
        (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');return
    if scope in((V3,V4),(V4,V5),(V5,V6)):
        cameras=[('Kilnfall Gate Crest',(-1377,112,1908),(-1400,95,1850),100,21),('Kilnfall Ash Drain',(-1400,94,1854),(-1408,100,1876),85,20)]
        if scope==(V5,V6):cameras.append(('Settling East Flow Lobe',(-1400,94,1854),(-1367,101,1831),95,21))
        for name,feet,aim,radius,lens in cameras:
            r['images'][name]={}
            for kind,a in [('before',before),('after',after)]:r['images'][name][kind]=draw(a,client,out,kind,name,feet,aim,radius,lens,plains_foliage_review=True)
        (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');return
    if scope==(V2,V3):
        for name,feet,aim,radius,lens in [('Blackglass South Approach',(-1370,108,1918),(-1379,111,1907),90,22),('Kilnfall Gate Crest',(-1377,112,1908),(-1400,95,1850),100,21)]:
            r['images'][name]={}
            for kind,a in [('before',before),('after',after)]:r['images'][name][kind]=draw(a,client,out,kind,name,feet,aim,radius,lens,plains_foliage_review=True)
        (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');return
    if scope==(NEW,V2):
        for name,feet,aim,radius,lens in [('Settling Works South Mouth',(-1400,94,1854),(-1400,99,1835),85,22),('Settling West Retaining Wall',(-1407,95,1850),(-1401,99,1835),85,23),('Settling Sluice Throat',(-1400,94,1848),(-1400,98,1835),80,24)]:
            r['images'][name]={}
            for kind,a in [('before',before),('after',after)]:r['images'][name][kind]=draw(a,client,out,kind,name,feet,aim,radius,lens,plains_foliage_review=True)
        (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');return
    for kind,a in [('before',before),('after',after)]:
        name='Blackglass South Approach';r['images'].setdefault(name,{})[kind]=draw(a,client,out,kind,name,(-1370,108,1918),(-1379,111,1907),90,22,plains_foliage_review=True)
    for name,feet,aim,radius,lens in [('Kilnfall Gate Crest',(-1377,112,1908),(-1400,95,1850),100,21),('Settling Works Floor',(-1400,94,1854),(-1394,99,1835),90,21)]:
        r['images'][name]=draw(after,client,out,'after',name,feet,aim,radius,lens,plains_foliage_review=True)
    (out/'Stock-Eyes.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('before','after','client','out'):p.add_argument(k,type=Path)
    render(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
