"""Offline skill art concepts for exact labels in the earlier design notes; no slot/effect binding."""
import argparse,json
from hashlib import sha256
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
ART=HERE.parent
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
EXPECTED={
 ('F014','Wicklight'):'active',('F014','Flash Fire'):'passive',
 ('F015','Shadow Slip'):'active',('F015','Slipstream'):'passive',
 ('F016','Shell Guard'):'active',('F016','Scalchop Habit'):'passive',
 ('F017','Tide Slide'):'active',('F017','Sure-footed'):'passive',
 ('F018','Synchronize Ward'):'active',('F018','Empathic Sense'):'passive'}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def raster(r):
 n=r['size'];require(n==16 and len(r['rows'])==16 and all(len(s)==16 for s in r['rows']),'exact native glyph')
 im=Image.new('RGBA',(16,16));pts=set()
 for y,row in enumerate(r['rows']):
    for x,k in enumerate(row):
        if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255));pts.add((x,y))
 remaining=set(pts);counts=[]
 while remaining:
    q=[remaining.pop()];c=set(q)
    while q:
        x,y=q.pop()
        for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if (a,b) in remaining:remaining.remove((a,b));q.append((a,b));c.add((a,b))
    counts.append(len(c))
 p=r['proof']
 require(sorted(counts)==p['components'] and len(pts)==p['opaque'] and list(im.getbbox())==p['bounds'] and sha256(im.tobytes()).hexdigest()==p['rgbaSHA256'],'manual glyph proof')
 require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16,'transparent margin')
 return im
def export(source,catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact Stage II')
 doc=json.loads(raw);reg={r['id']:r for r in doc['registry']};batch={r['id']:r for r in doc['batch']}
 v=json.loads(source.read_text());require(v['schema']=='origins/stage2-early-root-skill-glyphs/1' and v['unbound'] is True and v['catalogSHA256']==CAT,'unbound glyph')
 images={};proof=[]
 for r in v['studies']:
    f,name=r['family'],r['name'];key=f,name
    require(key in EXPECTED and key not in images,'exact unique named concept')
    kind=EXPECTED[key];require(reg[f]['approval']=='agent_reviewed' and (batch[f]['passive']['name']==name if kind=='passive' else any(s['name']==name for s in batch[f]['skills'])),'exact structured agent-reviewed skill label')
    im=raster(r);images[key]=im
    proof.append({'family':f,'species':reg[f]['species'],'name':name,'kind':kind,'authority':'agent_reviewed','rgbaSHA256':r['proof']['rgbaSHA256'],'reason':r['reason'],
                  'runtimeBinding':False,'visualApproval':False,'slotOrEffectClaimed':False})
 require(set(images)==set(EXPECTED),'ten exact active/passive concept names')
 out.mkdir()
 for (f,name),im in images.items():im.save(out/(f+'_'+name.lower().replace(' ','_')+'.png'))
 sheet=Image.new('RGB',(840,500),'#27333d');d=ImageDraw.Draw(sheet);fnt=ImageFont.load_default(size=11)
 d.text((10,7),'ORIGINS · Stage II active/passive glyph drafts — agent reviewed only',fill='#e8d7ab')
 for i,r in enumerate(proof):
    x=i%4*210;y=30+i//4*150;d.rounded_rectangle((x+4,y,x+205,y+145),radius=6,fill='#35434c',outline='#576973')
    d.text((x+9,y+6),r['species']+' · '+r['family'],font=fnt,fill='#dcc493')
    d.text((x+9,y+22),r['name'],fill='white')
    im=images[r['family'],r['name']]
    for j,(bg,c) in enumerate((('#292929','white'),('#bcbdb2','#222'))):
        xx=x+8+j*98;yy=y+45;d.rectangle((xx,yy,xx+94,yy+80),fill=bg)
        sheet.paste(im,(xx+4,yy+6),im);big=im.resize((48,48),Image.Resampling.NEAREST);sheet.paste(big,(xx+35,yy+6),big)
        d.text((xx+5,yy+62),'1x / 3x',font=fnt,fill=c)
 sheet.save(out/'Review.png')
 report={'reviewOnly':True,'nativeClientObserved':False,'slotOrEffectClaimed':False,
         'stockFreeBoardSHA256':sha256((out/'Review.png').read_bytes()).hexdigest(),'items':proof}
 (out/'Proof.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('source','catalog','out'):p.add_argument(n,type=Path)
 a=p.parse_args();export(a.source,a.catalog,a.out)
