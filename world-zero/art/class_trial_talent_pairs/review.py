"""Read-only art study for exact optional named A/B talent pairs, not progression mapping."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import ast,json
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
WORLD=HERE.parents[1]
ART=HERE.parent
ROLE_IDS={'Warrior':1,'Rogue':2,'Hunter':3,'Mage':4,'Priest':5,'Guardian':6}
LEVELS={'Warrior':2,'Rogue':4,'Hunter':2,'Mage':2,'Priest':4,'Guardian':2}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def verify_names():
 path=WORLD/'combat/named_talent_review.py';raw=path.read_bytes()
 data=ast.literal_eval(next(n.value for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TRIALS' for t in n.targets)))
 names={}
 for r,code in ROLE_IDS.items():
    level=LEVELS[r];a,_,b,_=data[code][level];names[(r,level,'A')]=a;names[(r,level,'B')]=b
 require('Guardian is reserved for private testing' in (WORLD/'combat/canonical_class.mjs').read_text(),'legacy reserved role changed')
 return names,sha256(raw).hexdigest()
def grid(rows,palette,proof):
 require(len(rows)==16 and all(len(x)==16 for x in rows),'native grid')
 im=Image.new('RGBA',(16,16));pts=set()
 for y,r in enumerate(rows):
    for x,k in enumerate(r):
        if k!='.':im.putpixel((x,y),(*bytes.fromhex(palette[k]),255));pts.add((x,y))
 remaining=set(pts);counts=[]
 while remaining:
    q=[remaining.pop()];c=set(q)
    while q:
        x,y=q.pop()
        for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if (a,b) in remaining:remaining.remove((a,b));q.append((a,b));c.add((a,b))
    counts.append(len(c))
 require(sorted(counts)==sorted(proof['parts']) and len(pts)==proof['opaque'] and list(im.getbbox())==proof['bbox'] and sha256(im.tobytes()).hexdigest()==proof['sha256'],'exact glyph proof')
 require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16,'transparent margin')
 return im
def review(source):
 v=json.loads(source.read_text());require(v['schema']=='origins/class-trial-talent-pair-icons/1' and v['unbound'] is True,'unbound source')
 names,pin=verify_names();images={};result=[]
 def record(row,im,scope):
    key=row['role'],row['level'],row['branch']
    require(key in names and names[key]==row['name'] and key not in images,'exact optional trial branch name')
    images[key]=im;result.append({'role':key[0],'level':key[1],'branch':key[2],'name':row['name'],'scope':scope,'rgbaSHA256':sha256(im.tobytes()).hexdigest(),
                              'reservedPrivateRole':key[0]=='Guardian','runtimeBinding':False,'approval':False})
 for row in v['studies']:record(row,grid(row['rows'],row['palette'],row),'new hand16')
 original=json.loads((ART/'class_talent_specimens/manual_pixels.json').read_text())
 for row in v['retained']:
    key=row['source'].split(':')[-1];require(key in ('piercing_aim','shelter_aftercare'),'exact retained glyph')
    r=original[key];require(r['role']==row['role'] and r['name']==row['name'],'retained identity')
    im=grid(r['rows'],r['palette'],{'parts':r['components'],'opaque':r['pixels'],'bbox':r['bbox'],'sha256':r['rgbaSha256']})
    record(row,im,'retained prior hand16 clearer shape')
 require(set(images)==set(names),'all 12 exact optional names')
 return images,{'schema':'origins/class-trial-talent-pair-art-review/1','reviewOnly':True,'nativeClientObserved':False,'runtimeBinding':False,'canonicalTreeApproval':False,'namedTrialSourceSHA256':pin,'items':result}
def export(source,out):
 images,proof=review(source);out.mkdir()
 for row in proof['items']:
    key=(row['role'],row['level'],row['branch']);images[key].save(out/(row['role'].lower()+'_'+row['branch']+'.png'))
 s=Image.new('RGB',(810,500),'#28343d');d=ImageDraw.Draw(s);head=ImageFont.load_default(size=18);f=ImageFont.load_default(size=12)
 d.text((12,8),'ORIGINS · Optional talent A/B visual review',font=head,fill='#ead8b2')
 d.text((12,32),'12 known named trial branches · 16px · not approved or installed · Guardian reserved private fixture',font=f,fill='#c1cfce')
 rec={(r['role'],r['branch']):r for r in proof['items']}
 for n,role in enumerate(ROLE_IDS):
    x=n%3*270;y=56+n//3*218
    d.rounded_rectangle((x+4,y,x+266,y+210),radius=7,fill='#374751',outline='#60747b')
    d.text((x+12,y+7),role+' · Lv'+str(LEVELS[role])+(' · private' if role=='Guardian' else ''),fill='#f0dfb7')
    for j,branch in enumerate(('A','B')):
        r=rec[(role,branch)];im=images[(role,LEVELS[role],branch)];px=x+10+j*130
        d.text((px,y+28),branch+' · '+r['name'],font=f,fill='white')
        for k,(bg,c) in enumerate((('#282828','white'),('#b8b1a7','black'))):
            py=y+48+k*75;d.rectangle((px,py,px+122,py+70),fill=bg)
            s.paste(im,(px+3,py+5),im);big=im.resize((48,48),Image.Resampling.NEAREST);s.paste(big,(px+36,py+5),big)
            d.text((px+3,py+55),'1x / 3x',font=f,fill=c)
 s.save(out/'Review.png');proof['stockFreeBoardSha256']=sha256((out/'Review.png').read_bytes()).hexdigest()
 (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.source,a.out)
