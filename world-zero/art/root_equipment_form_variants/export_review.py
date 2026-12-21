"""Review-only alternatives for three early root equipment silhouettes."""
from argparse import ArgumentParser
from pathlib import Path
import ast
from PIL import Image
import base64
from collections import defaultdict
from hashlib import sha256
import json
import sys
from uuid import uuid5,NAMESPACE_URL

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'early_equipment_held_v2'))
from export_models import CAT,MATERIALS as BASE_MATERIALS,PATTERNS as BASE_PATTERNS,SIDES,require,unpack,rect,components,contains,raster,png
MATERIALS={**BASE_MATERIALS,'ice':'33556a 4d7f98 83b4c6 b4d9de ddf5ef','blue':'324c64 4c718a 7194ac 9db8c8 c5d9dd','frost':'5a91a8 83b7c7 b0d5de ddf5f1 f6fff7'}
PATTERNS={**BASE_PATTERNS,**{k:BASE_PATTERNS['violet'] for k in ('ice','blue','frost')}}
def atlas(mats):
    im=Image.new('RGB',(64,64),'#30333a')
    for j,key in enumerate(mats):
        palette=MATERIALS[key].split()
        for col,shift in enumerate((0,-1,0,-1,1,-1)):
            for y,line in enumerate(PATTERNS[key]):
                for x,k in enumerate(line):im.putpixel((col*8+x,j*8+y),tuple(bytes.fromhex(palette[max(0,min(4,int(k)+shift))])))
    return im

EXPECTED={'F001':('Bedrock Shield','archival_slot','Geodude','Guardian','shield'),
          'F008':('Glacier Bulwark','archival_slot','Bergmite','Guardian','shield'),
          'F013':('Nightwatch Longbow','archival_named_bow','Hoothoot','Hunter','weapon')}
WITNESSES={
 'F001':[(8.0,9.0,5.3),(2.1,4.0,7.0)],
 'F008':[(8.0,9.0,5.3),(3.0,4.0,7.0)],
 'F013':[(9.5,8.0,8.0),(9.0,10.5,8.0),(9.0,5.5,8.0)],
}
def build(row):
    f,name,slug=row['family'],row['name'],row['slug']
    require(f in EXPECTED and EXPECTED[f][0]==name and row['slot']==EXPECTED[f][4] and row['nameStatus']==EXPECTED[f][1] and slug==name.lower().replace(' ','_'),'exact archival label/status')
    parts=row['parts'];require(len({p[0] for p in parts})==len(parts),'unique cuboid label')
    for part in parts:
        n,g,m,a,b,angle,origin=unpack(part)
        require(m in MATERIALS and len(a)==len(b)==3 and all(0<=lo<hi<=16 for lo,hi in zip(a,b)),'legal volume')
        require(angle in (-45,-22.5,0,22.5,45) and all(0<=v<=16 for point in rect(part) for v in point),'legal rotated volume')
    connected=components(parts)
    require(len(connected)==1,'unexpected free geometry / merged prism '+name+' '+repr(connected))
    for witness in WITNESSES[f]:
        require(not any(contains(part,witness) for part in parts),'critical opening closed')
    mats=sorted({p[2] for p in parts});require(len(mats)<=8,'atlas exceeds tile lanes')
    tex=atlas(mats);im=raster(row);ns='origins_root_equipment_variant_review';ref=ns+':item/'+slug
    native=[];edit=[];groups=defaultdict(list)
    uid=lambda key:str(uuid5(NAMESPACE_URL,ns+'/'+slug+'/'+key))
    for part in parts:
        n,g,m,a,b,angle,origin=unpack(part)
        j=mats.index(m)*8
        uv={side:[i*8+.125,j+.125,i*8+7.875,j+7.875] for i,side in enumerate(SIDES)}
        native.append({'from':a,'to':b,'faces':{k:{'uv':[v/4 for v in u],'texture':'#atlas'} for k,u in uv.items()}})
        edit.append({'name':n,'uuid':uid(n),'type':'cube','from':a,'to':b,'origin':[8,8,8],'box_uv':False,'faces':{k:{'uv':u,'texture':0} for k,u in uv.items()}})
        if angle:
            native[-1]['rotation']={'axis':'z','angle':angle,'origin':origin,'rescale':False}
            edit[-1]['origin']=origin;edit[-1]['rotation']=[0,0,angle]
        groups[g].append(uid(n))
    display={'gui':{'rotation':[10,25,-10],'translation':[0,0,0],'scale':[.88]*3},'fixed':{'rotation':[0,180,0],'translation':[0,0,0],'scale':[.8]*3},'ground':{'rotation':[0,0,0],'translation':[0,1.9,0],'scale':[.55]*3}}
    for k,t in (('firstperson_righthand',[.7,1.2,0]),('firstperson_lefthand',[-.7,1.2,0]),('thirdperson_righthand',[0,1.8,1]),('thirdperson_lefthand',[0,1.8,1])):display[k]={'rotation':[0,0,0],'translation':t,'scale':[.7]*3}
    model={'gui_light':'front','ambientocclusion':False,'textures':{'atlas':ref,'particle':ref},'elements':native,'display':display}
    bb={'name':name,'meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'elements':edit,'display':display,
        'textures':[{'id':'0','uuid':uid('atlas'),'name':slug+'.png','width':64,'height':64,'uv_width':64,'uv_height':64,'source':'data:image/png;base64,'+base64.b64encode(png(tex)).decode(),'mode':'bitmap','saved':True}],
        'outliner':[{'name':g,'uuid':uid('group/'+g),'origin':[8,8,8],'children':ids,'export':True,'visibility':True} for g,ids in groups.items()]}
    proof={'family':f,'name':name,'slot':row['slot'],'nameStatus':row['nameStatus'],'cuboids':len(parts),'components':list(map(len,connected)),'openingWitnesses':WITNESSES[f],'spriteRGBA':sha256(im.tobytes()).hexdigest(),'atlasRGB':sha256(tex.tobytes()).hexdigest(),'modelCanonicalSHA256':sha256(json.dumps(model,sort_keys=True).encode()).hexdigest(),'visualApproval':False,'nativeClientVerified':False}
    return model,bb,tex,im,proof


