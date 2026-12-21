"""Two static depletion illustrations only. Preserve exact guide semantics and loaded-state rules."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from PIL import Image,ImageDraw,ImageFont
import json,sys
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'gathering_state_guide'))
from export_guide import rgba,EXPECTED,IDS,STATES,expect
def digest(im):return sha256(im.tobytes()).hexdigest()
KEYS={'frostpine_timber','blackglass_copper'}
def raster(r):
 im=Image.new('RGBA',(16,16));pts=set()
 expect(len(r['rows'])==16 and all(len(s)==16 for s in r['rows']),'native16')
 for y,row in enumerate(r['rows']):
   for x,k in enumerate(row):
      if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255));pts.add((x,y))
 p=r['proof'];expect(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16 and len(pts)==p['opaque'] and list(im.getbbox())==p['bbox'] and digest(im)==p['rgbaSHA256'],'exact authored raster')
 return im
def review(source):
 old=json.loads((ART/'gathering_state_guide/manual_nodes.json').read_text())
 expect(set(old['semantics'])=={'available','recovering','leased','unknown'},'exact prior guide semantics')
 expect('Do not show either glyph' in old['semantics']['leased']['condition'] and 'Never infer state' in old['semantics']['unknown']['condition'],'unknown / lease refuse display')
 prior={(k,s):rgba(old['entries'][k]['states'][s],old['entries'][k]['palette'],(k,s)) for k in IDS for s in STATES}
 v=json.loads(source.read_text());expect(v['schema']=='origins/gathering-state-guide-v2/1' and v['unbound'] is True,'guide only')
 variants={};rows=[]
 for r in v['studies']:
   k=r['key'];expect(k in KEYS and k not in variants and r['state']=='recovering','only two recovering illustrations')
   im=raster(r);variants[k]=im
   info=old['entries'][k]
   rows.append({'key':k,'name':info['name'],'state':'recovering','hostBlock':info['hostBlock'],'priorReadyRGBA':digest(prior[k,'available']),'priorRecoverRGBA':digest(prior[k,'recovering']),'candidateRecoverRGBA':digest(im),'reason':r['reason'],'visualHold':True})
 expect(set(variants)==KEYS,'both candidates required')
 return old,prior,variants,{'reviewOnly':True,'runtimeChanged':False,'hostBlockChanged':False,'actualParticleStateInferred':False,'mountAuthorized':False,'priorGuideReplaced':False,'semanticsUnchanged':old['semantics'],'items':rows,
   'retainedStormfern':{s:digest(prior['stormfern_fiber',s]) for s in STATES}}
def export(source,out):
 old,prior,variants,p=review(source);out.mkdir()
 for k,im in variants.items():im.save(out/(k+'_recovering_candidate.png'))
 sheet=Image.new('RGB',(780,438),'#28353e');d=ImageDraw.Draw(sheet);f=ImageFont.load_default(size=14)
 d.text((8,7),'ORIGINS | Ready and recovering field guide review (not live state)',font=f,fill='#eadab6')
 for i,k in enumerate(('frostpine_timber','blackglass_copper','stormfern_fiber')):
   x=i*260;d.text((x+8,32),old['entries'][k]['name'],font=f,fill='white')
   for j,(label,im) in enumerate((('Ready (unchanged)',prior[k,'available']),('Recovering (prior)',prior[k,'recovering']),('Recovering (candidate)' if k in variants else 'Recovering (retained)',variants.get(k,prior[k,'recovering'])))):
     y=59+j*114;d.rectangle((x+5,y,x+254,y+106),fill='#3d4c55');d.text((x+9,y+4),label,font=f,fill='white')
     for z,bg in enumerate(('#b9bdb4','#292b2d')):
       xx=x+9+z*120;d.rectangle((xx,y+24,xx+115,y+99),fill=bg)
       sheet.paste(im,(xx+8,y+34),im);big=im.resize((64,64),Image.Resampling.NEAREST);sheet.paste(big,(xx+45,y+28),big)
 d.text((9,406),'Leased / unavailable / unknown: show neither glyph. Actual host blocks and particle behaviour unchanged.',fill='#e1d2b0')
 sheet.save(out/'Review.png');p['stockFreeReviewSHA256']=sha256((out/'Review.png').read_bytes()).hexdigest()
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.source,a.out)
