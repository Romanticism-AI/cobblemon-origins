"""Review a cohesive six-class early-root icon cohort; no starter availability, mount, or issuance claim."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256,sha1
from pathlib import Path
from PIL import Image,ImageDraw
from io import BytesIO
from zipfile import ZipFile
import json,sys
from review_icons import compare,require,digest,EXPECTED,STOCK,ART
HERE=Path(__file__).parent
sys.path.insert(0,str(ART/'early_equipment_held_v2'))
from export_models import CAT
# The prior roster includes five early roots; Mage adds the exact F007 study.
SET={'F001':('Geodude','Guardian','Stonefist Gauntlets','iron_ingot'),
     'F002':('Igglybuff','Priest','Lullaby Microphone','stick'),
     'F004':('Pidgey','Hunter','Windfeather Bow','bow'),
     'F006':('Rattata','Rogue','Twin Incisors','iron_sword'),
     'F007':('Abra','Mage','Rift Scepter','blaze_rod'),
     'F009':('Buizel','Warrior','Twinfin Glaive','trident')}
def raster32(r):
    p=r['proof'];rows=r['rows'];require(len(rows)==32 and all(len(line)==32 for line in rows),'native hand32 grid')
    im=Image.new('RGBA',(32,32));pts=set()
    for y,line in enumerate(rows):
        for x,k in enumerate(line):
            if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255));pts.add((x,y))
    remaining=set(pts);counts=[]
    while remaining:
        q=[remaining.pop()];c=set(q)
        while q:
            x,y=q.pop()
            for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if (a,b) in remaining:remaining.remove((a,b));q.append((a,b));c.add((a,b))
        counts.append(len(c))
    require(sorted(counts)==p['components'] and len(pts)==p['opaque'] and list(im.getbbox())==p['bbox']
            and digest(im)==p['rgbaSha256'],'exact hand32 pixels')
    require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<32,'hand32 transparent boundary')
    return im
def export(source,hand32,catalog,out,stock=None):
    raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact Stage II source')
    reg={x['id']:(x['species'],x['class']) for x in json.loads(raw)['registry']}
    require(all(reg[f]==(s,r) for f,(s,r,_,_) in SET.items()),'exact species/class roots')
    old,new,proof=compare(source,catalog)
    v=json.loads(hand32.read_text());require(v['schema']=='origins/iconic-inventory-hand32-review/1' and v['unbound'] is True and v['catalogSHA256']==CAT,'independent hand32 scope')
    larger={}
    for r in v['studies']:
        f=r['family'];require(f in ('F001','F009') and f not in larger and r['name']==SET[f][2],'exact large icon row')
        larger[f]=raster32(r)
    require(set(larger)=={'F001','F009'},'large source incomplete')
    # F007 independent previously hand-keyed source; reconstruct exact raw grid.
    mage=next(r for r in json.loads((ART/'early_equipment_held_v2/hand32_alternatives.json').read_text())['studies'] if r['family']=='F007')
    compat={**mage,'proof':{'components':mage['components'],'opaque':mage['opaque'],'bbox':mage['bbox'],'rgbaSha256':mage['rgbaSHA256']}}
    require(mage['slug']=='rift_scepter','exact Mage equipment name')
    new['F007']=raster32(compat)
    old['F007']=Image.new('RGBA',(32,32))
    # Prior is the exact editable Rift Scepter hand32 source, not a blank proxy.
    import importlib.util
    sys.path.insert(0,str(ART/'pursuit_horn'))
    sp=importlib.util.spec_from_file_location('rift_prior',ART/'rift_scepter_editable/export_rift_scepter_review.py')
    module=importlib.util.module_from_spec(sp);sp.loader.exec_module(module)
    old['F007']=module.compile_assets(json.loads((ART/'rift_scepter_editable/rift_scepter_source.json').read_text()))[3]
    # Existing native16 candidates retained where more legible than projected alternatives.
    chosen=dict(new);chosen['F001']=larger['F001'];chosen['F009']=larger['F009']
    reasons={'F001':'Two individual rocky gloves with knuckle seams and visible cuff at hand32 instead of one glove/rock clump; 16 projection still small.',
             'F002':'Native frontal grille and grip read microphone more directly than projected yoke; full hand32 yoke retained separately.',
             'F004':'New broad pale wood curve, green grip, straight string communicate bow silhouette.',
             'F006':'Two deliberately separate curved ivory blades with distinct grips, clearer pair.',
             'F007':'Existing newly authored exact hand32 staff with open aperture reads better than 16 hook variant.',
             'F009':'New hand32 asymmetrical twin broad marine fins on shared shaft, less like generic fork than native16; retains blade/polearm ambiguity.'}
    records=[];out.mkdir()
    for f,(species,role,name,_) in SET.items():
        im=chosen[f];im.save(out/(name.lower().replace(' ','_')+'.png'))
        records.append({'family':f,'species':species,'role':role,'name':name,'nativeSize':list(im.size),
                        'candidateRGBA':digest(im),'priorRGBA':digest(old[f]),'reason':reasons[f],'mountAuthorized':False,'visualHold':True})
    if stock:
        require(sha1(stock.read_bytes()).hexdigest()==STOCK,'exact stock client')
        sheet=Image.new('RGB',(870,540),'#25333d');d=ImageDraw.Draw(sheet)
        with ZipFile(stock) as z:
            for n,(f,(species,role,name,ref)) in enumerate(SET.items()):
                x=n%3*290;y=n//3*270;d.text((x+5,y+5),role+' · '+name,fill='white')
                stockim=Image.open(BytesIO(z.read('assets/minecraft/textures/item/'+ref+'.png'))).convert('RGBA')
                for j,(bg,c) in enumerate((('#282828','white'),('#b9b2a8','black'))):
                    yy=y+29+j*105;d.rectangle((x+3,yy,x+285,yy+99),fill=bg)
                    for k,(im,label) in enumerate(((old[f],'prior→16'),(chosen[f],'cohort→16'),(chosen[f],'native grid'),(stockim,'stock'))):
                        px=x+8+k*70;d.text((px,yy+2),label,fill=c)
                        n=im if label=='native grid' else im.resize((16,16),Image.Resampling.NEAREST)
                        sheet.paste(n,(px,yy+20),n)
                        big=n.resize((48,48),Image.Resampling.NEAREST);sheet.paste(big,(px+8,yy+45),big)
        sheet.save(out/'Private-Cohort-Comparison.png')
    summary={'schema':'origins/six-class-early-icon-cohort-review/1','reviewOnly':True,'starterAvailabilityClaimed':False,
             'nativeClientObserved':False,'priorPackReplaced':False,'cohesiveStyle':'dark clustered outline; limited 4–8 color material palette; neutral warm/cold core with restrained class accent; unscaled hand grid; actual 16px comparison',
             'items':records}
    if stock:summary['privateComparisonSHA256']=sha256((out/'Private-Cohort-Comparison.png').read_bytes()).hexdigest()
    (out/'Proof.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for n in ('source','hand32','catalog','out'):p.add_argument(n,type=Path)
    p.add_argument('--stock',type=Path);a=p.parse_args();export(a.source,a.hand32,a.catalog,a.out,a.stock)
