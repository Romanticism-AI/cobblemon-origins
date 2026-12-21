"""Target high-overlap cross-material icons by canonical shape, not arbitrary metric reduction."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from PIL import Image,ImageDraw,ImageFont
import importlib.util,json,sys
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART))
from inspect_inventory_silhouette_overlap import near_overlap
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
ITEMS={'F024':('Hollowstone Focus','hollowstone_focus_held_v2'),'F046':('Quarry Knuckles','quarry_knuckles_held_v3'),
       'F049':('Spore Mortar','spore_mortar_held_v2'),'F068':('Hewjaw Cestus','hewjaw_cestus'),
       'F037':('Spoolgrip Bracer','spoolgrip_bracer_held_v2'),'F001':('Bedrock Shield','bedrock_shield'),
       'F029':('Fortune Mosaic','fortune_mosaic'),'F022':('Rimeclaw Wraps','rimeclaw_wraps'),
       'F086':('Saffron Shutter','saffron_shutter_held_v2')}
PAIRS=(('F024','F001'),('F046','F001'),('F049','F029'),('F068','F022'),('F037','F086'))
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(im):return sha256(im.tobytes()).hexdigest()
def mask(im):return {(x,y) for y in range(16) for x in range(16) if im.getpixel((x,y))[3]==255}
def old(f):
 name,slug=ITEMS[f];root=ART/slug;p=root/'export_review.py'
 spec=importlib.util.spec_from_file_location(slug,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 return m.raster(json.loads((root/'manual_source.json').read_text())).resize((16,16),Image.Resampling.NEAREST)
def raster(r):
 n=r['size'];require(n in (16,32) and len(r['rows'])==n and all(len(s)==n for s in r['rows']),'native grid')
 im=Image.new('RGBA',(n,n))
 for y,row in enumerate(r['rows']):
    for x,k in enumerate(row):
        if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255))
 pts={(x,y) for y in range(n) for x in range(n) if im.getpixel((x,y))[3]==255};remaining=set(pts);counts=[]
 while remaining:
    q=[remaining.pop()];c=set(q)
    while q:
        x,y=q.pop()
        for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if (a,b) in remaining:remaining.remove((a,b));q.append((a,b));c.add((a,b))
    counts.append(len(c))
 p=r['proof'];require(len(counts)==(2 if r['family'] in ('F046','F037') else 1) and sorted(counts)==p['components'] and len(pts)==p['opaque'] and list(im.getbbox())==p['bounds'] and digest(im)==p['rgbaSHA256'],'exact raw glyph')
 require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<n,'transparent margin')
 return im
def review(source,catalog):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact Stage II')
 doc=json.loads(raw);equip={r['id']:r['equipment'][0] for r in doc['batch']}
 require(all(equip[f]['item']==name for f,(name,_) in ITEMS.items() if f!='F001'),'exact signed names changed')
 import ast
 registry=ART.parent/'equipment/signature_equipment_registry.py'
 early=ast.literal_eval(next(n.value for n in ast.parse(registry.read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='EARLY' for t in n.targets)))
 require(any(row[0]=='F001' and row[1]=='Bedrock Shield' for row in early),'exact archival comparator label')
 old_images={f:old(f) for f in ITEMS};new_images={};report=[]
 v=json.loads(source.read_text());require(v['schema']=='origins/overlap-form-corrections-batch2/1' and v['unbound'] is True and v['catalogSHA256']==CAT,'unbound source')
 for r in v['studies']:
    f=r['family'];require(f in {'F024','F046','F049','F068','F037'} and r['name']==ITEMS[f][0] and f not in new_images,'exact targeted label')
    im=raster(r);new_images[f]=im;report.append({'family':f,'name':r['name'],'canonicalArt':equip[f]['art'],'reason':r['reason'],'priorRGBA':digest(old_images[f]),'candidateRGBA':digest(im),'nativeGrid':list(im.size),'visualHold':True})
 require(len(new_images)==5,'exact candidate group')
 pairs=[]
 for a,b in PAIRS:
    prior,_=near_overlap(mask(old_images[a]),mask(old_images[b]))
    current,_=near_overlap(mask(new_images.get(a,old_images[a]).resize((16,16),Image.Resampling.NEAREST)),mask(new_images.get(b,old_images[b]).resize((16,16),Image.Resampling.NEAREST)))
    require(current<=prior,'target alpha overlap regressed')
    pairs.append({'a':ITEMS[a][0],'b':ITEMS[b][0],'priorAlphaJaccard':round(prior,4),'alternativeAlphaJaccard':round(current,4)})
 return old_images,new_images,{'reviewOnly':True,'mountAuthorized':False,'nativeClientObserved':False,'priorPackReplaced':False,
                              'geometryMetricIsNotVisualApproval':True,'pairs':pairs,'items':report}
def export(source,catalog,out):
 old,new,p=review(source,catalog);out.mkdir()
 for f,im in new.items():im.save(out/(f+'_alternative.png'))
 s=Image.new('RGB',(810,465),'#28363e');d=ImageDraw.Draw(s);font=ImageFont.load_default(size=12)
 d.text((8,7),'ORIGINS · Canonical form corrections (16px projection; one hand32)',font=font,fill='#efdfba')
 for j,row in enumerate(p['pairs']):
    a,b=PAIRS[j];x=j%2*405;y=30+j//2*145
    d.text((x+5,y+4),row['a']+' / '+row['b'],font=font,fill='white')
    d.text((x+5,y+23),f'Alpha overlap {row["priorAlphaJaccard"]} → {row["alternativeAlphaJaccard"]}',font=font,fill='#c6d7d1')
    for i,(f,im,label) in enumerate(((a,old[a],'old A'),(b,old[b],'old B'),(a,new.get(a,old[a]),'new A'),(b,new.get(b,old[b]),'new B'))):
        px=x+5+i*100;d.rectangle((px,y+42,px+94,y+131),fill='#b6bab2')
        d.text((px+4,y+45),label,fill='#222')
        p16=im.resize((16,16),Image.Resampling.NEAREST);s.paste(p16,(px+4,y+64),p16);big=im.resize((48,48),Image.Resampling.NEAREST);s.paste(big,(px+24,y+65),big)
 s.save(out/'Review.png');p['stockFreeComparisonSHA256']=sha256((out/'Review.png').read_bytes()).hexdigest()
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n')
if __name__=='__main__':
 a=ArgumentParser()
 for n in ('source','catalog','out'):a.add_argument(n,type=Path)
 v=a.parse_args();export(v.source,v.catalog,v.out)
