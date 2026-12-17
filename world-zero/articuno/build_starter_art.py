"""Original Stillwing starter kit: 32px art, editable Java Blockbench and model overlay."""
import argparse
from base64 import b64encode,b64decode
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw

NS='origins_stillwing'
ITEMS={
 'stillwing_hand_axe':('Stillwing Hand Axe','wooden_axe',423210),
 'frostpine_timber':('Frostpine Timber','stick',423211),
 'stillwing_repair_kit':('Stillwing Repair Kit','paper',423212),
}
FACES=('north','east','south','west','up','down')
M={
 'slate':('#253442','#3a5562','#577583','#82a0a5','#b8d2ce'),
 'frost':('#40677e','#6c97ae','#94b9cc','#bfdce3','#e3f2ec'),
 'char':('#31272b','#4f3940','#664b43','#92715a','#bba378'),
 'pine':('#4c3b35','#756046','#968255','#bea578','#e0cc98'),
 'canvas':('#574d41','#806b54','#ad9371','#c1ae83','#dfc395'),
 'leather':('#3d2c2a','#654333','#87624a','#aa815a','#c29d69'),
 'copper':('#385251','#527168','#668e81','#8bb9a5','#b0d1aa'),
}
X='#252a2e'

def b(name,group,mat,a,z):
    assert mat in M and all(-16<=x<y<=32 for x,y in zip(a,z))
    return name,group,mat,list(a),list(z)

def pieces(which):
    if which=='stillwing_hand_axe':
        return [
        b('Frostpine handle','Haft','char',(7.3,2.25,7.2),(8.7,11.75,8.8)),
        b('Waxed handle grip','Haft','leather',(7.1,2.4,7.0),(8.9,5.9,9.0)),
        b('Beaded endcap','Haft','copper',(7.0,1.85,7.0),(9.0,2.4,9.0)),
        b('Upper inset strap','Collar','copper',(7.0,10.0,6.85),(9.0,11.19,9.15)),
        b('Lower inset strap','Collar','leather',(7.02,8.2,7.0),(8.98,9.36,9.0)),
        b('Stone back','Frost slate head','slate',(6.3,9.5,6.55),(9.85,13.65,9.45)),
        b('Primary uneven shoulder','Frost slate head','slate',(9.85,9.03,6.38),(12.3,13.95,9.62)),
        b('Cleaving facet','Frost slate head','frost',(12.3,8.55,6.65),(13.53,14.1,9.35)),
        b('Pale corner facet','Frost slate head','frost',(13.53,9.35,7.1),(14.2,13.05,8.9)),
        b('Stone crown','Frost slate head','slate',(9.63,13.9,7.05),(11.78,14.55,9.0)),
        b('Tiny brace face','Collar','copper',(7.19,9.78,6.3),(8.17,12.3,6.64)),
        ]
    if which=='frostpine_timber':
        return [
        b('Large rough billet','Long split billet','char',(3.5,4.3,6.0),(12.95,8.9,9.15)),
        b('Fresh split face','Long split billet','pine',(3.7,8.9,6.28),(12.7,9.75,8.7)),
        b('Pale end grain','Long split billet','pine',(12.95,4.75,6.37),(13.55,8.8,8.81)),
        b('Darker annual tab','Long split billet','canvas',(13.55,5.45,6.8),(13.63,8.1,8.34)),
        b('Two-corner bark ledge','Long split billet','char',(3.6,4.89,5.61),(12.6,8.15,6.0)),
        b('Short split slat','Upper wedge','pine',(5.2,8.55,8.9),(13.05,11.7,10.8)),
        b('Upper bark','Upper wedge','char',(5.4,10.95,10.7),(12.8,11.7,11.05)),
        b('Visible end triangle','Upper wedge','canvas',(13.05,9.43,9.24),(13.39,11.69,10.62)),
        b('Frost ledge','Upper wedge','frost',(6.25,11.7,9.44),(9.9,12.15,10.96)),
        b('Twine loop across grain','Wrap','canvas',(7.2,4.23,5.35),(7.7,12.0,5.72)),
        b('Twine loop over upper wedge','Wrap','canvas',(7.21,11.92,5.36),(7.72,12.23,11.04)),
        b('Twine knot','Wrap','canvas',(7.12,8.16,5.18),(7.99,8.77,5.63)),
        ]
    return [
        b('Folded heavy felt','Pouch','canvas',(4.08,4.18,5.5),(12.1,10.5,10.75)),
        b('Outer leather back','Pouch','leather',(4,4.1,10.75),(12.18,10.52,11.28)),
        b('Dark base seam','Pouch','char',(3.82,3.87,5.24),(12.32,4.39,11.3)),
        b('Rounded left fold','Pouch','leather',(3.63,4.75,6.05),(4.08,9.8,10.42)),
        b('Wrapped upper roll','Pouch','leather',(4.2,9.4,5.02),(12.05,11.31,10.42)),
        b('Buckle tongue at front','Fastener','copper',(7.0,6.44,4.73),(9.14,8.21,5.4)),
        b('Inside of buckle','Fastener','char',(7.45,6.82,4.64),(8.62,7.83,4.83)),
        b('Band above latch','Fastener','leather',(7.6,8.21,4.9),(8.51,11.31,5.3)),
        b('Girth tape under latch','Fastener','leather',(7.6,4.38,5.2),(8.51,6.44,5.58)),
        b('Short cord roll','Supplies','pine',(5.08,10.81,8.4),(6.17,12.06,10.11)),
        b('Repair wrap tied end','Supplies','canvas',(8.42,10.98,8.05),(10.76,12.12,9.7)),
        ]

