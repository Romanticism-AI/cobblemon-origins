"""Actual native wayside architecture block-top/standing stock review."""
from pathlib import Path
from argparse import ArgumentParser
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_main_route_rock_relief_eyes import draw,h,CLIENT
OLD='0cc26f1ab3a2119ea352cf1cbcd108430c03b06fccf23ae2079410e32630693f'
NEW='2c55a2ad95827b8b003d1d839afe2b91d1da43ea9a71c95d2e39119381db82af'
CAMS={'Frostpine Survey Cairn':((-1201,116,-500),(-1194,120,-510)),'Raincut Flood Gauge':((694,76,344),(697,81,356)),'Cinder Bend Kiln':((-902,102,646),(-913,104,650))}
def main(before,after,client,out):
    assert (h(before),h(after),h(client))==(OLD,NEW,CLIENT)
    out.mkdir();report={'schema':'origins/wayside-utility-ruins-stock-eyes/1','images':{},'nativeClient':False,'visualApproval':False}
    for name,(feet,aim) in CAMS.items():
        report['images'][name]={}
        for kind,p in [('before',before),('after',after)]:
            report['images'][name][kind]=draw(p,client,out,kind,name,feet,aim)
            (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
 p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')];main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
