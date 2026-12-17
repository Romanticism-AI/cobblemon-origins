"""Frostpine Field Set | original Minecraft RPG art, Java 1.21.1.

Only art for three approved existing gameplay identities. No crafting, damage,
weapon automation or role requirements are implemented by this module.
"""
import argparse
from base64 import b64decode,b64encode
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
from zipfile import ZipFile
from PIL import Image,ImageDraw
from build_starter_art import png,pose,stable_write

NS='origins_frostpine'
FACES=('north','east','south','west','up','down')
ITEMS={
 'frostiron_ore':('Frostiron Ore','raw_iron',423213),
 'moraine_pick':('Moraine Pick','stone_pickaxe',423215),
 'windfeather_bow':('Windfeather Bow','bow',423202),
}
M={
 'shale':('#252e3c','#3d4c63','#596782','#8390a2','#afbec3'),
 'iron':('#404958','#536774','#7c9da3','#9fc3bf','#c8dbd1'),
 'rime':('#4c7286','#6698b1','#90bdcc','#bfdee3','#e8f2eb'),
 'birch':('#584839','#745840','#9b7a4e','#c4a875','#eed59c'),
 'pine':('#382e2e','#515142','#6f6e4e','#9a9361','#bcb77f'),
 'hide':('#3d2a36','#5c3f46','#7f5b57','#a97861','#c39d78'),
 'brass':('#694635','#885e3b','#ac8049','#d5a75e','#efd089'),
 'crease':('#5d564b','#938064','#ae9d7b','#d2c5a1','#e4d7a9'),
}
STATES=(('idle',{}),('pull0',{'pulling':1}),('pull1',{'pulling':1,'pull':.65}),('pull2',{'pulling':1,'pull':.9}))
X='#242733'

def states(base):return STATES if base=='bow' else STATES[:1]

def b(name,group,mat,a,z,ang=0):
    assert mat in M and all(-16<=x<y<=32 for x,y in zip(a,z))
    assert ang in (0,22.5,-22.5,45,-45)
    center=[(f+t)/2 for f,t in zip(a,z)]
    return dict(name=name,group=group,mat=mat,a=list(a),z=list(z),
                rotation=dict(origin=center,axis='z',angle=ang,rescale=False) if ang else None)

def ore():
    # Raw rock silhouette leaves a dark uncut seam between its three pale inclusions.
    return [
      b('Main glacial shale','Ore mass','shale',(3.5,4.2,5.61),(12.57,10.6,10.4)),
      b('Left fractured shoulder','Ore mass','shale',(1.9,5.02,6.42),(4.0,9.4,9.8),-22.5),
      b('Rime-clad cap offset','Ore mass','iron',(7.98,10.6,6.05),(10.42,12.29,8.35),22.5),
      b('Offset basal jaw','Ore mass','shale',(5.5,3.45,6.4),(10.9,4.2,10.87)),
      b('Upper ragged wedge','Ore mass','shale',(4.8,10.59,6.1),(8.9,11.85,9.41)),
      b('Right high side','Ore mass','shale',(9.4,10.6,6.45),(12.1,11.75,8.95)),
      b('Rear fracture plane','Ore mass','iron',(6.5,6.5,10.4),(11.7,9.63,11.22)),
      b('Primary pale vein','Frostiron inclusions','iron',(4.2,6.05,4.93),(7.67,8.9,5.61)),
      b('Slanted central nodule','Frostiron inclusions','rime',(5.06,8.9,5.12),(8.15,10.04,5.85)),
      b('Lower dawn facet','Frostiron inclusions','iron',(8.6,5.2,5.11),(11.71,7.46,5.75)),
      b('Bright chipped tab','Frostiron inclusions','rime',(9.4,5.95,4.7),(10.6,7.42,5.11)),
      b('Edge with weathered patina','Frostiron inclusions','rime',(8.8,10.17,5.2),(10.3,11.13,6.58)),
      b('Exposed belly ridge','Frostiron inclusions','iron',(3.1,6.3,6.18),(5.19,7.87,6.82)),
    ]

