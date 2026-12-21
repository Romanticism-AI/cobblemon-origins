"""Exact crafted supply/tool art comparison; no recipe/model selector changes."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256,sha1
from PIL import Image,ImageDraw,ImageFont
from zipfile import ZipFile
from io import BytesIO
import json,sys,importlib.util,ast
HERE=Path(__file__).resolve().parent;ART=HERE.parent;ROOT=ART.parent
sys.path.insert(0,str(ART))
sys.path.insert(0,str(ART/'profession_readability_v2'))
from review_profession import review as profession_review
from pixel_studio_materials import MATERIAL_STUDIES
from pixel_studio_seed import glyph
from pixel_studio_workshop_revision import ALTERNATIVES
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(im):return sha256(im.tobytes()).hexdigest()
def mod(folder,filename,name):
 p=ART/folder;sys.path.insert(0,str(p))
 spec=importlib.util.spec_from_file_location(name,p/filename);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 sys.path.pop(0);return m
REG=mod('regional_optional_profession_icons','review.py','regional_existing_icons')
SOURCE_SHA='92126c7d2209d2dbeff43948edd68f83b411fc47fd626d64ef7a20ec4657039a'
STOCK='30c73b1c5da787909b2f73340419fdf13b9def88'
CORE={'frostiron_brace','stormfern_wrap','reedlock_poultice','blackglass_rivet','cistern_fitting','meltwater_cake','frostpine_binding'}
OPTIONAL={'meltwater_lantern_salve','blackglass_survey_chalk','rushwater_trail_ration','cinder_cap_crumble'}
NEW=(CORE-{'cistern_fitting'})|OPTIONAL|{'stillwing_repair_kit','frostiron_ingot'}
RETAIN={'cistern_fitting','rootweave_shears'}
ALL=NEW|RETAIN
NAMES={'frostiron_ingot':'Frostiron Ingot','stillwing_repair_kit':'Stillwing Repair Kit','rootweave_shears':'Rootweave Shears'}
def contracts():
 data=json.loads((ROOT/'profession_chains.json').read_text());recipe={r['output']:r for r in data['recipes']}
 require(set(recipe)==CORE,'exact core output list changed')
 out={}
 for k in CORE:
    r=data['items'][k];require(recipe[k]['id']==k and r['producer']==recipe[k]['profession'],'exact core recipe identity')
    out[k]={'name':r['name'],'carrier':r['base'],'cmd':r['cmd'],'source':'profession_chains.json','inputs':recipe[k]['inputs'],'dormantSource':recipe[k].get('dormant_source',False)}
 for k in OPTIONAL:
    r=REG.exact_canonical_source(k);out[k]={**r,'cmd':None,'optionalEconomySource':True}
 kit=(ROOT/'canonical_repair_kit.py').read_text();require("give('paper',423212,'kit:1b','Stillwing Repair Kit'" in kit and 'Two genuine Frostpine Timber' in kit,'exact paid kit source')
 out['stillwing_repair_kit']={'name':NAMES['stillwing_repair_kit'],'carrier':'paper','cmd':423212,'source':'canonical_repair_kit.py','inputs':{'frostpine_timber':2}}
 tier=(ROOT/'wildlife/stormlee_herbalist_tier2.py').read_text();require('CMD=423274' in tier and "NAME='Rootweave Shears'" in tier and 'The Q2 Wrap paid' in tier,'exact tool qualification')
 out['rootweave_shears']={'name':NAMES['rootweave_shears'],'carrier':'shears','cmd':423274,'source':'wildlife/stormlee_herbalist_tier2.py','qualificationOnly':True}
 ing=data['items']['frostiron_ingot'];require(ing['base']=='iron_ingot' and 'ingot:1b' in ing['external'],'exact recipe input ingot')
 train=(ROOT/'continental/frostiron_training.py').read_text();require('ORE_MODEL,INGOT_MODEL=423213,423214' in train and "'iron_ingot',INGOT_MODEL" in train,'exact scoped smelt source')
 forge=(ROOT/'forge_economy.py').read_text();require("give('iron_ingot',1,1,'Frostiron Ingot Q1','ingot')" in forge and "423213 if kind=='ore' else 423214" in forge,'exact legacy smelt output')
 out['frostiron_ingot']={'name':NAMES['frostiron_ingot'],'carrier':'iron_ingot','cmd':423214,'source':'forge_economy.py','legacyRecipeInput':True,'trainingCustodyDistinct':True,'supervisedTrainingSourceSHA256':sha256((ROOT/'continental/frostiron_training.py').read_bytes()).hexdigest()}
 require(set(out)==ALL,'exact roster')
 for r in out.values():r['sourceSHA256']=sha256((ROOT/r['source']).read_bytes()).hexdigest()
 return out
def prior():
 data,large,proof=profession_review(ART/'profession_readability_v2/manual.json')
 choices={k:data[k][1] for k in ('frostiron_brace','reedlock_poultice','stillwing_repair_kit')}
 _,_,rows,pal=next(r for r in ALTERNATIVES if r[0]=='stormfern_wrap_short_roll')
 choices['stormfern_wrap']=glyph(tuple((0,y,x) for y,x in enumerate(rows) if x!='.'*16),pal)
 choices['cistern_fitting']=large
 rv=mod('blackglass-rivet-review','review.py','rivet_existing');choices['blackglass_rivet']=rv.draw()
 cake=mod('trail-cake-hull-review','export.py','cake_existing');v=json.loads((ART/'trail-cake-hull-review/pixels.json').read_text());choices['meltwater_cake']=cake.draw_candidate(v['sprites']['trail_cake'])
 root=mod('rootweave-shears-review','export.py','rootweave_existing');choices['rootweave_shears']=root.icon()
 old=json.loads((ART/'regional_optional_profession_icons/manual.json').read_text())
 for r in old['studies']:
    if r['key'] in OPTIONAL:choices[r['key']]=REG.raster(r)
 k,n,rs,pal,_=next(r for r in MATERIAL_STUDIES if r[0]=='frostiron_ingot');choices[k]=glyph(rs,pal)
 require(set(choices)==ALL-{'frostpine_binding'},'exact prior authored source coverage')
 return choices
def raster(r):
 n=r['size'];require(n==32 and len(r['rows'])==32 and all(len(s)==32 for s in r['rows']),'hand32 only')
 im=Image.new('RGBA',(32,32));pts=set()
 for y,row in enumerate(r['rows']):
    for x,k in enumerate(row):
        if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255));pts.add((x,y))
 remain=set(pts);c=[]
 while remain:
    q=[remain.pop()];s=set(q)
    while q:
       x,y=q.pop()
       for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
          if (a,b) in remain:remain.remove((a,b));q.append((a,b));s.add((a,b))
    c.append(len(s))
 v=r['proof'];require(sorted(c)==v['components'] and len(pts)==v['opaque'] and list(im.getbbox())==v['bounds'] and digest(im)==v['rgbaSHA256'],'exact keyed pixel witness')
 require(len(c)==(2 if r['key']=='cinder_cap_crumble' else 1) and min(c)>=10,'deliberate small crumble piece only')
 require(min(im.getbbox()[:2])>=2 and max(im.getbbox()[2:])<=30,'transparent margin')
 return im
def review(source):
 require(sha256(source.read_bytes()).hexdigest()==SOURCE_SHA,'exact final hand-keyed source');c=contracts();ex=prior();new={};rows=[];v=json.loads(source.read_text());require(v['schema']=='origins/profession-supply-hand32-review/1' and v['unbound'] is True,'unbound review')
 for r in v['studies']:
    k=r['key'];require(k in NEW and k not in new and r['name']==c[k]['name'],'exact recipe label')
    im=raster(r);new[k]=im
    rows.append({'key':k,**c[k],'priorNativeSize':list(ex[k].size) if k in ex else None,'priorRGBA':digest(ex[k]) if k in ex else None,'newHand32RGBA':digest(im),'newNearest16RGBA':digest(im.resize((16,16),Image.Resampling.NEAREST)),'reason':r['reason'],'visualHold':True,'mountAuthorized':False})
 require(set(new)==NEW,'exact twelve new supply studies')
 for k in sorted(RETAIN):rows.append({'key':k,**c[k],'retainedExistingNativeSize':list(ex[k].size),'retainedExistingRGBA':digest(ex[k]),'reason':'Prior hand32 shape remains stronger; rejected unnecessary duplicate redraw.' if k=='cistern_fitting' else 'Existing native32 precision pruning shears already communicate distinct Tier II tool; retained rather than duplicate.','visualHold':True,'mountAuthorized':False})
 return ex,new,{'reviewOnly':True,'runtimeChanged':False,'nativeClientObserved':False,'mountAuthorized':False,'selectorAssigned':False,'priorPackReplaced':False,'items':rows}
def export(source,out,stock=None):
 ex,new,p=review(source);out.mkdir()
 for k,im in new.items():im.save(out/(k+'_hand32.png'))
 for k in RETAIN:ex[k].save(out/(k+'_retained.png'))
 def make(stockz=None):
    perrow=2;cell=160;colw=cell*(4 if stockz else 3)+8;height=183
    s=Image.new('RGB',(perrow*colw,35+height*((len(p['items'])+1)//perrow)),'#29343d');d=ImageDraw.Draw(s);f=ImageFont.load_default(size=12)
    d.text((8,7),'ORIGINS | Profession supplies: actual native 1x, integer pixel zoom, nearest16 comparison | review art only',font=f,fill='#ead8b2')
    for i,r in enumerate(p['items']):
       k=r['key'];x=i%perrow*colw;y=33+i//perrow*height;d.text((x+5,y+4),r['name']+(' [retained]' if k in RETAIN else ''),font=f,fill='white')
       im=new.get(k,ex.get(k));choices=[('Prior authored',ex.get(k)),('Native32 review',im),('Nearest16',im.resize((16,16),Image.Resampling.NEAREST))]
       if stockz:
          path='assets/minecraft/textures/item/'+r['carrier']+'.png';choices.append(('Stock carrier',Image.open(BytesIO(stockz.read(path))).convert('RGBA')))
       for j,(label,pic) in enumerate(choices):
          xx=x+5+j*cell;d.text((xx,y+23),label,font=f,fill='#e4d9b9')
          for z,bg in enumerate(('#b8bdb3','#252b2d')):
             yy=y+40+z*70;d.rectangle((xx,yy,xx+155,yy+67),fill=bg)
             if pic:
                s.paste(pic,(xx+9,yy+10),pic);big=pic.resize((64,64),Image.Resampling.NEAREST);s.paste(big,(xx+66,yy+2),big)
             else:d.text((xx+8,yy+22),'No exact prior study',font=f,fill='#202020' if z==0 else '#fff')
    return s
 make().save(out/'Review.png');p['stockFreeReviewSHA256']=sha256((out/'Review.png').read_bytes()).hexdigest()
 if stock:
    require(sha1(stock.read_bytes()).hexdigest()==STOCK,'exact signed client')
    with ZipFile(stock) as z:make(z).save(out/'Private-Stock-Comparison.png')
    p['privateStockComparisonSHA256']=sha256((out/'Private-Stock-Comparison.png').read_bytes()).hexdigest()
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--stock',type=Path);a=p.parse_args();export(a.source,a.out,a.stock)
