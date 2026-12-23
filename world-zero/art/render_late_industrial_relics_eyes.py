"""Two actual district-reachable native stock views, before and after industrial structures/geology."""
from pathlib import Path
from argparse import ArgumentParser
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_main_route_rock_relief_eyes import draw,h,CLIENT,stock
OLD='7fa68850894d07093bd275c4842ba9dd2e83a494d2a0055b8649b759c1ea846a'
NEW='e2c7b1f2c7a56ba54519541747c7ceca792c2deccade43251b57167df6c59f3f'
CAMS={'Fulgar Storm Wheel':((2295,95,251),(2315,105,251)),'Blackglass Furnace Stack':((-1165,121,2112),(-1152,132,2128))}
def main(before,after,client,out):
 assert (h(before),h(after),h(client))==(OLD,NEW,CLIENT)
 out.mkdir();report={'schema':'origins/industrial-relics-stock-eyes/1','images':{},'nativeClient':False,'visualApproval':False}
 for name,(feet,aim) in CAMS.items():
  report['images'][name]={}
  for kind,archive in [('before',before),('after',after)]:
   report['images'][name][kind]=draw(archive,client,out,kind,name,feet,aim)
   (out/'Stock-Eyes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
 p=ArgumentParser();[p.add_argument(k,type=Path) for k in ('before','after','client','out')];main(**vars(p.parse_args(sys.argv[sys.argv.index('--')+1:])))