def sprite(id):
    im=Image.new('RGBA',(32,32),(0,0,0,0));d=ImageDraw.Draw(im)
    P=lambda pts,c:d.polygon(pts,fill=c,outline=X)
    if id=='stillwing_hand_axe':
        P([(4,25),(14,15),(16,14),(17,17),(7,29),(4,29)],M['char'][2])
        d.line([(6,25),(14,17)],fill=M['pine'][1],width=2)
        P([(3,25),(5,24),(8,26),(8,28),(6,30),(3,29)],M['leather'][2])
        P([(12,14),(15,10),(19,10),(20,18),(18,19),(14,18)],M['copper'][2])
        P([(12,10),(15,6),(18,4),(22,3),(26,4),(29,7),(29,11),(27,15),(24,17),
           (21,16),(19,13),(16,12),(13,13)],M['slate'][2])
        P([(13,9),(17,5),(21,4),(25,5),(22,8),(20,11),(16,10)],M['slate'][3])
        P([(25,5),(27,5),(29,7),(28,11),(26,15),(24,16),(21,14),(23,12),(24,8)],M['frost'][3])
        d.line([(26,7),(27,8),(26,12),(25,13)],fill=M['frost'][4],width=1)
        d.line([(17,14),(18,16),(17,17)],fill=M['copper'][4])
    elif id=='frostpine_timber':
        P([(2,16),(3,13),(13,7),(21,4),(27,8),(29,14),(27,20),(24,23),(12,28),(8,27),(3,24)],M['char'][2])
        P([(4,13),(13,8),(21,5),(26,8),(23,12),(13,17),(5,19)],M['pine'][2])
        P([(5,18),(13,13),(20,8),(24,9),(26,13),(23,17),(14,22),(7,24)],M['pine'][3])
        P([(19,17),(23,15),(27,15),(28,17),(26,21),(23,23),(20,21)],M['pine'][4])
        P([(19,21),(22,19),(24,19),(25,20),(23,22)],M['pine'][2])
        P([(10,11),(13,9),(16,9),(17,11),(14,13),(10,15),(8,14)],M['frost'][3])
        d.line([(9,15),(11,18),(14,21),(14,24)],fill=M['canvas'][4],width=2)
        d.line([(15,13),(18,16)],fill=M['canvas'][2],width=1)
        P([(10,20),(12,18),(14,19),(14,21),(12,22),(10,22)],M['canvas'][4])
    else:
        P([(3,12),(5,9),(7,8),(8,5),(13,3),(18,3),(22,5),(25,7),(28,11),(29,20),
           (27,25),(25,27),(8,28),(5,26),(3,23)],M['leather'][2])
        P([(4,13),(10,11),(22,10),(26,12),(27,22),(24,25),(7,25),(4,22)],M['canvas'][2])
        P([(6,10),(8,7),(14,5),(19,4),(21,6),(25,8),(26,12),(19,14),(8,13)],M['leather'][3])
        P([(9,7),(11,5),(14,5),(15,6),(14,9),(10,10),(8,9)],M['pine'][3])
        P([(17,5),(20,5),(23,7),(23,9),(18,9),(16,7)],M['pine'][4])
        P([(13,13),(18,12),(20,14),(20,20),(18,22),(13,21),(11,19),(11,15)],M['copper'][2])
        d.rectangle((14,15,17,19),fill=M['char'][1])
        d.line([(13,14),(18,14),(19,15)],fill=M['copper'][4],width=1)
        d.line([(6,24),(11,25),(22,24),(25,22)],fill=M['canvas'][4])
    return im

def png(im):
    dest=BytesIO();im.save(dest,format='PNG',optimize=True);return dest.getvalue()

