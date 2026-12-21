"""Three carefully chosen signed icon revisions; three clearer originals retained."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256,sha1
from pathlib import Path
from PIL import Image,ImageDraw
from io import BytesIO
from zipfile import ZipFile
import json,sys,importlib.util
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART))
import wickglass_lantern,hushbead_choker,ribshell_buckler,breakwater_treads,concord_prism
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
STOCK='30c73b1c5da787909b2f73340419fdf13b9def88'
EXPECTED={
'F014':('Litwick','Mage','Wickglass Lantern','Relic','lantern'),
'F015':('Misdreavus','Rogue','Hushbead Choker','Necklace','chain'),
'F016':('Oshawott','Warrior','Ribshell Buckler','Shield','shield'),
'F017':('Piplup','Hunter','Breakwater Treads','Feet','leather_boots'),
'F018':('Ralts','Priest','Concord Prism','Relic','amethyst_shard'),
'F026':('Squirtle','Guardian','Riverhull Shield','Shield','shield')}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(im):return sha256(im.tobytes()).hexdigest()
def prior(catalog):
    d={'F014':{n:Image.open(BytesIO(wickglass_lantern.icons(n))).convert('RGBA') for n in (16,32)}}
    for f,m in [('F015',hushbead_choker),('F016',ribshell_buckler),('F017',breakwater_treads),('F018',concord_prism)]:
        files=m.build(catalog);key=m.KEY;d[f]={n:Image.open(BytesIO(files[f'icons/{key}_{n}.png'])).convert('RGBA') for n in (16,32)}
    spec=importlib.util.spec_from_file_location('riverhull_prior',ART/'riverhull_shield/export_review.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    im=m.raster(json.loads((ART/'riverhull_shield/manual_source.json').read_text()));d['F026']={im.width:im}
    return d
def raster(r):
    n=r['size'];require(n in (16,32) and len(r['rows'])==n and all(len(x)==n for x in r['rows']),'native grid')
    im=Image.new('RGBA',(n,n));pts=set()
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
    p=r['proof'];require(sorted(counts)==p['components'] and len(counts)==1 and len(pts)==p['opaque'] and list(im.getbbox())==p['bounds'] and digest(im)==p['rgbaSHA256'],'manual pixels/proof')
    require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<n,'clear margin')
    return im
def review(source,catalog):
    raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact Stage II')
    v=json.loads(raw);reg={r['id']:(r['species'],r['class']) for r in v['registry']}
    gear={r['id']:r['equipment'][0] for r in v['batch']}
    for f,(species,role,name,slot,ref) in EXPECTED.items():
        require(reg[f]==(species,role) and gear[f]['item']==name and gear[f]['slot']==slot,'canonical design mismatch')
    d=json.loads(source.read_text());require(d['schema']=='origins/signed-early-realm-icon-review/1' and d['unbound'] is True and d['catalogSHA256']==CAT,'unbound source')
    old=prior(catalog);new={};report=[]
    for r in d['studies']:
        f=r['family'];key=f,r['size']
        require(key in {('F015',16),('F016',16),('F018',16),('F018',32)} and key not in new and r['name']==EXPECTED[f][2],'exact focused review')
        im=raster(r);new[key]=im
        report.append({'family':f,'name':r['name'],'size':r['size'],'priorRGBA':digest(old[f][r['size']]),'alternativeRGBA':digest(im),'reason':r['reason'],'visualHold':True})
    require(len(new)==4,'missing focused candidate')
    return old,new,report
def export(source,catalog,out,stock=None):
    old,new,report=review(source,catalog);out.mkdir()
    for (f,n),im in new.items():im.save(out/(f+'_hand'+str(n)+'.png'))
    retained={'F014':'Prior 32 lamp already has low trapezoid, square handle and copper shutter; no shape regression.','F017':'Prior boots read clearly as pair with traction soles; no needless redraw.','F026':'Prior round wood-bordered mosaic shield readable; stock shield comparison is entity atlas only.'}
    proof={'reviewOnly':True,'nativeClientObserved':False,'mountAuthorized':False,'priorPackReplaced':False,
           'retainedClearerOriginals':[{'family':f,'name':EXPECTED[f][2],'reason':r,'nativeSHA256':{str(n):digest(im) for n,im in old[f].items()}} for f,r in retained.items()],'items':report}
    if stock:
        require(sha1(stock.read_bytes()).hexdigest()==STOCK,'stock JAR')
        sheet=Image.new('RGB',(930,500),'#29343d');d=ImageDraw.Draw(sheet)
        with ZipFile(stock) as z:
            for i,(f,(_,_,name,_,ref)) in enumerate(EXPECTED.items()):
                x=i%3*310;y=i//3*250;d.text((x+4,y+5),f+' '+name,fill='white')
                try:stockim=Image.open(BytesIO(z.read('assets/minecraft/textures/item/'+ref+'.png'))).convert('RGBA')
                except KeyError:stockim=Image.open(BytesIO(z.read('assets/minecraft/textures/entity/shield_base.png'))).convert('RGBA')
                a=old[f].get(16,next(iter(old[f].values())));b=old[f].get(32,a)
                choices=[(a,'prior16' if 16 in old[f] else 'prior32'),(b,'prior32→16' if 32 in old[f] else 'same native16'),(new.get((f,16),a),'alt16' if (f,16) in new else 'keep original'),(new.get((f,32),stockim),'alt32→16' if (f,32) in new else 'stock')]
                for j,(bg,c) in enumerate((('#282828','white'),('#b9b2a8','black'))):
                    yy=y+27+j*100;d.rectangle((x+3,yy,x+305,yy+95),fill=bg)
                    for k,(im,label) in enumerate(choices):
                        px=x+6+k*76;d.text((px,yy+3),label,fill=c);n=im.resize((16,16),Image.Resampling.NEAREST);sheet.paste(n,(px,yy+25),n);big=n.resize((48,48),Image.Resampling.NEAREST);sheet.paste(big,(px+20,yy+22),big)
        sheet.save(out/'Private-Comparison.png');proof['privateStockComparisonSHA256']=sha256((out/'Private-Comparison.png').read_bytes()).hexdigest()
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for n in ('source','catalog','out'):p.add_argument(n,type=Path)
    p.add_argument('--stock',type=Path);a=p.parse_args();export(a.source,a.catalog,a.out,a.stock)
