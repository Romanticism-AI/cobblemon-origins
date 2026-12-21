"""Comparative native inventory studies for six existing profession/gear identities."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
ART=HERE.parent;ROOT=ART.parent
sys.path.insert(0,str(ART/'canonical_inventory_alternatives'))
from export_review import render,require
sys.path.insert(0,str(ART))
from issued_material_sprite_batch import wrap_16,wrap_32,poultice_16,poultice_32
from workshop_sprite_redraw import draw
from starter_tool_sprites import IDS,art16,art32
from workshop_gear_sprite_review import ROUTES,artwork
from pixel_studio_workshop_revision import ALTERNATIVES,SOURCE_IDENTITIES
from pixel_studio_tools_specimens import DAILY_STUDIES
from pixel_studio_seed import glyph,connected

EXPECTED={
 'stormfern_wrap':('Stormfern Wrap','paper',423241,'Artisan'),
 'reedlock_poultice':('Reedlock Poultice','paper',423242,'Alchemist'),
 'frostiron_brace':('Frostiron Brace','iron_ingot',423240,'Artisan'),
 'cistern_fitting':('Cistern Fitting','copper_ingot',423244,'Artisan'),
}

def digest(im):return sha256(im.tobytes()).hexdigest()
def review(source):
    v=json.loads(source.read_text());require(v['schema']=='origins/profession-readability-v2/1' and v['unbound'] is True,'unbound review')
    chain=ROOT/'profession_chains.json';items=json.loads(chain.read_text())['items']
    for k,(name,carrier,cmd,producer) in EXPECTED.items():
        row=items[k];require((row['name'],row['base'],row['cmd'],row['producer'])==(name,carrier,cmd,producer),'exact profession identity changed')
    require(IDS['stormkeeper_shears']==('Stormkeeper Shears','origins_regional','shears',423230),'exact shears identity')
    kit=ROUTES['stillwing_repair_kit'];require((kit.name,kit.carrier,kit.cmd)==('Stillwing Repair Kit','paper',423212),'exact repair kit')
    old={'stormfern_wrap':(wrap_16(),wrap_32()),'reedlock_poultice':(poultice_16(),poultice_32()),
         'frostiron_brace':(draw('frostiron_brace',16),draw('frostiron_brace',32)),
         'cistern_fitting':(draw('cistern_fitting',16),draw('cistern_fitting',32)),
         'stormkeeper_shears':(art16('stormkeeper_shears'),art32('stormkeeper_shears')),
         'stillwing_repair_kit':(artwork('stillwing_repair_kit',16),artwork('stillwing_repair_kit',32))}
    data={};proof=[]
    def choose(key,name,im,scope,reason):
        require(im.mode=='RGBA' and im.size in ((16,16),(32,32)) and connected(im),'native raster connected')
        require(digest(im) not in {digest(x) for x in old[key]},'no visual difference')
        data[key]=(name,im,old[key])
        proof.append({'key':key,'name':name,'pixelGrid':list(im.size),'prior16RGBA':digest(old[key][0]),'prior32RGBA':digest(old[key][1]),
                      'candidateRGBA':digest(im),'scope':scope,'reason':reason,'nativeClientObserved':False,'mountAuthorized':False})
    for r in v['studies']:
        key=r['study'];name=r['manual']['name']
        require(key in EXPECTED and name==EXPECTED[key][0] and key not in data,'exact unique new row')
        choose(key,name,render(r),'new hand-authored native16 alternative',r['readability'])
    require(set(data)==set(EXPECTED),'missing new candidate')
    for r in v['retainedBetterSources']:
        k=r['key'];study=r['study'];name=r['name'];require(k in {'stillwing_repair_kit','stormkeeper_shears'} and k not in data,'invalid retained source')
        if k=='stillwing_repair_kit':
            require(name=='Stillwing Repair Kit' and SOURCE_IDENTITIES.get(study)==k,'exact retained kit study')
            _,_,rows,pal=next(r for r in ALTERNATIVES if r[0]==study)
            im=glyph(tuple((0,y,x) for y,x in enumerate(rows) if x!='.'*16),pal)
        else:
            source_row=next(x for x in DAILY_STUDIES if x[0]==study)
            require(source_row[0]==k and source_row[1]==name,'exact retained shears study')
            im=glyph(source_row[2],source_row[3])
        choose(k,name,im,'retained prior literal study; visually preferred over original',r['reason'])
    require(len(data)==6,'complete six review identities')
    large=v['largeOptional'];require(large['study']=='cistern_fitting_hand32' and large['manual']['name']=='Cistern Fitting','exact independent hand32 elbow')
    im=render(large);require(im.size==(32,32),'32px grid')
    proof.append({'key':'cistern_fitting','name':'Cistern Fitting','pixelGrid':[32,32],'candidateRGBA':digest(im),'scope':'new independent 32px alternative; not scaled from 16','reason':large['readability'],'nativeClientObserved':False,'mountAuthorized':False})
    wrap=v['retainedWrapComparator'];require(wrap['key']=='stormfern_wrap' and wrap['study']=='stormfern_wrap_short_roll' and wrap['name']==EXPECTED['stormfern_wrap'][0] and SOURCE_IDENTITIES.get(wrap['study'])=='stormfern_wrap','exact retained wrap comparison')
    _,_,rows,pal=next(r for r in ALTERNATIVES if r[0]==wrap['study']);retained=glyph(tuple((0,y,x) for y,x in enumerate(rows) if x!='.'*16),pal)
    require(connected(retained),'prior retained wrap continuity')
    proof.append({'key':'stormfern_wrap','name':wrap['name'],'pixelGrid':[16,16],'candidateRGBA':digest(retained),'scope':'retained previously-authored preferred roll over new tentative alternative','reason':wrap['reason'],'nativeClientObserved':False,'mountAuthorized':False})
    return data,im,{'schema':'origins/profession-readability-review/2','reviewOnly':True,'priorPackReplaced':False,'items':proof,
                    'exactProfessionChainsSourceSHA256':sha256(chain.read_bytes()).hexdigest()}
def export(source,out):
    data,large,proof=review(source);out.mkdir()
    for k,(_,im,_) in data.items():im.save(out/(k+'_alternative.png'))
    large.save(out/'cistern_fitting_hand32.png')
    _,_,rows,pal=next(r for r in ALTERNATIVES if r[0]=='stormfern_wrap_short_roll');glyph(tuple((0,y,x) for y,x in enumerate(rows) if x!='.'*16),pal).save(out/'stormfern_wrap_preferred_prior.png')
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();export(a.source,a.out)
