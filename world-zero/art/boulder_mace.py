"""Original art-only F001 Boulder Mace; no pack mount, identifiers or combat."""
import argparse
from base64 import b64encode
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from PIL import Image, ImageDraw

NAME = 'Boulder Mace'
ID, NS = 'boulder_mace', 'origins_geodude'
SIDES = ('north','east','south','west','up','down')
# Each 8×8 swatch has its own deliberate strokes, fractures or worked surface.
MATS = {
 'basalt': (('#2e2b30','#3e393d','#51494a','#63574f','#79695a'),
  ('33344433','33444333','34422122','33210013','22221233','32233443','32123322','22123321')),
 'face': (('#30282b','#423938','#61524b','#7a6654','#9a8667'),
  ('44443333','44322122','33210112','22212333','22344332','33433221','32222211','22111012')),
 'cleft': (('#242128','#342e34','#463e44','#555053','#6b635f'),
  ('42222222','32223334','12123333','01122333','00112222','01012233','12011123','21122234')),
 'limestone': (('#58473b','#735e48','#a18461','#c9ab7f','#e0c799'),
  ('34343332','33343221','32231011','22111224','33434332','32112321','23322212','22112101')),
 'iron': (('#241f24','#343038','#4a4750','#64616a','#8e8685'),
  ('34444333','33333222','22221112','22222212','22233321','22122221','12122221','01121100')),
 'copper': (('#392521','#5a3b2a','#8f6340','#bb9057','#d9b17a'),
  ('33444443','33433333','22322322','12222221','12233211','12122311','12112201','01001100')),
 'ashwood': (('#302023','#4a3126','#674731','#855c3d','#a67c50'),
  ('33243232','33243232','33233242','33332232','32232432','33242332','33243231','32243231')),
 'hide': (('#221c22','#30252a','#493437','#633f40','#8a5b50'),
  ('33443332','22432222','11122211','22333322','23444433','22332222','11111100','22211111')),
}
# Weight is held by a thick stone centre and full metal collar, not floating crystals.
# The flared right strike face, split left rim and stepped reverse are asymmetrical.
PARTS = (
 ('Rough central carrier','Quarry head','basalt',(3.75,13.6,3.85),(12.4,21.8,12.4)),
 ('High west shoulder','Quarry head','face',(2.7,17.1,4.3),(6.6,21.4,11.4)),
 ('Fractured west edge','Quarry head','cleft',(1.8,15.7,5.4),(4.8,19.4,10.8)),
 ('Outside impact plane','Quarry head','face',(11.2,15.1,4.9),(14.45,21.3,11.1)),
 ('Dressed right flare','Quarry head','face',(13.3,16.5,5.8),(15.0,19.6,10.55)),
 ('Lower right impact facet','Quarry head','basalt',(11.2,13.65,5.65),(13.72,15.55,10.85)),
 ('Uneven crown stone','Quarry head','face',(5.0,20.85,4.8),(11.25,22.65,11.65)),
 ('Left crown shelf','Quarry head','basalt',(3.65,20.5,5.35),(6.05,22.1,9.75)),
 ('Lower basalt heel','Quarry head','cleft',(4.9,12.45,5.25),(11.4,15.0,10.65)),
 ('Toward face broad chip','Exposed planes','face',(4.2,16.25,3.35),(8.9,20.62,4.32)),
 ('Toward face right chip','Exposed planes','basalt',(9.1,15.1,3.38),(12.05,18.3,4.04)),
 ('Toward face central bevel','Exposed planes','cleft',(5.0,13.85,3.45),(10.7,16.2,4.07)),
 ('Reverse grained shard','Exposed planes','face',(4.75,17.8,11.85),(10.4,21.65,12.95)),
 ('Reverse head foot','Exposed planes','basalt',(7.75,14.4,11.9),(11.7,17.5,13.1)),
 ('Pale exposed fracture','Exposed planes','limestone',(4.65,19.83,3.19),(7.23,20.26,3.51)),
 ('Pale fracture downstep','Exposed planes','limestone',(7.15,19.49,3.19),(8.78,19.87,3.60)),
 ('Small separate quartz nib','Exposed planes','limestone',(10.33,17.60,3.20),(11.37,17.93,3.58)),
 ('Half buried crown strap','Forge collar','iron',(7.72,21.75,4.37),(9.52,22.94,12.18)),
 ('Facing strap under stone','Forge collar','iron',(7.78,14.40,3.05),(9.43,19.38,3.74)),
 ('Reverse strap','Forge collar','iron',(7.72,14.30,12.87),(9.49,21.91,13.34)),
 ('Strap peg front','Forge collar','copper',(8.15,16.50,2.88),(9.0,17.21,3.23)),
 ('Strap peg rear','Forge collar','copper',(8.19,20.03,13.18),(8.98,20.8,13.54)),
 ('Socket saddle','Forge collar','iron',(5.95,11.25,5.74),(10.51,14.48,10.31)),
 ('Collar lip','Forge collar','copper',(6.09,10.95,5.96),(10.39,12.20,10.13)),
 ('Ash grip centre','Short handle','ashwood',(7.18,0.25,7.00),(9.31,11.78,9.03)),
 ('Leather over ash','Short handle','hide',(6.96,1.34,6.86),(9.53,7.65,9.23)),
 ('Worn top binding','Short handle','copper',(6.86,7.28,6.69),(9.63,8.02,9.37)),
 ('Worn lower binding','Short handle','copper',(6.82,1.31,6.64),(9.65,2.03,9.39)),
 ('Butt weight','Short handle','iron',(6.62,-.63,6.44),(9.84,1.38,9.63)),
 ('Butt plate','Short handle','copper',(6.77,-.94,6.57),(9.68,-.37,9.48)),
)