def pick_head():
    # Fantasy mining pick with two asymmetrical ends, no crafting detail.
    return [
      b('Frostpine haft','Haft','pine',(7.1,1.25,7.1),(8.9,12.9,8.9)),
      b('Leather grip','Haft','hide',(6.9,1.72,6.93),(9.1,5.05,9.05)),
      b('Heel cup','Haft','brass',(6.65,.95,6.8),(9.35,1.7,9.2)),
      b('Two-tone hinge cuff','Bridge','brass',(6.41,10.52,6.42),(9.59,12.75,9.58)),
      b('Inset keel','Bridge','shale',(5.92,11.44,6.15),(10.05,13.57,9.85)),
      b('Long sloped arm','Ice-flecked fork','iron',(2.7,11.6,6.66),(6.65,13.41,9.34),22.5),
      b('Long pointed end','Ice-flecked fork','rime',(1.42,10.63,6.91),(3.55,12.12,9.09),22.5),
      b('Frost tip','Ice-flecked fork','rime',(.95,10.16,7.2),(2.24,11.47,8.8),22.5),
      b('Short check head','Ice-flecked fork','iron',(9.32,11.58,6.64),(12.22,13.23,9.36),-22.5),
      b('Broken square face','Ice-flecked fork','rime',(11.4,10.43,6.43),(13.57,12.46,9.52),-22.5),
      b('Brass eye notch','Bridge','brass',(6.85,11.2,5.88),(8.16,12.52,6.42)),
    ]

def bow(state):
    stage={'idle':0,'pull0':1,'pull1':2,'pull2':3}[state]
    curve=stage*.28
    parts=[
      b('Darkwood backbone','Grip','pine',(7.62,5.96,7.44),(9.46,10.02,8.62)),
      b('Dark knotted leather','Grip','hide',(7.45,6.47,7.15),(9.63,9.53,8.92)),
      b('Upper amber binding','Grip','brass',(7.53,9.39,7.11),(9.55,10.04,8.89)),
      b('Lower amber binding','Grip','brass',(7.53,5.96,7.11),(9.55,6.52,8.89)),
    ]
    for side,f in (('Long sweep',1),('Short sweep',-1)):
        trim=0 if f>0 else .29
        def arm(name,mat,a,z,ang=0):
            ay,zy=sorted((8+f*a[1],8+f*z[1]))
            parts.append(b(name,side,mat,(a[0],ay,a[2]),(z[0],zy,z[2]),f*ang))
        arm('Inner bow limb','pine',(7.88,1.47,7.39),(9.15,4.1,8.58),22.5)
        arm('Curved inner edging','birch',(7.02,2.66,7.27),(7.58,4.42,8.73),22.5)
        arm('Outer curved plane','pine',(6.0+curve*.42,3.54,7.54),(7.34+curve*.42,5.9-trim,8.46),22.5)
        arm('White quill lamination','crease',(5.75+curve*.51,4.4,7.18),(6.49+curve*.51,6.27-trim,7.54),22.5)
        arm('Bottle-green ridge','pine',(5.02+curve,5.66-trim,7.5),(6.18+curve,7.25-trim,8.5),22.5)
        arm('Tapered pale nock','crease',(4.73+curve,6.89-trim,7.52),(6.18+curve,7.79-trim,8.48),-22.5)
        arm('Lower binding tick','brass',(6.85+curve*.34,4.01,7.31),(7.49+curve*.34,4.72,8.67),22.5)
        # Vanilla Java block elements only support 22.5° rotations, so a
        # pixel-stepped string uses overlapping visible, very thin voxels.
        src=(5.61+curve,8+f*(7.26-trim))
        tip=(5.61-stage*.95,8.04)
        steps=24
        for j in range(steps):
            p=[u+(v-u)*j/steps for u,v in zip(src,tip)]
            q=[u+(v-u)*(j+1)/steps for u,v in zip(src,tip)]
            ax,zx=sorted((p[0],q[0]));ay,zy=sorted((p[1],q[1]))
            parts.append(b(f'{side} cord {j+1:02}','Draw cord','crease',(ax-.09,ay-.03,7.84),(zx+.09,zy+.03,8.16)))
    return parts

def pieces(key,state):return ore() if key=='frostiron_ore' else pick_head() if key=='moraine_pick' else bow(state)

