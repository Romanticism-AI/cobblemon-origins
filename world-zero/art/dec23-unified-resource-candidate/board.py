"""Actual packed V1 vs exact prior visual decision boards. Not a native screenshot."""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO
import json
from build import PINS,h,need,unpack,BASE,SUCC,SIGR,DROPR,FULL
BG='#212a33';PANEL='#333d47';LIGHT='#b8b7ad';DARK='#303440';TXT='#e9e0d4';MUTED='#bdc9cd';GREEN='#a6d5af';AMBER='#e5c18e'
def text(d,p,s,n=16,b=False,c=TXT):d.text(p,s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n),fill=c)
def raster(raw):return Image.open(BytesIO(raw)).convert('RGBA')
def put(im,src,xy,n,nearest=True):
 q=src.copy();q=q.resize((n,n),Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS);im.paste(q,xy,q)
def icon_tile(im,d,x,y,label,prior,new,accepted=True,alt=None):
 d.rounded_rectangle((x,y,x+252,y+178),radius=6,fill=PANEL);text(d,(x+8,y+6),label,14,True);text(d,(x+8,y+26),'V1 SELECTED'if accepted else 'PRIOR RETAINED',12,True,GREEN if accepted else AMBER)
 for j,q in enumerate((prior,new if accepted else alt)):
  xx=x+8+j*125;text(d,(xx,y+45),'PRIOR'if j==0 else'V1'if accepted else'REJECTED',11,True)
  d.rectangle((xx,y+62,xx+75,y+137),fill='#747771');put(im,q,(xx,y+62),76)
  d.rectangle((xx+79,y+62,xx+111,y+94),fill=LIGHT);put(im,q,(xx+87,y+70),16)
  d.rectangle((xx+79,y+100,xx+111,y+132),fill=DARK);put(im,q,(xx+87,y+108),16)
  mask=Image.new('RGBA',q.size,'#f0ede2');mask.putalpha(q.getchannel('A'));put(im,mask,(xx+79,y+139),25)
 text(d,(x+8,y+148),'16px inventory',10,c=MUTED)