def png(im):
    raw=BytesIO();im.save(raw,'PNG');return raw.getvalue()

def atlas():
    im=Image.new('RGB',(64,64))
    for row,(key,(colors,design)) in enumerate(MATS.items()):
        rgb=[tuple(bytes.fromhex(c[1:])) for c in colors]
        for col,side in enumerate(SIDES):
            for y,line in enumerate(design):
                for x in range(8):
                    sample=7-x if side in ('east','south') else x
                    n=int(line[sample])+{'north':0,'east':-1,'south':0,'west':-1,'up':1,'down':-2}[side]
                    im.putpixel((8*col+x,8*row+y),rgb[max(0,min(4,n))])
    return png(im)

def icon():
    im=Image.new('RGBA',(32,32))
    D=ImageDraw.Draw(im)
    # 32 px authored item sprite, a dynamic diagonal silhouette with cold black
    # outline, thumb-size leather grip, copper socket and broad quarry head.
    D.polygon([(4,27),(6,30),(9,30),(15,22),(18,18),(18,15),(14,14),(10,19),(4,25)],fill='#262027')
    D.polygon([(6,27),(8,28),(16,17),(15,16)],fill='#a78657')
    D.polygon([(6,25),(8,27),(13,21),(11,19)],fill='#69474b')
    D.line([(7,24),(10,26)],fill='#34262e',width=1)
    D.line([(8,22),(12,24)],fill='#34262e',width=1)
    D.polygon([(4,27),(6,29),(9,27),(7,25)],fill='#514651')
    D.polygon([(12,17),(15,20),(20,15),(17,12)],fill='#9b734c')
    D.line([(14,17),(18,13)],fill='#dec089',width=1)
    D.polygon([(9,11),(10,6),(15,3),(20,2),(24,3),(27,6),(29,10),(28,15),(24,18),
               (19,19),(15,17),(11,16),(9,14)],fill='#292631')
    D.polygon([(10,12),(11,7),(16,4),(20,3),(24,4),(27,7),(27,11),(24,13),
               (19,14),(16,12),(12,14)],fill='#7e6d5b')
    D.polygon([(10,12),(14,13),(19,14),(24,13),(28,10),(27,15),(23,17),(19,18),(14,16),(11,15)],fill='#4d4040')
    D.polygon([(14,5),(18,5),(20,4),(24,5),(24,7),(20,6),(17,7),(15,7),(13,9),(11,9)],fill='#d2b78d')
    D.polygon([(19,8),(21,7),(26,8),(25,12),(24,13),(19,13),(17,11)],fill='#9a8667')
    D.polygon([(18,9),(20,8),(20,18),(18,16)],fill='#44434d')
    D.line([(19,8),(19,10)],fill='#797582',width=1)
    D.point((19,12),fill='#d9b17a')
    D.point((13,15),fill='#9a8067');D.point((25,9),fill='#e0c799')
    return png(im)

def uid(key): return str(uuid5(NAMESPACE_URL,'origins/F001/boulder_mace/'+key))
def pose(r,t,s): return {'rotation':r,'translation':t,'scale':[s]*3}

def build():
    mat=atlas(); groups=defaultdict(list);editor=[];java=[]
    display={
        'gui':pose([17,146,-21],[0,-1,0],.69),
        'ground':pose([0,0,0],[0,3,0],.38),
        'fixed':pose([0,180,-16],[0,-1,0],.64),
        'thirdperson_righthand':pose([0,-90,49],[0,2,1],.72),
        'thirdperson_lefthand':pose([0,90,-49],[0,2,1],.72),
        'firstperson_righthand':pose([0,-100,23],[1.9,2,0],.63),
        'firstperson_lefthand':pose([0,100,-23],[1.9,2,0],.63),
    }
    for name,group,mat_name,low,high in PARTS:
        row=list(MATS).index(mat_name)*8
        uv={side:[col*8+.05,row+.05,col*8+7.95,row+7.95] for col,side in enumerate(SIDES)}
        xyz={'from':low,'to':high}
        editor.append(dict(xyz,name=name,type='cube',uuid=uid(name),box_uv=False,origin=[8,8,8],
                          faces={s:{'uv':u,'texture':0} for s,u in uv.items()}))
        java.append(dict(xyz,faces={s:{'uv':[v/4 for v in u],'texture':'#stone'} for s,u in uv.items()}))
        groups[group].append(uid(name))
    tex={'id':'0','uuid':uid('atlas'),'name':ID+'.png','internal':True,'mode':'bitmap',
         'namespace':NS,'folder':'item','width':64,'height':64,'uv_width':64,'uv_height':64,
         'source':'data:image/png;base64,'+b64encode(mat).decode()}
    bb={'name':NAME,'meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},
        'resolution':{'width':64,'height':64},'display':display,'elements':editor,'textures':[tex],
        'outliner':[{'name':g,'uuid':uid(g),'origin':[8,8,8],'children':ids,'export':True,'visibility':True}
                    for g,ids in groups.items()]}
    ref=f'{NS}:item/{ID}'
    model={'gui_light':'front','textures':{'stone':ref,'particle':ref},'elements':java,'display':display}
    return bb,model,mat,icon()

def export(root):
    root.mkdir(parents=True,exist_ok=False)
    bb,model,mat,sprite=build()
    for key,data in {ID+'.bbmodel':bb,f'assets/{NS}/models/item/{ID}.json':model}.items():
        path=root/key;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(data,indent=2)+'\n')
    atlas_path=root/f'assets/{NS}/textures/item/{ID}.png'
    atlas_path.parent.mkdir(parents=True,exist_ok=True);atlas_path.write_bytes(mat)
    (root/(ID+'_sprite_32.png')).write_bytes(sprite)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    export(p.parse_args().out)
