"""Independent review source for three early candidate equipment forms; no pack/selector."""
import argparse
import base64
from collections import defaultdict,deque
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
from PIL import Image

CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
MATERIALS={
 'wood':'382c32 57413d 755446 9b7461 cc9d76',
 'bronze':'523b2d 805a37 b68549 d6b077 ecd7a2',
 'plum':'2e253d 4b355a 6c4878 906b96 c4a2b8',
 'violet':'4c3868 7959a2 a67ad1 c59ae4 e6d1fa',
 'light':'986e83 bd95a3 d5b6b6 f2d6c6 fff1d4',
 'cloth':'532035 843449 b05260 d1717c f5a6a3',
 'rose':'583448 895168 ae6b81 d2949c f2c3bf',
 'iron':'272733 414451 656877 9293a3 cbccda',
 'glass':'31283e 614662 996d90 c998bb f1cce0',
}
PATTERNS={
 'wood':['22332222','22332212','22332212','22342212','22232212','22233212','22232212','22232212'],
 'bronze':['23333332','22233432','22222332','22222232','22122222','22222222','22212122','12222221'],
 'plum':['32323232','22222222','32323232','22222222','32323232','22222222','32323232','22222222'],
 'violet':['34433332','34433322','34333222','33333222','33332221','33322211','33222111','32221111'],
 'light':['34433332','33333222','33322222','33222221','33322222','33222221','32222221','32222211'],
 'cloth':['34433322','33433322','33322222','33223222','33122211','33222221','32222211','31222111'],
 'rose':['34433322','33433322','33322222','33223222','33122211','33222221','32222211','31222111'],
 'iron':['34444333','33433322','22321221','21222221','22232321','22222221','22122121','01111100'],
 'glass':['11222111','12333221','23344221','33433221','23322221','22222211','11211110','01111000'],
}
SIDES=('north','east','south','west','up','down')
EXPECTED={'F007':('Rift Scepter','Abra','Mage',2),'F010':('Harmony Ribbon','Chingling','Priest',1),'F013':('Nightglass Visor','Hoothoot','Hunter',1)}
WITNESSES={
 'F007':[(6.5,14.2,7.7),(9.4,14.2,7.7),(8,12.6,7.7)],
 'F010':[(8,13.6,8),(5.0,4.0,8),(11.19,4.6,9)],
 'F013':[(8,8.4,4.1),(8,9.6,9),(5,9.6,9),(11,9.6,9)],
}

def require(ok,msg):
    if not ok:raise ValueError(msg)
def png(im):
    out=BytesIO();im.save(out,'PNG');return out.getvalue()
def raster(row):
    art=row['art'];im=Image.new('RGBA',(16,16))
    require(len(art['rows'])==16 and all(len(r)==16 for r in art['rows']),'size')
    for y,line in enumerate(art['rows']):
        for x,k in enumerate(line):
            if k!='.':im.putpixel((x,y),(*bytes.fromhex(art['palette'][k]),255))
    pts={(x,y) for y in range(16) for x in range(16) if im.getpixel((x,y))[3]}
    q=deque([next(iter(pts))]);seen=set()
    while q:
        x,y=q.popleft()
        if (x,y) in seen:continue
        seen.add((x,y))
        q.extend((a,b) for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if (a,b) in pts and (a,b) not in seen)
    require(seen==pts and sha256(im.tobytes()).hexdigest()==art['sha256'],'exact hand art')
    require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16,'transparent margin')
    return im
def atlas(mats):
    im=Image.new('RGB',(64,64),'#302c34')
    for j,key in enumerate(mats):
        palette=MATERIALS[key].split()
        for col,shift in enumerate((0,-1,0,-1,1,-1)):
            for y,line in enumerate(PATTERNS[key]):
                for x,k in enumerate(line):
                    im.putpixel((col*8+x,j*8+y),tuple(bytes.fromhex(palette[max(0,min(4,int(k)+shift))])))
    return im
def unpack(part):
    n,g,m,a,b,*rotation=part
    angle=rotation[0] if rotation else 0
    origin=rotation[1] if rotation else [(x+y)/2 for x,y in zip(a,b)]
    return n,g,m,a,b,angle,origin
def rotate(p,x,y,inverse=False):
    _,_,_,_,_,ang,o=unpack(p);theta=math.radians(-ang if inverse else ang)
    c,s=math.cos(theta),math.sin(theta);u,v=x-o[0],y-o[1]
    return o[0]+u*c-v*s,o[1]+u*s+v*c
def rect(p):
    _,_,_,a,b,_,_=unpack(p)
    return [rotate(p,x,y) for x,y in ((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1]))]
def contains(p,w):
    _,_,_,a,b,_,_=unpack(p);x,y=rotate(p,w[0],w[1],True)
    return all(lo<v<hi for lo,v,hi in zip(a,(x,y,w[2]),b))
