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

FACES=('north','east','south','west','up','down')
from geometry import sculpt,palette
IDS=['Tinta','Sombra','Cuero','Nogal','Cobre','Oro','Marfil','Luz']+[f'Material {j}' for j in range(1,8)]

def png(w,h,pixel):
    def chunk(tag,b): return pack('>I',len(b))+tag+b+pack('>I',crc32(tag+b))
    rows=b''.join(b'\0'+b''.join(pixel(x,y) for x in range(w)) for y in range(h))
    assert len(rows)==h*(1+w*4)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack('>IIBBBBB',w,h,8,6,0,0,0))
            +chunk(b'IDAT',compress(rows,9))+chunk(b'IEND',b''))


def enamel(colors):
    # One tile per ramp entry, same palette as the inventory. The cells themselves
    # carry the material shading, so no noise is stretched across adjacent faces.
    return png(32,32,lambda x,y:colors[min(14,x//8+4*(y//8))]+b'\xff')

def trim(d,colors):
    # Hand-painted vanilla armor UV islands at two pixels to a texel.
    cloth={}
    def at(x,y,i):cloth[x,y]=colors[i]+b'\xff'
    if d['id']=='float':
        for base in (0,8,16,24):
            for u in range(8):
                for v in range(13):
                    shade=[6,14,13,12,8,9,9,8,9,10,9,3,8][v]
                    if base==8 and v in (5,7):shade=5 if u<6 else 3
                    if base==8 and v==6 and u in (2,3):shade=6
                    at(base+u,51+v,shade)
    else:
        cloak=d['id']=='thermal'
        for x0,w in ((32,8),(40,16),(56,8),(64,16)):
            for u in range(w):
                k=min(u,w-u-1)
                for v in range(24):
                    if cloak:
                        c=8 if u in (0,w-1) else [10,11,12,10,9,10,11,10][(k+v//7)%8]
                        if v<3+k//2:c=13 if v else 14
                        if v==3+k//2:c=3
                        if v>20-k%3:c=13 if v==21-k%3 else 2
                        if x0==40 and k>=7:c=2 if v>4 else 6
                    else:
                        row=(v+k//3)//4
                        c=[8,12,11,10][(v+k//3)%4]
                        if (u+3*row)%6==0:c=9
                        if v in (17,18,19):c=2
                        if x0==40 and 5<=u<=10 and v in range(16,21):c=5 if u in (5,10) or v in (16,20) else 1
                        if v<=k//2:c=3 if v==k//2 else 8
                    at(x0+u,40+v,c)
        for base in (80,88,96,104):
            for u in range(8):
                for v in range(10):
                    k=min(u,7-u)
                    c=([14,13,13,3,9,11,10,9,2,13] if cloak else [12,12,11,9,8,11,11,10,9,2])[(v+k//2)%10]
                    at(base+u,40+v,c)
        for u in range(8):
            for v in range(8):at(88+u,32+v,13 if cloak else 11)
    return png(128,64,lambda x,y:cloth.get((x,y),bytes(4)))

def template(d):return d['base']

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
    result={'gui':pose([17,-27,0],[0,0,0],.78),
            'ground':pose([0,0,0],[0,3,0],.42),'fixed':pose([0,180,0],[0,0,0],.78)}
    for side in ('righthand','lefthand'):
        first=pose([0,-58,21],[1,2,0],.75)
        third=pose([0,90,-13],[0,5,1],.96)
        if k in ('dagger','axe','staff'):
            third=pose([0,90,18 if k!='staff' else -4],[0,4,1],1.13)
            first=pose([0,-62,10],[1,2,0],.92)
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
        u,v=c%4*4,c//4*4
        faces={name:{'uv':[u+.25,v+.25,u+3.75,v+3.75],'texture':'#0'} for name in FACES}
        element={'faces':faces}
        for label,sign in (('from',-1),('to',1)):
            element[label]=[round(coords[i]+8+sign*coords[i+3]/2,4) for i in range(3)]
            assert all(-16<=p<=32 for p in element[label])
        out['elements'].append(element)
    # Keep large projections inside the inventory frame without shrinking the hand model.
    bound=max(abs(c[i])+c[i+3]*.5 for c in cubes for i in (0,1))
    out['display']['gui']['scale']=[round(min(out['display']['gui']['scale'][0],7.36/bound),4)]*3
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
        model={'parent':'item/'+('handheld' if k.endswith(('sword','_axe')) or k=='stick' else 'generated'),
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
    from pixels import textures
    artwork=textures()
    with ZipFile(BUILD/'ORIGINS-Volumen.zip','w') as solids, ZipFile(packfile,'w') as z, ZipFile(BUILD/'ORIGINS-Blockbench.zip','w') as bb:
        write(z,'pack.mcmeta',{'pack':{'pack_format':34,'description':'ORIGINS 0.12  •  Taller de los tres reinos'}})
        write(solids,'pack.mcmeta',dict(pack=dict(pack_format=34,description='ORIGINS · Capa 3D opcional sobre Models')))
        # The leather item colour provider multiplies tint index 0 by its dye.
        # Leave that generated layer clear and put the inventory art on layer 1.
        write(z,root+'textures/item/clear.png',png(32,32,lambda x,y:bytes(4)))
        for d in sorted(designs(),key=lambda x:x['model']):
            id=d['id']
            colors=palette(d)
            tex=enamel(colors)
            write(z,root+'textures/item/equip/'+str(d['model'])+'.png',artwork[d['model']])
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
                write(solids,root+'models/item/'+name+'.json',mesh)
                # Item/generated keeps the illustrated surface in GUI and hand.
                parent='minecraft:item/'+('handheld' if d['kind'] in ('axe','staff','dagger','bow') else 'generated')
                sprite=dict(parent=parent,textures=dict(layer0=NS+':item/equip/'+str(d['model'])))
                if d['base'].startswith('leather_'):
                    sprite['textures']={'layer0':NS+':item/clear','layer1':sprite['textures']['layer0']}
                if d['kind'] in ('bow','crossbow','shield'):
                    poses=display(d['kind'],state)
                    poses.pop('gui')
                    for key,val in poses.items():
                        if 'hand' in key and d['kind']!='shield':
                            val['rotation'][2]+=(int(state[-1])*7 if state.startswith('pull') else 22 if state!='idle' else 0)
                            if state.startswith('pull'):val['translation'][0]-=int(state[-1])*1.2
                    sprite['display']=poses
                if state.startswith('pull'):
                    from pixels import plate
                    layer='item/equip/'+name
                    sprite['textures']['layer0']=NS+':'+layer
                    write(z,root+'textures/'+layer+'.png',plate(d,state))
                write(z,root+'models/item/'+name+'.json',sprite)
                overrides[template(d)].append(dict(predicate=dict(custom_model_data=d['model'],**p),
                                                   model=NS+':item/'+name))
                total+=1
                if state=='idle':
                    shapes.add(tuple(sorted(tuple(c[:6]) for c in cubes)))
                    write(bb,d['family']+'/'+d['stage']+'-'+d['species']+('-'+d['kind'] if d.get('extra') else '')+'.bbmodel',editor(d,mesh,cubes,tex))
                    catalogue.append(dict(species=d['species'],name=d['name'],kind=d['kind'],family=d['family'],
                                          trim=('data:image/png;base64,'+b64encode(material).decode()) if d['kind'] in ARMOR else None,
                                          note=d['intent'],stage=d['stage'],role=d['role'],colors=[c.hex() for c in colors],
                                          work=d['id'],poses=[sculpt(d,'pull'+str(i)) for i in range(3)] if d['kind']=='bow' else [],
                                          cubes=cubes,model=d['model']))
        for k,items in overrides.items():
            model,rules=fallback(k)
            # Predicate comparisons use >=. Restore vanilla behavior above our reserved interval.
            restore=[dict(predicate={},model=NS+':item/base/'+k)]+rules
            write(z,root+'models/item/base/'+k+'.json',model)
            normal=[dict(model=r['model'],predicate=dict(custom_model_data=start,**r['predicate']))
                    for start in ((423200, 424000) if k=='bow' else (424000,))
                    for r in restore]
            write(z,'assets/minecraft/models/item/'+k+'.json',dict(model,overrides=rules+items+normal))
        from pixels import export_sprites
        export_sprites(z)
        write(z,'assets/minecraft/atlases/armor_trims.json',dict(sources=atlas))
    # A complete alternative pack for local saves or servers that enforce a single ZIP.
    with ZipFile(packfile) as src, ZipFile(BUILD/'ORIGINS-Volumen.zip') as overlay, ZipFile(BUILD/'ORIGINS-3D.zip','w') as full:
        assert set(overlay.namelist())<=set(src.namelist())
        for path in src.namelist():
            if path=='pack.mcmeta':
                write(full,path,dict(pack=dict(pack_format=34,description='ORIGINS 0.12 · Armería 3D completa')))
            else:
                write(full,path,(overlay if path in overlay.NameToInfo else src).read(path))
    assert len(masks)==len(atlas)==3 and len(shapes)==len(catalogue)==12
    icons={k:'data:image/png;base64,'+b64encode(v).decode() for k,v in artwork.items()}
    from trades import CAT,GEAR,describe
    for row in catalogue:
        g=next(g for g in GEAR if g['model']==row['model'])
        row.update(g,material=CAT[g['n']]['name'],recipe=[dict(name=CAT[k]['name'],count=v,code=430000+k) for k,v in g['cost'].items()])
    icons={k:v for k,v in icons.items() if k in [d['model'] for d in GEAR] or k-430000 in {c for d in GEAR for c in d['cost']}}
    data=json.dumps(catalogue,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    gallery=ROOT/'tools/gallery.html'
    if gallery.exists(): (BUILD/'ORIGINS-Galeria.html').write_text(gallery.read_text(encoding='utf8').replace('/*SOLIDS*/',data).replace('/*ICONS*/',json.dumps(icons,separators=(',',':'))),encoding='utf8')
    print('PASS:',len(shapes),'distinct 3D models,',len(masks),'armor textures,',total,'item states')
    print('Resource pack SHA-1',sha1(packfile.read_bytes()).hexdigest())


if __name__=='__main__':
    export()
