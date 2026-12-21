"""Focused three-form alternatives after actual review feedback; prior source kept exact."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256,sha1
from PIL import Image,ImageDraw,ImageFont
from zipfile import ZipFile
from io import BytesIO
import json,sys,importlib.util
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'profession_supply_hand32_review'))
spec=importlib.util.spec_from_file_location('prior_profession_supply_review',ART/'profession_supply_hand32_review/review.py');baseline=importlib.util.module_from_spec(spec);spec.loader.exec_module(baseline)
baseline_review=baseline.review;raster=baseline.raster;digest=baseline.digest;require=baseline.require;SOURCE_SHA=baseline.SOURCE_SHA;STOCK=baseline.STOCK
REFINEMENT_SHA='4853777c2d1de2f5ffd218ad5b2b5a75546d175d759bb362f830eea5a7e4d69e'
TARGET={'frostiron_ingot','meltwater_cake','reedlock_poultice'}
def review(source):
 base=ART/'profession_supply_hand32_review/manual.json';require(sha256(base.read_bytes()).hexdigest()==SOURCE_SHA,'exact prior alternative source')
 old,v1,p=baseline_review(base);info={r['key']:r for r in p['items']}
 require(sha256(source.read_bytes()).hexdigest()==REFINEMENT_SHA,'exact final refinement source');d=json.loads(source.read_text());require(d['schema']=='origins/profession-supply-hand32-refinement/1' and d['unbound'] is True,'exact unbound follow-up')
 v2={};rows=[]
 for r in d['studies']:
    k=r['key'];require(k in TARGET and k not in v2 and r['name']==info[k]['name'],'only three exact item identities')
    im=raster(r);v2[k]=im
    require(digest(im)!=digest(v1[k]),'distinct hand-authored revision')
    rows.append({'key':k,'name':r['name'],'carrier':info[k]['carrier'],'cmd':info[k]['cmd'],'sourceSHA256':info[k]['sourceSHA256'],
                 'originalNativeRGBA':digest(old[k]),'firstHand32RGBA':digest(v1[k]),'refinedHand32RGBA':digest(im),'refinedNearest16RGBA':digest(im.resize((16,16),Image.Resampling.NEAREST)),
                 'reason':r['reason'],'visualHold':True,'runtimeChanged':False,'mountAuthorized':False})
 require(set(v2)==TARGET,'three targeted refinements')
 return old,v1,v2,{'reviewOnly':True,'nativeClientObserved':False,'mountAuthorized':False,'runtimeChanged':False,'priorPackReplaced':False,'items':rows}
def export(source,out,stock=None):
 old,v1,v2,p=review(source);out.mkdir()
 for k,i in v2.items():i.save(out/(k+'_refined_hand32.png'))
 def plate(z=None):
    w=790 if z is None else 980;h=680;s=Image.new('RGB',(w,h),'#29343d');d=ImageDraw.Draw(s);f=ImageFont.load_default(size=13)
    d.text((8,7),'ORIGINS | Focused three supply visual refinements | actual 1x and integer zoom | review only',font=f,fill='#e9d7b2')
    for i,r in enumerate(p['items']):
      k=r['key'];y=32+i*205;d.text((8,y),r['name'],font=f,fill='white')
      choices=[('Original prior',old[k]),('First hand32',v1[k]),('Refined hand32',v2[k]),('Refined nearest16',v2[k].resize((16,16),Image.Resampling.NEAREST))]
      if z:choices.append(('Stock carrier',Image.open(BytesIO(z.read('assets/minecraft/textures/item/'+r['carrier']+'.png'))).convert('RGBA')))
      for j,(label,im) in enumerate(choices):
       x=7+j*195;d.text((x,y+24),label,font=f,fill='#e9d8ad')
       for n,bg in enumerate(('#b8bcb4','#252c30')):
        yy=y+43+n*76;d.rectangle((x,yy,x+185,yy+71),fill=bg)
        s.paste(im,(x+10,yy+10),im);big=im.resize((64,64),Image.Resampling.NEAREST);s.paste(big,(x+86,yy+4),big)
        d.text((x+7,yy+49),'1x / '+('2x' if im.width==32 else '4x'),font=f,fill='#272b2c' if n==0 else '#eee')
    return s
 plate().save(out/'Review.png');p['stockFreeReviewSHA256']=sha256((out/'Review.png').read_bytes()).hexdigest()
 if stock:
    require(sha1(stock.read_bytes()).hexdigest()==STOCK,'exact stock client')
    with ZipFile(stock) as z:plate(z).save(out/'Private-Stock-Comparison.png')
    p['privateStockComparisonSHA256']=sha256((out/'Private-Stock-Comparison.png').read_bytes()).hexdigest()
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--stock',type=Path);a=p.parse_args();export(a.source,a.out,a.stock)
