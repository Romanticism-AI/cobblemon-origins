"""Compile original solids, embedded editor textures, wearable trims and model predicates."""
from base64 import b64encode
from collections import defaultdict
from hashlib import sha1
import json
from struct import pack
from uuid import uuid5,NAMESPACE_URL
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from zlib import crc32,compress

from cosmetics import ROOT,BUILD,NS,ARMOR,designs
from geometry import sculpt

FACES=('north','east','south','west','up','down')
IDS=('Sombra','Esmalte','Insignia','Luz','Relieve','Bisel','Reflejo','Cuero')


def palette(d):
    def rgb(key): return bytes.fromhex(d[key])
    def tint(c,k,add=0): return bytes(min(255,int(i*k)+add) for i in c)
    mid,edge=rgb('base'),rgb('accent')
    return [rgb('shadow'),mid,edge,b'\xff\xf6\xe2',tint(mid,.68),tint(mid,.66,85),
            tint(edge,.59,100),b'\x61\x37\x31']


def png(w,h,pixel):
    def chunk(tag,b): return pack('>I',len(b))+tag+b+pack('>I',crc32(tag+b))
    rows=b''.join(b'\0'+b''.join(pixel(x,y) for x in range(w)) for y in range(h))
    assert len(rows)==h*(1+w*4)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack('>IIBBBBB',w,h,8,6,0,0,0))
            +chunk(b'IDAT',compress(rows,9))+chunk(b'IEND',b''))


