"""Target extreme signed material silhouette overlap, using existing held art when better."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from PIL import Image,ImageDraw,ImageFont
import json,sys
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'signed_drop_native16_candidates'))
from audit_coverage import audit,render,require
sys.path.insert(0,str(ART))
from inspect_inventory_silhouette_overlap import near_overlap,alpha_mask
sys.path.insert(0,str(ART/'signed_drop_held_variants'))
from review_variants import review as held_review
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
NEW={'Basalt Fleck','Crag Flake','Polar Core','Venom Seal','Duneglass Lens','Dry Spark Dust'}
HELD={'Magma Nodule','Night Pollen','Grainstone','Scree Chip'}
PAIRS=(('Basalt Fleck','Crag Flake'),('Magma Nodule','Polar Core'),('Emberglass Bead','Venom Seal'),
       ('Duneglass Lens','Worry Pebble'),('Dry Spark Dust','Night Pollen'),('Grainstone','Scree Chip'))
NAMES={n for pair in PAIRS for n in pair}
def digest(im):return sha256(im.tobytes()).hexdigest()
def mask(im):return {(x,y) for y in range(16) for x in range(16) if im.getpixel((x,y))[3]==255}
def raster(r):
 require(r['size']==16 and len(r['rows'])==16 and all(len(s)==16 for s in r['rows']),'native16')
 im=Image.new('RGBA',(16,16))
 for y,row in enumerate(r['rows']):
    for x,k in enumerate(row):
        if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255))
 pts=mask(im);remain=set(pts);counts=[]
 while remain:
    q=[remain.pop()];n=0
    while q:
        x,y=q.pop();n+=1
        for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if (a,b) in remain:remain.remove((a,b));q.append((a,b))
    counts.append(n)
 p=r['proof'];require(sorted(counts)==p['components'] and len(pts)==p['opaque'] and list(im.getbbox())==p['bounds'] and digest(im)==p['rgbaSHA256'],'exact manual art')
 require(len(counts)==(2 if r['name']=='Dry Spark Dust' else 1),'only deliberate small dust spark may be separate')
 require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16,'margin')
 return im
def review(source,catalog):
 baseline=audit(catalog);exact={r['name']:r for r in baseline['items']}
 require(all(name in exact for name in NAMES),'exact signed material missing')
 old={}
 for r in json.loads((ART/'signed_drop_native16_candidates/manual.json').read_text())['studies']:
    name=r['manual']['name']
    if name in NAMES:
        im=render(r);require(digest(im)==exact[name]['rgbaSha256'],'exact source mismatch');old[name]=im
 require(set(old)==NAMES,'exact prior native source missing')
 held,proof=held_review(ART/'signed_drop_held_variants/manual.json',catalog)
 retain={r['name']:im for _,im,r in held if r['name'] in HELD}
 require(set(retain)==HELD,'exact retained held alternatives')
 v=json.loads(source.read_text());require(v['schema']=='origins/signed-drop-high-overlap-corrections/1' and v['unbound'] is True and v['catalogSHA256']==CAT,'unbound source')
 new={};records=[]
 for r in v['studies']:
    name=r['name'];require(name in NEW and name not in new and r['family'] in exact[name]['families'],'signed material family mismatch')
    im=raster(r);new[name]=im;records.append({'family':r['family'],'name':name,'category':exact[name]['category'],'priorRGBA':digest(old[name]),'candidateRGBA':digest(im),'reason':r['reason'],'visualHold':True})
 require(set(new)==NEW,'six targeted new forms')
 chosen={**old,**retain,**new};pairs=[]
 for a,b in PAIRS:
    prior,_=near_overlap(mask(old[a]),mask(old[b]))
    current,_=near_overlap(mask(chosen[a]),mask(chosen[b]))
    require(current<prior,'targeted silhouette overlap not improved')
    pairs.append({'a':a,'b':b,'priorAlphaJaccard':round(prior,4),'candidateAlphaJaccard':round(current,4)})
 return old,chosen,{'reviewOnly':True,'priorPreviewReplaced':False,'nativeClientObserved':False,'mountAuthorized':False,
                    'retainedHeldAlternatives':[{ 'name':n,'rawRGBA':digest(retain[n])} for n in sorted(retain)],
                    'alphaMetricIsNotArtApproval':True,'pairs':pairs,'items':records}
def export(source,catalog,out):
 old,new,p=review(source,catalog);out.mkdir()
 for row in p['items']:
    name=row['name'];new[name].save(out/(name.lower().replace(' ','_')+'_16.png'))
 s=Image.new('RGB',(810,480),'#28343c');d=ImageDraw.Draw(s);f=ImageFont.load_default(size=12)
 d.text((8,7),'ORIGINS · Material near-duplicate form review (16px)',font=f,fill='#efdfba')
 for j,row in enumerate(p['pairs']):
    a,b=PAIRS[j];x=j%2*405;y=30+j//2*150
    d.text((x+5,y+4),a+' / '+b,font=f,fill='white')
    d.text((x+5,y+22),f'{row["priorAlphaJaccard"]} → {row["candidateAlphaJaccard"]}',font=f,fill='#c6d9d0')
    for k,(im,label) in enumerate(((old[a],'prior A'),(old[b],'prior B'),(new[a],'candidate A'),(new[b],'candidate B'))):
       px=x+5+k*100;d.rectangle((px,y+40,px+94,y+140),fill='#b8bab2');d.text((px+4,y+44),label,fill='#282b2b')
       s.paste(im,(px+4,y+69),im);big=im.resize((48,48),Image.Resampling.NEAREST);s.paste(big,(px+24,y+69),big)
 s.save(out/'Review.png');p['stockFreeComparisonSHA256']=sha256((out/'Review.png').read_bytes()).hexdigest()
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n')
if __name__=='__main__':
 p=ArgumentParser()
 for n in ('source','catalog','out'):p.add_argument(n,type=Path)
 a=p.parse_args();export(a.source,a.catalog,a.out)