def material_atlas():
    im=Image.new('RGBA',(64,64),(0,0,0,0));d=ImageDraw.Draw(im)
    for i,(name,ramp) in enumerate(M.items()):
        for f in range(6):
            x,y=f*8,i*8
            c=(2,1,2,2,3,1)[f]
            d.rectangle((x,y,x+7,y+7),fill=ramp[c])
            d.line((x,y,x+7,y),fill=ramp[min(4,c+1)])
            d.line((x,y+7,x+7,y+7),fill=ramp[max(0,c-1)])
            if name in ('birch','pine','hide','crease'):
                d.line((x+1,y+2,x+6,y+4),fill=ramp[max(0,c-1)])
                d.line((x+3,y+4,x+7,y+6),fill=ramp[min(4,c+1)])
            else:
                d.line((x+1,y+6,x+4,y+3),fill=ramp[min(4,c+1)])
                d.line((x+3,y+5,x+7,y+4),fill=ramp[max(0,c-1)])
    return png(im)


def sprite(id,state):
    im=Image.new('RGBA',(32,32),(0,0,0,0));d=ImageDraw.Draw(im)
    P=lambda pts,c:d.polygon(pts,fill=c,outline=X)
    L=lambda pts,c,w=1:d.line(pts,fill=c,width=w)
    if id=='frostiron_ore':
        P([(2,18),(4,12),(8,6),(14,7),(19,5),(22,7),(27,10),(29,15),(28,22),(25,24),(20,27),(12,28),(8,26),(4,25)],M['shale'][2])
        P([(3,17),(7,12),(10,9),(12,9),(14,14),(10,18),(7,20),(3,20)],M['shale'][3])
        P([(10,9),(14,7),(19,6),(21,9),(23,12),(18,15),(15,14)],M['iron'][3])
        P([(7,16),(10,14),(13,16),(12,20),(9,23),(5,21),(6,18)],M['iron'][2])
        P([(8,16),(10,16),(11,17),(10,20),(7,20),(7,19)],M['rime'][3])
        P([(17,17),(20,14),(26,12),(28,15),(26,21),(23,23),(20,22)],M['iron'][2])
        P([(20,17),(23,15),(25,15),(25,17),(24,19),(21,20),(20,19)],M['rime'][4])
        P([(12,24),(14,23),(18,24),(21,25),(18,27),(12,27)],M['shale'][1])
        L([(15,9),(18,8),(20,10)],M['rime'][4])
        d.point((24,18),fill=M['rime'][1])
    elif id=='moraine_pick':
        P([(3,26),(12,16),(16,12),(18,13),(18,15),(7,29),(5,30),(2,28)],M['pine'][2])
        L([(6,26),(14,16),(16,14)],M['birch'][1],2)
        P([(3,25),(5,24),(8,26),(7,28),(5,30),(2,28)],M['hide'][2])
        P([(12,13),(14,10),(18,11),(19,14),(16,17),(14,17),(12,15)],M['brass'][2])
        P([(3,14),(6,8),(12,5),(17,4),(22,5),(26,6),(29,9),(28,13),(25,14),(23,12),(20,10),(17,9),(14,9),(10,11),(7,13),(4,15)],M['iron'][2])
        P([(3,14),(6,9),(12,6),(15,6),(11,9),(8,11),(6,13),(4,15)],M['rime'][3])
        P([(23,6),(26,7),(28,9),(28,12),(25,13),(22,10)],M['rime'][2])
        L([(12,7),(17,6),(20,7)],M['iron'][4])
        L([(14,13),(16,15),(17,14)],M['brass'][4])
    else:
        stage={'idle':0,'pull0':1,'pull1':2,'pull2':3}[state]
        P([(23,2+stage),(24,2+stage),(24,4+stage),(21,6+stage//2),(19,8),(17,11),
           (16,14),(16,17),(18,20),(20,23),(21,26-stage//2),(24,28-stage),(24,30-stage),
           (22,30-stage),(19,27-stage//2),(18,24),(16,21),(14,19),(13,16),(13,13),(15,9),
           (17,6+stage//2),(20,4+stage//2)],M['pine'][2])
        L([(22,4+stage),(18,8),(15,12),(15,17),(17,20),(19,24),(22,28-stage)],M['birch'][2],2)
        P([(18,7+stage//2),(19,5+stage//2),(23,2+stage),(23,3+stage),(21,5+stage//2),(19,8)],
          M['crease'][4])
        P([(18,23),(20,24),(23,28-stage),(23,29-stage),(22,29-stage),(20,27-stage//2)],M['crease'][3])
        L([(22,4+stage),(23+2*stage,15),(23,28-stage)],M['crease'][4])
        L([(14,13),(14,18)],M['hide'][1],2)
        L([(15,12),(16,12)],M['brass'][3])
        L([(15,19),(16,19)],M['brass'][3])
        if stage:
            L([(16,15),(23+stage*2,15)],M['birch'][2])
            P([(13,15),(16,14),(16,16)],M['crease'][3])
    if id=='windfeather_bow':
        im=im.transform((32,32),Image.Transform.AFFINE,(1/1.34,0,20-16/1.34,0,1,0),
                        resample=Image.Resampling.NEAREST)
    return png(im)

def ref_name(id,state):return id if state=='idle' else id+'_'+state

def poses(id,state):
    bow=id=='windfeather_bow';ore=id=='frostiron_ore'
    stage={'idle':0,'pull0':1,'pull1':2,'pull2':3}[state]
    if bow:
        right=pose([0,-70,20+stage*3],[1.2-stage*.3,2.1,1],.76)
        left=pose([0,-90,20+stage*3],[1.2-stage*.3,2.1,1],.76)
        third=pose([-75,255,-39],[-1,-1.5,2],.89)
    elif ore:
        right=pose([2,-47,10],[.4,2.1,-.4],.58)
        left=pose([2,-47,10],[.4,2.1,-.4],.58)
        third=pose([2,90,10],[0,3.6,1.4],.62)
    else:
        right=pose([0,-57,11],[.5,1.8,.2],.88)
        left=pose([0,-57,11],[.5,1.8,.2],.88)
        third=pose([0,90,13],[0,4.15,1.3],1)
    return dict(gui=pose([13,-23,-6],[0,0,0],.92),
                ground=pose([0,0,0],[0,3,0],.50),fixed=pose([0,180,0],[0,0,0],.9),
                firstperson_righthand=right,firstperson_lefthand=left,
                thirdperson_righthand=third,thirdperson_lefthand=third)

def native(id,state,texture):
    uid=lambda n:str(uuid5(NAMESPACE_URL,f'{NS}/{id}/{state}/{n}'))
    groups=defaultdict(list)
    java=[];editor=[]
    for i,p in enumerate(pieces(id,state)):
        row=list(M).index(p['mat'])
        faces={face:dict(uv=[(f*8+.18)/4,(row*8+.18)/4,(f*8+7.82)/4,(row*8+7.82)/4],texture='#0')
               for f,face in enumerate(FACES)}
        el={'from':p['a'],'to':p['z'],'faces':faces}
        if p['rotation']:el['rotation']=p['rotation']
        java.append(el)
        key=uid(i);groups[p['group']].append(key)
        editor.append(dict(name=p['name'],uuid=key,type='cube',box_uv=False,
                           origin=p['rotation']['origin'] if p['rotation'] else [8,8,8],
                           rotation=[0,0,p['rotation']['angle']] if p['rotation'] else [0,0,0],
                           faces={k:dict(texture=0,uv=[round(x*4,5) for x in v['uv']]) for k,v in faces.items()},
                           **{'from':p['a'],'to':p['z']}))
    n=NS+':item/materials'
    d=poses(id,state)
    return (dict(textures={'0':n,'particle':n},gui_light='front',elements=java,display=d),
            dict(name=ITEMS[id][0],credit='ORIGINS original Frostpine field gear',
                 meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
                 resolution=dict(width=64,height=64),display=d,elements=editor,
                 outliner=[dict(name=g,uuid=uid('g-'+g),children=ids,origin=[8,8,8],visibility=True,export=True)
                           for g,ids in groups.items()],
                 textures=[dict(id='0',name='Frostpine Materials.png',namespace=NS,folder='item',
                                uid=uid('texture'),uuid=uid('texture'),mode='bitmap',internal=True,
                                width=64,height=64,uv_width=64,uv_height=64,
                                source='data:image/png;base64,'+b64encode(texture).decode())]))

def stock(base):
    if base=='bow':
        return dict(parent='minecraft:item/generated',textures={'layer0':'minecraft:item/bow'},
                    display={k:v for k,v in poses('windfeather_bow','idle').items() if 'person' in k},
                    overrides=[dict(predicate=kw,model=f'minecraft:item/bow_pulling_{j}')
                               for j,(_,kw) in enumerate(STATES[1:])])
    return dict(parent='minecraft:item/'+('handheld' if base.endswith('pickaxe') else 'generated'),
                textures={'layer0':'minecraft:item/'+base})

def modelpath(base):return f'assets/minecraft/models/item/{base}.json'

def selected(path,underlays):
    return next((z.read(path) for z in reversed(underlays) if path in z.namelist()),None)

def base_model(base,underlays):
    obj=selected(modelpath(base),underlays)
    return json.loads(obj) if obj is not None else stock(base)

def choose(model,props):
    return next((r['model'] for r in reversed(model.get('overrides',[]))
                 if all(props.get(k,-1)>=v for k,v in r['predicate'].items())),None)

def predicates(id,base,cmd,underlays):
    old=base_model(base,underlays)
    rules=old.get('overrides',[])
    exact=[r for r in rules if r['predicate'].get('custom_model_data')==cmd]
    if exact and (base!='bow' or any('windfeather_bow' not in r['model'] for r in exact)):
        raise ValueError(f'Model ID collision {base} {cmd}: {exact}')
    before=[r for r in rules if r['predicate'].get('custom_model_data',0)<cmd]
    after=[r for r in rules if r['predicate'].get('custom_model_data',0)>cmd]
    ours=[dict(predicate=dict(custom_model_data=cmd,**p),model=NS+':item/'+ref_name(id,state)) for state,p in states(base)]
    fallback=NS+':item/stock_'+base
    restore=[dict(predicate={'custom_model_data':cmd+1},model=fallback)]
    restore.extend(dict(predicate=dict(r['predicate'],custom_model_data=cmd+1),model=r['model']) for r in before+exact)
    return dict(old,overrides=before+ours+restore+after),{k:v for k,v in old.items() if k!='overrides'}

def build(out,underlays,combined=False):
    out.mkdir(parents=True,exist_ok=True)
    tex=material_atlas()
    art='assets/'+NS+'/'
    assets={'pack.mcmeta':dict(pack=dict(pack_format=34,description='ORIGINS · Frostpine Field Set'))}
    assets[art+'textures/item/materials.png']=tex
    bb_assets={'Frostpine Materials.png':tex}
    for id,(name,base,cmd) in ITEMS.items():
        model,safe=predicates(id,base,cmd,underlays)
        assets[modelpath(base)]=model
        assets[art+'models/item/stock_'+base+'.json']=safe
        for state,_ in states(base):
            name=ref_name(id,state)
            j,e=native(id,state,tex)
            im=sprite(id,state)
            assets[art+'models/item/'+name+'.json']=j
            assets[art+'textures/item/'+name+'.png']=im
            bb_assets[name+'.bbmodel']=e
            bb_assets[name+'.png']=im
    bb_assets['READ-ME.txt']='Blockbench > File > Open Model. Textures are embedded. Sprite PNGs are separate materials, and draw stages are separate editable models. For existing 1.21.1 packs build with explicit underlays in the same order. No gameplay changes.'
    pp=out/'ORIGINS-Frostpine-Field-Art.zip'
    bp=out/'ORIGINS-Frostpine-Field-Blockbench.zip'
    for target,source in ((pp,assets),(bp,bb_assets)):
        with ZipFile(target,'w') as z:
            for path,data in sorted(source.items()):stable_write(z,path,data)
    if combined:
        union={}
        for z in underlays:
            union.update({path:z.read(path) for path in z.namelist()})
        # Keep metadata of the highest matching base, and change only our
        # three critical item JSONs. Three original Starter IDs survive.
        union.update({k:v for k,v in assets.items() if k!='pack.mcmeta' or 'pack.mcmeta' not in union})
        with ZipFile(out/'ORIGINS-Frostpine-Field-Combined.zip','w') as final:
            for name,data in sorted(union.items()):stable_write(final,name,data)
        check_combined(out/'ORIGINS-Frostpine-Field-Combined.zip',underlays,assets)
    verify(pp,bp,underlays)
    print('PASS three unique assets, six 3D/BB/PNG states, native and legacy predicate stability.')

def check_combined(path,underlays,ours):
    with ZipFile(path) as final:
        assert final.testzip() is None
        for req in ['pack.mcmeta','assets/minecraft/models/item/wooden_axe.json',
                    'assets/minecraft/models/item/stick.json','assets/minecraft/models/item/paper.json']:
            if selected(req,underlays) is not None:
                assert final.read(req)==selected(req,underlays),req
        for name in {n for z in underlays for n in z.namelist()}-ours.keys():
            assert final.read(name)==selected(name,underlays),name
        for id,(_,base,cmd) in ITEMS.items():
            before=base_model(base,underlays)
            assert json.loads(final.read(modelpath(base)))==predicates(id,base,cmd,underlays)[0]
        for base,cmd,expected in (('wooden_axe',423210,'stillwing_hand_axe'),('stick',423211,'frostpine_timber'),
                                  ('paper',423212,'stillwing_repair_kit')):
            fn=modelpath(base)
            if fn in final.namelist() and selected(fn,underlays) is not None:
                old=choose(json.loads(selected(fn,underlays)),dict(custom_model_data=cmd))
                hit=choose(json.loads(final.read(fn)),dict(custom_model_data=cmd))
                assert hit==old and (old is None or expected in hit or 'origins_stillwing' not in old),(base,hit)

def verify(pp,bp,underlays):
    art='assets/'+NS+'/'
    with ZipFile(pp) as pack,ZipFile(bp) as bb:
        assert pack.testzip() is None and bb.testzip() is None
        assert json.loads(pack.read('pack.mcmeta'))['pack']['pack_format']==34
        atlas=pack.read(art+'textures/item/materials.png')
        old_names={n for z in underlays for n in z.namelist()}
        for id,(_,base,cmd) in ITEMS.items():
            old=base_model(base,underlays)
            present=json.loads(pack.read(modelpath(base)))
            icon_hashes=set()
            for state,props in states(base):
                key=ref_name(id,state)
                assert choose(present,dict(custom_model_data=cmd,**props))==NS+':item/'+key
                actual=json.loads(pack.read(art+'models/item/'+key+'.json'))
                src=json.loads(bb.read(key+'.bbmodel'))
                assert len(actual['elements'])==len(src['elements'])
                assert src['meta']['model_format']=='java_block' and src['resolution']=={'width':64,'height':64}
                assert b64decode(src['textures'][0]['source'].split(',')[1])==atlas
                assert len(set(q for group in src['outliner'] for q in group['children']))==len(src['elements'])
                for a,e in zip(actual['elements'],src['elements'],strict=True):
                    assert a['from']==e['from'] and a['to']==e['to']
                    assert e['rotation']==[0,0,a.get('rotation',{}).get('angle',0)]
                    for k in FACES:
                        assert e['faces'][k]['uv']==[round(n*4,5) for n in a['faces'][k]['uv']]
                png32=bb.read(key+'.png')
                assert pack.read(art+'textures/item/'+key+'.png')==png32
                assert png32 not in icon_hashes;icon_hashes.add(png32)
                im=Image.open(BytesIO(png32))
                assert im.size==(32,32) and im.mode=='RGBA' and im.getextrema()[3]==(0,255)
            for rule in present['overrides']:
                ns,name=rule['model'].split(':',1)
                path=f'assets/{ns}/models/{name}.json'
                if ns!='minecraft':
                    assert path in pack.namelist() or path in old_names,path
            for cid in [None,0,*range(421800,424010),500000]:
                if cid==cmd:continue
                for bowstate in ({},{'pulling':1,'pull':.649},{'pulling':1,'pull':.65},
                                  {'pulling':1,'pull':.899},{'pulling':1,'pull':.9}) if base=='bow' else ({},):
                    test=bowstate if cid is None else dict(custom_model_data=cid,**bowstate)
                    before=choose(old,test);after=choose(present,test)
                    assert after==before or (before is None and after==NS+':item/stock_'+base),(id,test,before,after)

def main():
    from contextlib import ExitStack
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=Path('build/frostpine-field-art'))
    p.add_argument('--underlay',type=Path,action='append',default=[],
                   help='Installed base resource packs from lowest to highest priority; repeat as needed')
    p.add_argument('--combined',action='store_true')
    a=p.parse_args()
    with ExitStack() as resources:
        archives=[resources.enter_context(ZipFile(f)) for f in a.underlay]
        build(a.output,archives,a.combined)

if __name__=='__main__':
    main()
