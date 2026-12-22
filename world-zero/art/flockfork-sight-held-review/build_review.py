"""Original F027 held relic study; retain chosen flat artwork and no selector."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'regional-tier1-weapon-models'))
import build as b
CHOICES='67173f6b916e718f167a89cae710507053d60e41124f5275122df3cfe62d1023'
ICON='afbbe3d5cadd188561d06dd56767a20bb82388f746742bb11c17a4dec67ab095'
RAW_ICON='fee84d5ef33e3b0754ab0512b82b7b7f130c6f36974ad34442276c5eeac9387b'
ID='origins_signature:f027/flockfork_sight'
PAL={'wood':('51443d','7b6b55','9d9076','c5bba0'),'metal':('40434c','686b71','898b8b','b4b4a9'),'cloth':('5a554c','877a64','b7a98b','d3c8ad'),'gem':('8a673f','b28a4f','d3af63','f4d48d'),'gemdark':('635342','8b765c','ab9475','c5b196'),'gemlight':('ada184','c8bfa4','e2d6b6','fff0ce')}
NS='origins_flockfork_held_review'
sha=lambda r:sha256(r).hexdigest()
def build(out):
 parent=HERE.parent/'stage33_signature_pack_review';c=(parent/'choices.json').read_bytes();i=(parent/'flockfork_hand32.json').read_bytes();b.need(sha(c)==CHOICES and sha(i)==ICON,'exact reviewed signature sources')
 row=next(r for r in json.loads(c)['items'] if r['identity']==ID);b.need(row['label']=='Flockfork Sight' and row['mode']=='flat' and row['inventoryRGBA']==RAW_ICON,'original flat choice retained')
 raw=(HERE/'geometry.json').read_bytes();s=json.loads(raw);b.need(s['identity']==ID and s['label']==row['label'],'exact title');b.PAL['flockfork']=PAL
 bb,game,tex=b.build(s);slug=ID.split('/')[1];ref=NS+':item/'+slug;game['textures']={'0':ref,'particle':ref};bb['textures'][0]['namespace']=NS
 p=out/slug;p.mkdir(exist_ok=False,parents=True);(p/(slug+'.bbmodel')).write_text(json.dumps(bb,indent=2)+'\n');(p/(slug+'.json')).write_text(json.dumps(game,indent=2)+'\n');(p/(slug+'.png')).write_bytes(tex)
 proof={'schema':'origins/flockfork-sight-held-review/1','mounted':False,'customModelDataAssigned':False,'nativeClientVerified':False,'visualApproval':False,'originalFlatChoiceRetained':True,'flatRGBA':RAW_ICON,'choicesSHA256':CHOICES,'geometrySHA256':sha(raw),'models':{ID:{'namedCuboids':len(game['elements']),'files':{f.name:sha(f.read_bytes()) for f in sorted(p.iterdir())}}}}
 (out/'Review-Only.json').write_text(json.dumps(proof,indent=2)+'\n');return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);print(json.dumps(build(p.parse_args().out),indent=2))
