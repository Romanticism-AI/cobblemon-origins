"""Two actual old route dry cameras: Iceglass relay architecture, stock offline."""
from pathlib import Path
from argparse import ArgumentParser
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_main_route_rock_relief_eyes import draw,h,CLIENT,stock
from PIL import Image
from zipfile import ZipFile
from io import BytesIO
from hashlib import sha256
ANIM={'sea_lantern':'e6c54c1ecf81210c94e95d629e4d61b8424075425bb574c635504d2e0b96f59c','magma':'94d559da1a3229eb012789f2e1adff24de1d4b17523eed94ed5d690f2a9909ad'}
FRAMES={}
ORIGINAL=stock.verified_pngs
def native_preview_pngs(jar,names):
    assert h(jar)==CLIENT
    yield from ORIGINAL(jar,set(names)-ANIM.keys())
    with ZipFile(jar) as source:
        for name in sorted(set(names)&ANIM.keys()):
            raw=source.read('assets/minecraft/textures/block/'+name+'.png')
            assert sha256(raw).hexdigest()==ANIM[name]
            im=Image.open(BytesIO(raw));assert im.width==16 and im.height%16==0
            frame=im.crop((0,0,16,16));out=BytesIO();frame.save(out,format='PNG');png=out.getvalue()
            FRAMES[name]={'exactAnimatedTextureSha256':ANIM[name],'stockFrameIndex':0,'extractedFrameSha256':sha256(png).hexdigest()}
            yield name,png
stock.verified_pngs=native_preview_pngs
OLD='c2e4371ea160c6176a7faffd52f02e732237e6dc554cc6625f75d71c3d936637'
NEW='a355ec602d4ca1fd155046fe7ddf79977b0d0e6279a168689aee42d38f88e551'
CAMS={'Iceglass Lamp House Southwest':((-1501,132,-1928),(-1478,139,-1939)),
      'Iceglass Lamp House East Beacon':((-1467,142,-1922),(-1478,139,-1938))}
def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(OLD,NEW,CLIENT)
    out.mkdir();report={'schema':'origins/iceglass-lamp-house-stock-eyes/1','images':{},'animatedStockFrames':FRAMES,'nativeClient':False,'visualApproval':False}
    for name,(feet,aim) in CAMS.items():
        report['images'][name]={}
        for kind,archive in [('before',before),('after',after)]:
            report['images'][name][kind]=draw(archive,client,out,kind,name,feet,aim)
            (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
 p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')];main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