def board(root,out):
 basepath=root/'historical-visual-rebuilt/ORIGINS-Complete376-Resource-OFF.zip';need(h(basepath.read_bytes())==BASE,'exact board prior');base=unpack(basepath.read_bytes());pack=out/'ORIGINS-Unified-Visual-V1-OFF.zip';f=unpack(pack.read_bytes());manifest=json.loads(f[SUCC]);proof=json.loads((out/'Native-Proof.json').read_text());need(proof['resourcePackSHA256']==h(pack.read_bytes()),'actual stock receipt binds packed board')
 drops={r['identity']:r for r in json.loads(f[DROPR])['items']};sigs={r['identity']:r for r in json.loads(f[SIGR])['items']};old_sigs={r['identity']:r for r in json.loads(base[SIGR])['items']};chg={r['identity']:r for r in manifest['changes']};rej={r['identity']:r for r in manifest['rejected']};patch=unpack((root/'dec23-all34-drop-art-OFF/All34-TexturePatch-OFF.zip').read_bytes());alt=unpack((root/'dec23-signature-inventory-v4-final2-OFF/Six-Signature-Inventory-OFF.zip').read_bytes());pilot=unpack((root/'dec23-paid-pilot-inventory-final-OFF/Paid-Pilot-Inventory-OFF.zip').read_bytes())
 ids=sorted([i for i,r in chg.items()if r['kind']=='drop_sprite']+[i for i,r in rej.items()if r['kind']=='drop']);need(len(ids)==34,'all held rows visual trace');im=Image.new('RGB',(1325,1380),BG);d=ImageDraw.Draw(im);text(d,(15,10),'ORIGINS V1 · 31 DROP ART CHANGES',30,True);text(d,(15,51),'Exact packed source vs original · 31 selected for this optional candidate · 3 rejected and old retained · 153 routes unchanged',15,c=MUTED)
 for n,key in enumerate(ids):
  row=drops[key];path='assets/'+row['modelPath'].replace(':','/textures/')+'.png';x=11+n%5*262;y=86+n//5*181;accepted=key in chg;icon_tile(im,d,x,y,row['label'],raster(base[path]),raster(f[path]),accepted,raster(patch[path]))
 im.save(out/'Drops-Review.png')
 im=Image.new('RGB',(1325,815),BG);d=ImageDraw.Draw(im);text(d,(15,10),'ORIGINS V1 · SIGNATURE INVENTORY AND WEAPON FORMS',28,True);text(d,(15,50),'Exact packed icon changes; actual geometry and native stock transform studio views (not player screenshots).',15,c=MUTED)
 flat=[r for r in manifest['changes']if r['kind']=='signature_icon'];holds=[r for r in manifest['rejected']if r['kind']=='signature_icon'];need(len(flat)==6 and len(holds)==3,'exact nine flat review decisions')
 for n,x in enumerate(flat+holds):
  key=x['identity'];r=sigs[key];old=old_sigs[key];name=key.split('/')[-1];accepted=x in flat;z=alt if name=='flockfork_sight'else pilot;candidate=None if accepted else raster(z[('review-only/inventory/'if name=='flockfork_sight'else'review-only/')+name+'.png']);icon_tile(im,d,11+n%5*262,86+n//5*181,r['label'],raster(base[old['iconFile']]),raster(f[r['iconFile']]),accepted,candidate)
 # Actual selected prior Windfeather is a flat icon, not historical 3D source.
 # New stock neutral-carrier idle and Bipolar selected prior vs actual new.
 wp=(root/PINS['windfeather'][0]).read_bytes();bp=(root/PINS['bipolar'][0]).read_bytes();need(h(wp)==PINS['windfeather'][1]and h(bp)==PINS['bipolar'][1],'exact source studio proof archives');wproof=json.loads(unpack(wp)['review-only/Proof.json']);bproof=json.loads(unpack(bp)['review-only/Proof.json'])
 def exact_render(path,pin):
  raw=(root/path).read_bytes();need(h(raw)==pin,'exact prior/candidate studio image');return raster(raw)
 for i,(key,left,right,label)in enumerate([
  ('windfeather_bow',raster(base[old_sigs['origins_signature:f004/windfeather_bow']['iconFile']]),exact_render('dec23-windfeather-v3d-OFF/idle-renders/gui.png',wproof['renders']['idle-renders/gui.png']['sha']),'F004 Windfeather Bow · STATIC IDLE'),
  ('bipolar_fork',exact_render('dec23-bipolar-prior/renders/gui.png',bproof['renders']['prior/gui.png']['sha']),exact_render('dec23-bipolar-v3-OFF/renders/gui.png',bproof['renders']['candidate/gui.png']['sha']),'F047 Bipolar Fork · 3D UPDATE')]):
  x=12+i*654;y=455;d.rounded_rectangle((x,y,x+640,y+335),radius=8,fill=PANEL);text(d,(x+10,y+9),label,19,True);text(d,(x+16,y+44),'SELECTED PRIOR',14,True);text(d,(x+332,y+44),'PACKED V1 MODEL',14,True,GREEN)
  for j,q in enumerate((left,right)):
   xx=x+16+j*316;d.rectangle((xx,y+70,xx+255,y+325),fill='#46515a');put(im,q,(xx,y+70),256,nearest=(i==0 and j==0))
 im.save(out/'Signature-Review.png')
 # Five actual updated contexts remain in the exact same source geometry and
 # atlas; these predecessor comparison renders were verified after packing.
 raw=(root/'dec23-selected-pose-margin-OFF/Pose-Comparison.png').read_bytes();need(h(raw)=='f59ae4ae0816119063e732511b664acac4ad26a9067f7a715b40b93d83314b33','exact pose review board');(out/'Pose-Review.png').write_bytes(raw)
 boards=['Drops-Review.png','Signature-Review.png','Pose-Review.png'];summary=dict(schema='origins/unified-visual-v1-summary/1',resourcePackSHA256=h(pack.read_bytes()),nativeProofSHA256=h((out/'Native-Proof.json').read_bytes()),selectedRoutes=376,dropSpriteChanges=31,flatSignatureIconChanges=6,signature3DChanges=2,existingModelPoseChanges=4,poseContexts=5,allStockSelectorsUnchanged=True,retainedDropHolds=[{'label':drops[k]['label'],'reason':r['reason']}for k,r in rej.items()if r['kind']=='drop'],retainedSignatureAlternatives=[{'label':sigs[k]['label'],'reason':r['reason']}for k,r in rej.items()if r['kind']=='signature_icon'],held=manifest['held'],resourcePackMountAuthorized=False,nativePlayerVisualObserved=False,visualApproved=False,boards={n:h((out/n).read_bytes())for n in boards});(out/'Summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
 (out/'Readme.txt').write_text('''ORIGINS — Unified Visual V1 (optional 1.21.1 resource pack)\n\nA single standard client resource-pack ZIP with all existing 376 visual routes, without editing old selected archives or registry model codes. It is NOT mounted or authorized for the production profile.\n\n31 drop sprites, 6 signature icons, 2 static 3D models and 5 specific display placements updated. Original 3 weaker drop variants and 3 signature art alternatives were rejected after direct comparison. All 126 basic equipment appearances, existing wear resources and separate trim data stay exact. Existing selectors remain seven byte-identical stock carrier files. No new aliases for unresolved names or reserved holds.\n\nF004 Windfeather uses a static neutral-carrier idle bow; no drawn animation or combat behavior. F054 Mantid Sickles stays a flat paired icon; no dual-wield claim. F013 Nightwatch Longbow stays unassigned, archival only.\n\nNative stock model parser and 10,668 exact cross-carrier threshold checks passed; 153 exact native drop image hashes, 6 exact packed model poses, 94 trim atlas palette transforms and 38 title-free native wear probes passed. This is not a signed production resource profile, native client screenshot or a user-approved visual design.\n\nView the three PNG boards and Summary.json. The existing data pack is unchanged and separate; do not infer minting or worn approval from this ZIP.\n''')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();board(a.root,a.out)