def export(source,catalog,out):
    raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact Stage II catalog')
    reg=(ROOT/'equipment/signature_equipment_registry.py').read_bytes()
    early=ast.literal_eval(next(n.value for n in ast.parse(reg).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='EARLY' for t in n.targets)))
    unresolved={(f,label):(slot,status) for f,label,slot,page,status,_,_ in early if f in EXPECTED and label==EXPECTED[f][0]}
    require(unresolved=={(f,name):(slot,status) for f,(name,status,_,_,slot) in EXPECTED.items()},'canonical archival registry changed')
    doc=json.loads(raw);v=json.loads(source.read_text())
    require(v['schema']=='origins/root-equipment-form-variants/1' and v['unbound'] is True and v['catalogSHA256']==CAT,'unbound source')
    require({r['family'] for r in v['studies']}==set(EXPECTED) and len(v['studies'])==3,'exact archival rows')
    result=[]
    for row in v['studies']:
        f=row['family'];name,status,species,role,slot=EXPECTED[f]
        require(any(r['id']==f and r['species']==species and r['class']==role for r in doc['registry']),'canonical family and role')
        result.append((row,build(row)))
    out.mkdir()
    for row,(model,bb,tex,im,proof) in result:
        slug=row['slug'];(out/(slug+'.json')).write_text(json.dumps(model,indent=2)+'\n');(out/(slug+'.bbmodel')).write_text(json.dumps(bb,indent=2)+'\n')
        art=out/'assets/origins_root_equipment_variant_review/textures/item';art.mkdir(parents=True,exist_ok=True)
        (art/(slug+'.png')).write_bytes(png(tex));(out/(slug+'_inventory.png')).write_bytes(png(im))
    proof={'reviewOnly':True,'mountAuthorized':False,'nativeClientObserved':False,'signedResolvedSlotCountChanges':0,'previousPreviewReplaced':False,
           'sourceSHA256':sha256(source.read_bytes()).hexdigest(),'registrySHA256':sha256(reg).hexdigest(),'items':[r[1][4] for r in result]}
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser()
    for n in ('source','catalog','out'):p.add_argument(n,type=Path)
    a=p.parse_args();export(a.source,a.catalog,a.out)