def atlas():
    im=Image.new('RGBA',(64,64),(0,0,0,0));d=ImageDraw.Draw(im)
    for i,(name,ramp) in enumerate(M.items()):
        for f in range(6):
            x,y=9*f,9*i
            c=(3,1,2,2,4,1)[f]
            d.rectangle((x,y,x+7,y+7),fill=ramp[c])
            d.line((x,y,x+7,y),fill=ramp[max(0,c-1)])
            d.line((x,y+7,x+7,y+7),fill=ramp[max(0,c-1)])
            if name in ('pine','char','leather','canvas'):
                d.line((x+1,y+1,x+6,y+5),fill=ramp[max(0,c-1)])
                d.line((x+2,y+2,x+7,y+5),fill=ramp[min(4,c+1)])
            else:
                d.line((x+2,y+1,x+2,y+5),fill=ramp[min(4,c+1)])
                d.line((x+3,y+5,x+6,y+5),fill=ramp[max(0,c-1)])
    return png(im)

def pose(rot,t,scale):return dict(rotation=rot,translation=t,scale=[scale]*3)

def models(id,texture):
    els=[];edit=[];groups=defaultdict(list)
    ui=lambda k:str(uuid5(NAMESPACE_URL,'origins-stillwing/'+id+'/'+str(k)))
    for i,(label,group,mat,a,z) in enumerate(pieces(id)):
        row=list(M).index(mat)
        faces={face:{'texture':'#0','uv':[(9*j+.25)/4,(9*row+.25)/4,(9*j+7.75)/4,(9*row+7.75)/4]} for j,face in enumerate(FACES)}
        els.append(dict(faces=faces,**{'from':a,'to':z}))
        key=ui(i);groups[group].append(key)
        edit.append(dict(name=label,uuid=key,origin=[8,8,8],box_uv=False,type='cube',
                         faces={f:dict(texture=0,uv=[round(u*4,4) for u in v['uv']]) for f,v in faces.items()},
                         **{'from':a,'to':z}))
    axe=id=='stillwing_hand_axe'
    first=pose([0,-56,17],[.5,2,0],.91 if axe else .7)
    third=pose([0,90,13],[0,3.7,1],1 if axe else .78)
    display=dict(gui=pose([14,-28,-9],[0,0,0],.9),ground=pose([0,0,0],[0,3,0],.5),
                 fixed=pose([0,180,0],[0,0,0],.9))
    for hand in ('righthand','lefthand'):
        display['firstperson_'+hand]=first;display['thirdperson_'+hand]=third
    n=NS+':item/materials'
    out=dict(gui_light='front',textures={'0':n,'particle':n},elements=els,display=display)
    src=dict(name=ITEMS[id][0],meta=dict(format_version='4.10',model_format='java_block',box_uv=False),
             credit='ORIGINS original starter kit',resolution=dict(width=64,height=64),
             elements=edit,display=display,
             outliner=[dict(name=group,uuid=ui('group:'+group),origin=[8,8,8],children=ids,export=True,visibility=True)
                       for group,ids in groups.items()],
             textures=[dict(id='0',name='Stillwing Materials.png',namespace=NS,folder='item',
                            source='data:image/png;base64,'+b64encode(texture).decode(),
                            internal=True,mode='bitmap',uuid=ui('texture'),width=64,height=64,uv_width=64,uv_height=64)])
    return out,src

def stable_write(zipper,path,obj):
    raw=obj if isinstance(obj,bytes) else (obj if isinstance(obj,str) else json.dumps(obj,separators=(',',':'),ensure_ascii=False)).encode()
    i=ZipInfo(path);i.compress_type=ZIP_DEFLATED
    zipper.writestr(i,raw,compresslevel=9)

def legacy(base,archive):
    location=f'assets/minecraft/models/item/{base}.json'
    if archive and location in archive.namelist():return json.loads(archive.read(location))
    return dict(parent='minecraft:item/'+('handheld' if base in ('stick','wooden_axe') else 'generated'),
                textures={'layer0':'minecraft:item/'+base})

def override(id,base,cmd,archive):
    original=legacy(base,archive)
    old=list(original.get('overrides',[]))
    idx=next((i for i,x in enumerate(old) if x['predicate'].get('custom_model_data',0)>cmd),len(old))
    if any(r['predicate'].get('custom_model_data')==cmd for r in old):
        raise ValueError(f'CMD {cmd} already present for {base}; cannot overwrite another item')
    new=[dict(predicate={'custom_model_data':cmd},model=NS+':item/'+id)]
    # Java 1.21.1 CMD matching is >=. Restore the priority-ordered rules
    # that previously accepted this numeric band, rather than hijacking adjacent IDs.
    previous=[r for r in old[:idx] if r['predicate'].get('custom_model_data',0)<=cmd]
    catch='minecraft:item/'+base
    vanilla={k:v for k,v in original.items() if k!='overrides'}
    new.append(dict(predicate={'custom_model_data':cmd+1},model=NS+':item/base_'+base))
    new.extend(dict(predicate=dict(r['predicate'],custom_model_data=cmd+1),model=r['model']) for r in previous)
    return dict(original,overrides=old[:idx]+new+old[idx:]),vanilla

