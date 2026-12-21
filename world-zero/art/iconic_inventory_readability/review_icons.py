"""Compare five early iconic inventory forms at actual 16px; no model or dispatch changes."""
from argparse import ArgumentParser
from hashlib import sha256,sha1
from pathlib import Path
from collections import deque
import importlib.util,json,sys
from io import BytesIO
from zipfile import ZipFile
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
ART=HERE.parent
ROOT=ART.parent
sys.path.insert(0,str(ROOT/'equipment'))
from signature_equipment_registry import CATALOG,_pieces
sys.path.insert(0,str(ART))
from pixel_studio_workshop_revision import ALTERNATIVES,SOURCE_IDENTITIES
from pixel_studio_seed import glyph,connected
import stonefist_gauntlets,lullaby_microphone_review_v2
EXPECTED={'F001':('Stonefist Gauntlets','stonefist_gauntlets','Guardian','iron_ingot'),
          'F002':('Lullaby Microphone','lullaby_microphone','Priest','stick'),
          'F004':('Windfeather Bow','windfeather_bow','Hunter','bow'),
          'F006':('Twin Incisors','twin_incisors','Rogue','iron_sword'),
          'F009':('Twinfin Glaive','twinfin_glaive','Warrior','trident')}
STOCK='30c73b1c5da787909b2f73340419fdf13b9def88'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def digest(im):return sha256(im.tobytes()).hexdigest()
def module(folder,filename='export_review.py'):
    spec=importlib.util.spec_from_file_location(folder.replace('-','_'),ART/folder/filename)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def older():
    ga=Image.open(BytesIO(stonefist_gauntlets.icon())).convert('RGBA')
    mic=lullaby_microphone_review_v2.icon()
    bow=module('windfeather-bow-review','export.py').icon()
    twin=module('twin_incisors').raster(json.loads((ART/'twin_incisors/manual_source.json').read_text()))
    glaive=module('twinfin_glaive').raster(json.loads((ART/'twinfin_glaive/manual_source.json').read_text()))
    return dict(zip(EXPECTED,(ga,mic,bow,twin,glaive)))
def hand(row):
    m=row['manual'];p=row['proof'];rows=m['rows']
    require(len(rows)==16 and all(len(s)==16 for s in rows),'native exact art grid')
    im=Image.new('RGBA',(16,16));pts=set()
    for y,r in enumerate(rows):
        for x,k in enumerate(r):
            if k!='.':im.putpixel((x,y),(*bytes.fromhex(m['palette'][k]),255));pts.add((x,y))
    remain=set(pts);counts=[]
    while remain:
        q=[remain.pop()];c=set(q)
        while q:
            x,y=q.pop()
            for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if (a,b) in remain:remain.remove((a,b));q.append((a,b));c.add((a,b))
        counts.append(len(c))
    require(sorted(counts)==p['components'] and len(pts)==p['opaque'] and list(im.getbbox())==p['bbox'] and digest(im)==p['sha256'],'hand art proof changed')
    require(len(counts)==(2 if row['family']=='F006' else 1) and min(counts)>20,'two separate incisors only / continuous form')
    require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16,'margin')
    return im
def compare(source,catalog):
    raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CATALOG,'exact Stage II source')
    pieces,_,_=_pieces(json.loads(raw));keys={(p.family,p.label,p.role) for p in pieces.values()}
    require(all((f,name,role) in keys for f,(name,_,role,_) in EXPECTED.items()),'exact root equipment and role')
    v=json.loads(source.read_text());require(v['schema']=='origins/iconic-inventory-readability/1' and v['unbound'] is True,'unbound art')
    old=older();selected={};proof=[]
    def record(f,name,im,reason,scope):
        require(f in EXPECTED and name==EXPECTED[f][0] and f not in selected,'exact unique signature identity')
        selected[f]=im
        proof.append({'family':f,'name':name,'scope':scope,'reason':reason,'priorRGBA':digest(old[f]),
                      'candidateRGBA':digest(im),'nativeGrid':list(im.size),'visualHold':True,'mountAuthorized':False})
    for r in v['studies']:
        require(r['family'] in ('F004','F006','F009') and r['slug']==EXPECTED[r['family']][1],'exact new icon row')
        record(r['family'],r['name'],hand(r),r['reason'],'new manually keyed 16')
    for r in v['retainedExisting']:
        f=r['family'];name=r['name'];study=r['study']
        require(f in ('F001','F002') and SOURCE_IDENTITIES[study]==EXPECTED[f][1],'exact retained literal study')
        _,_,rows,pal=next(r for r in ALTERNATIVES if r[0]==study)
        im=glyph(tuple((0,y,x) for y,x in enumerate(rows) if x!='.'*16),pal)
        require(connected(im),'retained silhouette disconnected')
        record(f,name,im,r['reason'],'exact retained prior literal native16 study')
    require(set(selected)==set(EXPECTED),'all five root images')
    return old,selected,{'schema':'origins/iconic-inventory-form-review/1','reviewOnly':True,'priorPackReplaced':False,'nativeClientObserved':False,'items':proof}
def export(source,catalog,out,stock=None):
    old,new,proof=compare(source,catalog);out.mkdir()
    for f,im in new.items():im.save(out/(EXPECTED[f][1]+'_review.png'))
    if stock:
        require(sha1(stock.read_bytes()).hexdigest()==STOCK,'exact stock client Jar')
        sheet=Image.new('RGB',(900,230),'#29343c');d=ImageDraw.Draw(sheet)
        with ZipFile(stock) as z:
            for i,(f,(name,slug,role,ref)) in enumerate(EXPECTED.items()):
                x=i*180;d.text((x+3,5),name,fill='white')
                reference=Image.open(BytesIO(z.read('assets/minecraft/textures/item/'+ref+'.png'))).convert('RGBA')
                for j,(bg,c) in enumerate((('#282828','white'),('#b9b2a8','black'))):
                    yy=27+j*95;d.rectangle((x+3,yy,x+177,yy+92),fill=bg)
                    for k,(im,label) in enumerate(((old[f],'prior'),(new[f],'review'),(reference,'stock'))):
                        px=x+5+k*58;d.text((px,yy+3),label,fill=c)
                        n=im.resize((16,16),Image.Resampling.NEAREST);sheet.paste(n,(px,yy+22),n)
                        big=n.resize((32,32),Image.Resampling.NEAREST);sheet.paste(big,(px+17,yy+22),big)
        sheet.save(out/'Private-Comparison.png')
        proof['stockJarSHA1']=STOCK;proof['privateComparisonSHA256']=sha256((out/'Private-Comparison.png').read_bytes()).hexdigest()
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
    a=ArgumentParser();a.add_argument('source',type=Path);a.add_argument('catalog',type=Path);a.add_argument('out',type=Path);a.add_argument('--stock',type=Path);p=a.parse_args();export(p.source,p.catalog,p.out,p.stock)