def components(parts):
    def overlap(a,b):
        if max(a[3][2],b[3][2])>=min(a[4][2],b[4][2]):return False
        A,B=rect(a),rect(b)
        for ring in (A,B):
            for i in range(2):
                x,y=ring[i];X,Y=ring[i+1]
                u,v=Y-y,x-X
                P=[a*u+b*v for a,b in A];Q=[a*u+b*v for a,b in B]
                if max(min(P),min(Q))>=min(max(P),max(Q))-1e-7:return False
        return True
    remaining=set(range(len(parts)));result=[]
    while remaining:
        q=[remaining.pop()];cluster=[]
        while q:
            i=q.pop();cluster.append(parts[i][0])
            neighbors={j for j in remaining if overlap(parts[i],parts[j])}
            remaining-=neighbors;q+=neighbors
        result.append(sorted(cluster))
    return result
def build(row):
    f,name,slug=row['family'],row['name'],row['slug']
    require(f in EXPECTED and EXPECTED[f][0]==name and slug==name.lower().replace(' ','_'),'exact name')
    parts=row['parts'];require(len({p[0] for p in parts})==len(parts),'unique cuboid label')
    for part in parts:
        n,g,m,a,b,angle,origin=unpack(part)
        require(m in MATERIALS and len(a)==len(b)==3 and all(0<=lo<hi<=16 for lo,hi in zip(a,b)),'legal volume')
        require(angle in (-45,-22.5,0,22.5,45) and all(0<=v<=16 for point in rect(part) for v in point),'legal rotated volume')
    connected=components(parts)
    require(len(connected)==EXPECTED[f][3],'unexpected free geometry / merged prism '+name+' '+repr(connected))
    for witness in WITNESSES[f]:
        require(not any(contains(part,witness) for part in parts),'critical opening closed')
    mats=sorted({p[2] for p in parts});require(len(mats)<=8,'atlas exceeds tile lanes')
    tex=atlas(mats);im=raster(row);ns='origins_early_equipment_review';ref=ns+':item/'+slug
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
    display={k:{'rotation':r,'translation':t,'scale':[s]*3} for k,(r,t,s) in row['display'].items()}
    model={'gui_light':'front','ambientocclusion':False,'textures':{'atlas':ref,'particle':ref},'elements':native,'display':display}
    bb={'name':name+' (held study)','meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'elements':edit,'display':display,
        'textures':[{'id':'0','uuid':uid('atlas'),'name':slug+'.png','width':64,'height':64,'uv_width':64,'uv_height':64,'source':'data:image/png;base64,'+base64.b64encode(png(tex)).decode(),'mode':'bitmap','saved':True}],
        'outliner':[{'name':g,'uuid':uid('group/'+g),'origin':[8,8,8],'children':ids,'export':True,'visibility':True} for g,ids in groups.items()]}
    proof={'family':f,'name':name,'cuboids':len(parts),'components':list(map(len,connected)),'openingWitnesses':WITNESSES[f],'spriteRGBA':sha256(im.tobytes()).hexdigest(),'atlasRGB':sha256(tex.tobytes()).hexdigest(),'modelCanonicalSHA256':sha256(json.dumps(model,sort_keys=True).encode()).hexdigest(),'visualApproval':False,'nativeClientVerified':False}
    return model,bb,tex,im,proof

def export(source,catalog,out):
    raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact canonical Stage II')
    doc=json.loads(raw);v=json.loads(source.read_text())
    require(v['schema']=='origins/early-equipment-held-v2/1' and v['unbound'] is True and v['catalogSHA256']==CAT,'unbound source')
    require({r['family'] for r in v['studies']}==set(EXPECTED) and len(v['studies'])==3,'exact candidate set')
    result=[]
    for row in v['studies']:
        f=row['family'];name,species,role,_=EXPECTED[f]
        require(any(r['id']==f and r['species']==species and r['class']==role for r in doc['registry']),'canonical association')
        require(any(n.startswith(f+':') and (name in n or f=='F013' and 'visor' in n) for n in doc['approvedNotes']),'reviewed concept/name missing')
        result.append((row,build(row)))
    out.mkdir()
    for row,(model,bb,tex,im,proof) in result:
        slug=row['slug'];(out/(slug+'.json')).write_text(json.dumps(model,indent=2)+'\n');(out/(slug+'.bbmodel')).write_text(json.dumps(bb,indent=2)+'\n')
        art=out/'assets/origins_early_equipment_review/textures/item';art.mkdir(parents=True,exist_ok=True)
        (art/(slug+'.png')).write_bytes(png(tex));(out/(slug+'_inventory.png')).write_bytes(png(im))
    proof={'reviewOnly':True,'mountAuthorized':False,'nativeClientObserved':False,'sourceSHA256':sha256(source.read_bytes()).hexdigest(),'items':[r[1][4] for r in result]}
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','catalog','out'):p.add_argument(n,type=Path)
    a=p.parse_args();export(a.source,a.catalog,a.out)