def pick(model,n):
    p={} if n is None else {'custom_model_data':n}
    return next((x['model'] for x in reversed(model.get('overrides',[]))
                 if all(p.get(k,-1)>=v for k,v in x['predicate'].items())),None)

def verify(pack,bb,legacy_pack):
    assert pack.testzip() is None and bb.testzip() is None
    assert json.loads(pack.read('pack.mcmeta'))['pack']['pack_format']==34
    tex=pack.read(f'assets/{NS}/textures/item/materials.png')
    for id,(name,base,cmd) in ITEMS.items():
        bp=f'assets/{NS}/'
        m=json.loads(pack.read(bp+'models/item/'+id+'.json'))
        e=json.loads(bb.read(id+'.bbmodel'))
        icon=bb.read(id+'.png')
        assert pack.read(bp+'textures/item/'+id+'.png')==icon
        im=Image.open(BytesIO(icon))
        assert im.size==(32,32) and im.mode=='RGBA' and im.getextrema()[3]==(0,255)
        assert e['meta']['model_format']=='java_block' and e['resolution']=={'width':64,'height':64}
        assert b64decode(e['textures'][0]['source'].split(',')[1])==tex
        ids=[n for g in e['outliner'] for n in g['children']]
        assert len(set(ids))==len(ids)==len(e['elements'])==len(m['elements'])
        for ea,ma in zip(e['elements'],m['elements'],strict=True):
            assert ea['from']==ma['from'] and ea['to']==ma['to']
            for face in FACES:
                assert ea['faces'][face]['uv']==[round(a*4,4) for a in ma['faces'][face]['uv']]
        r=json.loads(pack.read(f'assets/minecraft/models/item/{base}.json'))
        original=legacy(base,legacy_pack)
        assert pick(r,cmd)==NS+':item/'+id,(id,cmd,pick(r,cmd))
        for n in [None,0,*range(421800,423230),424000,500000]:
            if n==cmd:continue
            before=pick(original,n);after=pick(r,n)
            assert after==before or (before is None and after==NS+':item/base_'+base),(base,n,before,after)

def create(output,legacy_pack=None):
    output.mkdir(parents=True,exist_ok=True)
    texture=atlas();path='assets/'+NS+'/'
    pack_path=output/'ORIGINS-Stillwing-Starter-Pack.zip'
    bb_path=output/'ORIGINS-Stillwing-Starter-Blockbench.zip'
    with ZipFile(pack_path,'w') as pp, ZipFile(bb_path,'w') as bp:
        stable_write(pp,'pack.mcmeta',{'pack':{'pack_format':34,'description':'ORIGINS · Stillwing Starter Kit'}})
        stable_write(pp,path+'textures/item/materials.png',texture)
        stable_write(bp,'Stillwing Materials.png',texture)
        for id,(name,base,cmd) in ITEMS.items():
            m,e=models(id,texture);i=png(sprite(id));o,v=override(id,base,cmd,legacy_pack)
            stable_write(pp,path+'models/item/'+id+'.json',m)
            stable_write(pp,path+'textures/item/'+id+'.png',i)
            stable_write(pp,path+'models/item/base_'+base+'.json',v)
            stable_write(pp,'assets/minecraft/models/item/'+base+'.json',o)
            stable_write(bp,id+'.bbmodel',e);stable_write(bp,id+'.png',i)
        stable_write(bp,'READ-ME.txt','File > Open Model in Blockbench. Model textures are embedded, and the 32x32 transparent sprites are separate assets. Start with the matching 1.21.1 pack from your own project. No mechanics included.')
    with ZipFile(pack_path) as pp,ZipFile(bb_path) as bp:
        verify(pp,bp,legacy_pack)
    print('PASS: 3 original 32px RGBA sprites, 3 textured and grouped Blockbench models, and exact/legacy CMD selection.')

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output',type=Path,default=Path('build/stillwing-starter-art'))
    cli.add_argument('--legacy-base',type=Path)
    a=cli.parse_args()
    if a.legacy_base:
        with ZipFile(a.legacy_base) as base:create(a.output,base)
    else:create(a.output)

if __name__=='__main__':main()