def enamel(colors):
    def pixel(x,y):
        base=colors[x//8+4*(y//16)]
        diff=(6 if y%8==0 or x%8==0 else -11 if x%8==7 or y%8==7 else 0)+((x*3+y*7)%5-2)*2
        return bytes(max(0,min(255,i+diff)) for i in base)+b'\xff'
    return png(32,32,pixel)


def trim(d,colors):
    # Vanilla model UVs, 2x texel density. The panel wraps around arms and legs.
    pixels={}
    def fill(x,y,w,h,c):
        for j in range(y,y+h):
            for i in range(x,x+w): pixels[i,j]=colors[c]+b'\xff'
    def crest(x,y,u):
        for j,line in enumerate(d['crest'].split('/')):
            for i,k in enumerate(line):
                if k!='.': fill(x+i*u,y+j*u,u,u,2 if k=='+' else 5)
    n=int(d['stage'])
    kind=d['kind']
    if kind=='boots':
        fill(0,51,32,13,4)
        fill(0,51,32,2,2)
        fill(0,61,32,3,0)
        fill(8,32,16,8,7)
        for j in range(n): fill(j*3,54,2,6,1)
        crest(10,54,1)
        crest(26,54,1)
    else:
        for x,w in ((32,48),(80,32)):
            fill(x,40,w,24,1)
            fill(x+8,32,w//2,8,4)
            fill(x,40,w,2,5)
            fill(x,60,w,4,0)
            fill(x,61,w,1,2)
            for j in range(n): fill(x,57-j*3,w,1,4)
        for dx in (40,64):
            for i in range(8):
                fill(dx+i,40,1,8-i,0)
                fill(dx+15-i,40,1,8-i,0)
                fill(dx+i,48-i,1,1,2)
                fill(dx+15-i,48-i,1,1,2)
            if kind=='cloak' and dx==64:
                fill(dx,40,16,24,4)
                for i in range(0,16,3): fill(dx+i,41,1,21,1)
                crest(dx+1,44,3)
            else:
                fill(dx+2,48,12,12,0)
                crest(dx+3,49,2)
        for dx in (80,88,96,104):
            fill(dx,41,8,3+n,4)
            fill(dx,44+n,8,1,2)
            if kind=='gauntlets':
                fill(dx,49,8,14,0)
                for j in range(n): fill(dx,49+j*2,8,1,2 if j==0 else 4)
                crest(dx+1,55,1)
            if kind=='robe': fill(dx,57,8,3,2)
    return png(128,64,lambda x,y:pixels.get((x,y),bytes(4)))


def template(d):
    kind,n=d['kind'],int(d['stage'])-1
    if kind=='charm': return 'amethyst_shard'
    if kind in ('bow','crossbow','shield'): return kind
    if kind in ('chestplate','gauntlets'): return ('chainmail','iron','diamond')[n]+'_chestplate'
    if kind=='boots': return 'leather_boots'
    if kind in ARMOR: return 'leather_chestplate'
    return ('stone','iron','diamond')[n]+'_sword'


def variants(k):
    yield 'idle',{}
    if k in ('bow','crossbow'):
        yield 'pull0',{'pulling':1}
        yield 'pull1',{'pulling':1,'pull':.65 if k=='bow' else .58}
        yield 'pull2',{'pulling':1,'pull':.9 if k=='bow' else 1}
    if k=='crossbow':
        yield 'charged',{'charged':1}
        yield 'firework',{'charged':1,'firework':1}
    if k=='shield': yield 'block',{'blocking':1}


def display(k,state):
    def pose(r,t,s): return dict(rotation=r,translation=t,scale=[s]*3)
    gear=k in ARMOR or k=='shield'
    result={'gui':pose([17,-27,0 if gear else -28],[0,0,0],.78 if gear else .79),
            'ground':pose([0,0,0],[0,3,0],.42),'fixed':pose([0,180,0],[0,0,0],.78)}
    for side in ('righthand','lefthand'):
        first=pose([0,-58,21],[1,2,0],.75)
        third=pose([0,90,-13],[0,5,1],.96)
        if k=='bow':
            first=pose([0,-90,22],[1,3,1],.71)
            third=pose([-80,260,-40],[-1,-2,2.5],.9)
        if k=='crossbow':
            first=pose([-90,0,-55],[1,3,1],.7)
            third=pose([-90,0,-60],[2,0,-3],.9)
        if k=='shield':
            first=pose([0,165,0],[-6,1,-5],1) if state=='block' else pose([0,125,0],[-2,-3,-3],.96)
            third=pose([0,180 if state=='block' else 90,0],[0,2,-3],1)
        result['firstperson_'+side]=first
        result['thirdperson_'+side]=third
    return result


def build_mesh(d,cubes,state):
    texture=NS+':item/'+d['id']
    out=dict(textures={'0':texture,'particle':texture},elements=[],display=display(d['kind'],state))
    for *coords,c in cubes:
        u,v=c%4*4,c//4*8
        faces={name:{'uv':[u+.25,v+.25,u+3.75,v+3.75],'texture':'#0'} for name in FACES}
        element={'faces':faces}
        for label,sign in (('from',-1),('to',1)):
            element[label]=[round(coords[i]+8+sign*coords[i+3]/2,4) for i in range(3)]
            assert all(-16<=p<=32 for p in element[label])
        out['elements'].append(element)
    return out


def editor(d,mesh,cubes,texture):
    uuid=lambda key:str(uuid5(NAMESPACE_URL,NS+'/'+d['id']+'/'+str(key)))
    elements=[]
    groups=defaultdict(list)
    for i,(e,box) in enumerate(zip(mesh['elements'],cubes)):
        group=box[6]
        faces={k:dict(v,texture=0) for k,v in e['faces'].items()}
        elements.append(dict(e,name=IDS[group]+str(i),uuid=uuid(i),faces=faces,type='cube',box_uv=False,origin=[8,8,8]))
        groups[group].append(uuid(i))
    return {'meta':dict(format_version='4.10',model_format='java_block',box_uv=False),'name':d['name'],
            'resolution':dict(width=16,height=16),'elements':elements,'display':mesh['display'],
            'outliner':[dict(name=IDS[k],uuid=uuid('g'+str(k)),children=ids,origin=[8,8,8]) for k,ids in groups.items()],
            'textures':[dict(id='0',uuid=uuid('texture'),name=d['id']+'.png',namespace=NS,folder='item',
                             source='data:image/png;base64,'+b64encode(texture).decode(),mode='bitmap',internal=True)]}


def fallback(k):
    # Keep untagged items and their ordinary animation/trim predicates available.
    if k=='shield':
        model={'parent':'builtin/entity','textures':{'particle':'block/dark_oak_planks'},'gui_light':'front'}
        model['display']=display(k,'idle')
        model['display']['gui']=dict(rotation=[15,-25,-5],translation=[2,3,0],scale=[.65]*3)
        for hand in ('righthand','lefthand'):
            right=hand=='righthand'
            model['display']['thirdperson_'+hand]=dict(rotation=[0,90,0],translation=[10,6,-4 if right else 12],scale=[1]*3)
            model['display']['firstperson_'+hand]=dict(rotation=[0,180,5],translation=[-10 if right else 10,2,-10],scale=[1.25]*3)
    else:
        model={'parent':'item/'+('handheld' if k.endswith('sword') else 'generated'),
               'textures':{'layer0':'item/'+('crossbow_standby' if k=='crossbow' else k)}}
        if k.startswith('leather'): model['textures']['layer1']='item/'+k+'_overlay'
        if k in ('bow','crossbow'): model['display']={key:v for key,v in display(k,'idle').items() if 'person' in key}
    rules=[]
    for state,predicate in variants(k):
        if state=='idle': continue
        suffix={'block':'blocking','charged':'arrow'}.get(state,state.replace('pull','pulling_'))
        rules.append(dict(predicate=predicate,model='minecraft:item/'+k+'_'+suffix))
    if k.endswith(('chestplate','boots')):
        for i,material in enumerate('quartz iron netherite redstone copper gold emerald diamond lapis amethyst'.split(),1):
            suffix=material+('_darker' if k.startswith(material+'_') else '')
            rules.append(dict(predicate={'trim_type':i/10},model='minecraft:item/'+k+'_'+suffix+'_trim'))
    return model,rules


def write(z,name,obj):
    info=ZipInfo(name)
    info.compress_type=ZIP_DEFLATED
    if not isinstance(obj,bytes): obj=json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode()
    z.writestr(info,obj)


def export():
    BUILD.mkdir(exist_ok=True)
    packfile=BUILD/'ORIGINS-Models.zip'
    atlas=[]
    catalogue=[]
    overrides=defaultdict(list)
    shapes=set()
    masks=set()
    total=0
    root='assets/'+NS+'/'
    with ZipFile(packfile,'w') as z, ZipFile(BUILD/'ORIGINS-Blockbench.zip','w') as bb:
        write(z,'pack.mcmeta',{'pack':{'pack_format':34,'description':'ORIGINS 0.8  •  Taller de los tres reinos'}})
        for d in sorted(designs(),key=lambda x:x['model']):
            id=d['id']
            colors=palette(d)
            tex=enamel(colors)
            write(z,root+'textures/item/'+id+'.png',tex)
            if d['kind'] in ARMOR:
                path='trims/models/armor/'+id+'_quartz'
                atlas.append(dict(type='minecraft:single',resource=NS+':'+path))
                material=trim(d,colors)
                masks.add(material)
                write(z,root+'textures/'+path+'.png',material)
            for state,p in variants(d['kind']):
                name=id+('' if state=='idle' else '_'+state)
                cubes=sculpt(d,state)
                mesh=build_mesh(d,cubes,state)
                write(z,root+'models/item/'+name+'.json',mesh)
                overrides[template(d)].append(dict(predicate=dict(custom_model_data=d['model'],**p),
                                                   model=NS+':item/'+name))
                total+=1
                if state=='idle':
                    shapes.add(tuple(sorted(tuple(c[:6]) for c in cubes)))
                    write(bb,d['family']+'/'+d['stage']+'-'+d['species']+('-'+d['kind'] if d.get('extra') else '')+'.bbmodel',editor(d,mesh,cubes,tex))
                    catalogue.append(dict(species=d['species'],name=d['name'],kind=d['kind'],family=d['family'],
                                          stage=d['stage'],role=d['role'],colors=[c.hex() for c in colors],
                                          cubes=cubes,model=d['model']))
        for k,items in overrides.items():
            model,rules=fallback(k)
            # Predicate comparisons use >=. Restore vanilla behavior above our reserved interval.
            restore=[dict(predicate={},model=NS+':item/base/'+k)]+rules
            write(z,root+'models/item/base/'+k+'.json',model)
            normal=[dict(model=r['model'],predicate=dict(custom_model_data=424000,**r['predicate'])) for r in restore]
            write(z,'assets/minecraft/models/item/'+k+'.json',dict(model,overrides=rules+items+normal))
        from pixels import export_sprites
        export_sprites(z)
        write(z,'assets/minecraft/atlases/armor_trims.json',dict(sources=atlas))
    assert len(masks)==len(atlas)==227 and len(shapes)==len(catalogue)==707
    data=json.dumps(catalogue,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    gallery=ROOT/'tools/gallery.html'
    if gallery.exists(): (BUILD/'ORIGINS-Galeria.html').write_text(gallery.read_text(encoding='utf8').replace('/*SOLIDS*/',data),encoding='utf8')
    print('PASS:',len(shapes),'distinct 3D models,',len(masks),'armor textures,',total,'item states')
    print('Resource pack SHA-1',sha1(packfile.read_bytes()).hexdigest())


if __name__=='__main__':
    export()
