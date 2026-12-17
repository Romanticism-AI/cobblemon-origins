"""F012 Wraithsilk Mantle: unbound unmounted shoulder garment, native item JSON + editable model."""
import argparse
from base64 import b64encode
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from PIL import Image, ImageDraw

NAME, ID, NS = 'Wraithsilk Mantle','wraithsilk_mantle','origins_frillish'
SIDES = ('north','east','south','west','up','down')
# Hand-painted membrane folds, the inner lining and ends do not share swatches.
MATS = {
 'membrane': (('#231e39','#38314d','#584469','#7a5c8b','#a080ae'),
              ('33343333','23343333','22233122','12233122','12222122','12222322','12223322','11223321')),
 'drape': (('#242039','#382e52','#55436f','#73548a','#9672a8'),
           ('34322334','34322234','34222233','33221123','32221122','32211123','33211123','23211112')),
 'edge': (('#433556','#654569','#875f84','#a6759a','#ca95b4'),
          ('23343323','23443322','32332221','33322221','22322221','23332221','22222212','11111011')),
 'lining': (('#171d34','#25314a','#394762','#566780','#8191a1'),
            ('34222322','34222222','33222122','32221122','32221112','32211112','22211112','22111101')),
 'bead': (('#332840','#503e61','#776289','#a594b1','#d4c4d4'),
          ('34444333','33444433','33444322','22333322','22232222','22222221','12122221','01111100')),
 'band': (('#242035','#38304b','#514260','#705b73','#8e7785'),
          ('33343332','33343322','32233322','32232222','22122222','22222221','22121211','11111101')),
 'tendrils': (('#251f39','#423154','#674776','#926391','#b985ad'),
              ('34332334','34322234','33322233','33322222','33222122','32221122','22211122','22111121')),
 'pin': (('#282837','#404558','#60667e','#9aa1ad','#c7cad1'),
         ('34444333','33433332','22322322','22222221','22233221','22122121','12122221','01111100')),
}
# Front is negative Z. Nothing spans the open neck or interior torso. Each rear
# section overlaps its parent; staggered ends read as draped lobes, not wings.
PARTS=(
 ('Left collar upright','Collar and fasteners','band',(3.82,12.66,5.51),(5.88,15.65,10.91)),
 ('Right collar upright','Collar and fasteners','band',(10.12,12.66,5.51),(12.18,15.65,10.91)),
 ('Rear collar arc','Collar and fasteners','band',(5.72,13.57,10.21),(10.29,15.96,11.71)),
 ('Left inner cushion','Collar and fasteners','lining',(5.44,13.02,6.06),(6.24,15.16,10.54)),
 ('Right inner cushion','Collar and fasteners','lining',(9.76,13.02,6.06),(10.56,15.16,10.54)),
 ('Pale upper neck stitching','Collar and fasteners','edge',(5.46,15.19,11.01),(10.54,15.74,11.96)),
 ('Left fastening flap','Collar and fasteners','drape',(3.7,11.75,4.1),(6.15,14.68,6.15)),
 ('Right fastening flap','Collar and fasteners','drape',(9.85,11.75,4.1),(12.30,14.68,6.15)),
 ('Left pearl pin','Collar and fasteners','bead',(4.61,12.75,3.67),(5.65,13.66,4.33)),
 ('Right pearl pin','Collar and fasteners','bead',(10.35,12.75,3.67),(11.39,13.66,4.33)),
 ('Left pin rim','Collar and fasteners','pin',(4.36,12.51,3.82),(5.82,13.83,4.24)),
 ('Right pin rim','Collar and fasteners','pin',(10.18,12.51,3.82),(11.64,13.83,4.24)),
 ('Sediment blue inner panel','Draped membranes','lining',(2.16,5.7,10.6),(13.86,13.14,12.02)),
 ('Central overlapping back fold','Draped membranes','membrane',(5.17,5.28,11.19),(10.55,13.85,12.98)),
 ('Left back fold','Draped membranes','drape',(2.15,6.38,11.36),(5.9,13.41,12.88)),
 ('Right back fold','Draped membranes','drape',(10.02,5.69,11.33),(13.91,13.31,12.86)),
 ('Left lift from collar','Draped membranes','membrane',(1.3,11.58,6.39),(4.83,13.9,11.61)),
 ('Left upper spill','Draped membranes','drape',(.81,9.31,7.23),(3.83,12.28,11.44)),
 ('Right lift from collar','Draped membranes','membrane',(11.17,11.58,6.39),(14.70,13.9,11.61)),
 ('Right upper spill','Draped membranes','drape',(12.17,9.6,7.23),(15.16,12.3,11.44)),
 ('Left swayed side','Draped membranes','drape',(1.28,6.84,9.32),(3.2,10.2,12.25)),
 ('Right swayed side','Draped membranes','drape',(12.84,6.19,9.48),(14.62,10.4,12.38)),
 ('Rear fracture fold left','Draped membranes','tendrils',(5.48,7.81,12.86),(6.15,13.40,13.35)),
 ('Rear fracture fold right','Draped membranes','tendrils',(9.9,7.24,12.86),(10.59,13.21,13.32)),
 ('Centre keel membrane lobe','Scallop and tendrils','membrane',(6.43,3.94,11.43),(9.43,6.13,12.96)),
 ('Left folded membrane lobe','Scallop and tendrils','edge',(2.24,4.80,11.34),(5.21,6.98,12.82)),
 ('Right folded membrane lobe','Scallop and tendrils','edge',(10.85,4.34,11.35),(13.79,6.49,12.81)),
 ('Narrow folded centre rim','Scallop and tendrils','edge',(7.04,3.33,11.71),(8.92,4.44,12.83)),
 ('Left swayed lobe edge','Scallop and tendrils','edge',(1.12,6.19,10.01),(2.8,7.52,12.15)),
 ('Right swayed lobe edge','Scallop and tendrils','edge',(13.28,5.42,10.29),(14.93,6.93,12.36)),
 ('Thick left tendril root','Scallop and tendrils','tendrils',(2.72,3.3,11.83),(4.31,5.76,12.84)),
 ('Left tendril bend','Scallop and tendrils','tendrils',(2.29,2.02,12.01),(3.84,3.66,13.03)),
 ('Left pink end','Scallop and tendrils','edge',(2.27,1.44,12.35),(3.29,2.55,13.24)),
 ('Centre tendril root','Scallop and tendrils','tendrils',(7.62,2.3,12.38),(8.78,3.98,13.25)),
 ('Centre pink end','Scallop and tendrils','edge',(7.98,1.33,12.67),(8.95,2.56,13.48)),
 ('Right long tendril root','Scallop and tendrils','tendrils',(11.56,2.45,11.81),(13.0,5.23,12.86)),
 ('Right long tendril bend','Scallop and tendrils','tendrils',(12.01,1.19,12.31),(13.31,2.83,13.26)),
 ('Right long pink end','Scallop and tendrils','edge',(12.41,.64,12.63),(13.32,1.62,13.52)),
)

def image_bytes(im):
    out=BytesIO();im.save(out,'PNG');return out.getvalue()

def atlas():
    im=Image.new('RGB',(64,64))
    for j,(colors,design) in enumerate(MATS.values()):
        rgb=[tuple(bytes.fromhex(k[1:])) for k in colors]
        for i,side in enumerate(SIDES):
            offset={'north':0,'east':-1,'south':0,'west':-1,'up':1,'down':-1}[side]
            for y,line in enumerate(design):
                for x in range(8):
                    im.putpixel((8*i+x,8*j+y),rgb[max(0,min(4,int(line[7-x if side=='south' else x])+offset))])
    return image_bytes(im)

def sprite():
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im)
    d.polygon([(2,13),(3,9),(7,7),(8,5),(11,4),(12,7),(20,7),(21,4),(24,5),(25,7),(29,10),
               (30,13),(28,19),(29,24),(27,29),(24,30),(23,26),(20,27),(18,30),(15,30),
               (14,27),(10,26),(9,30),(6,29),(5,26),(3,23),(4,20)],fill='#1b1930')
    d.polygon([(4,12),(7,9),(9,7),(12,8),(12,12),(20,12),(20,8),(23,7),(27,10),(28,13),
               (26,19),(28,23),(25,26),(22,24),(19,26),(16,25),(13,26),(10,24),(7,26),(5,23),(6,19)],fill='#715387')
    d.polygon([(6,12),(9,10),(12,10),(12,14),(11,16),(9,20),(6,22),(6,18)],fill='#9972a5')
    d.polygon([(23,10),(26,12),(26,17),(27,22),(25,24),(22,20),(21,16),(21,12)],fill='#966b9d')
    d.polygon([(12,8),(19,8),(20,13),(19,16),(16,18),(12,15)],fill='#302d48')
    d.polygon([(13,16),(16,18),(19,16),(21,22),(20,24),(16,23),(12,24),(11,22)],fill='#594370')
    d.line([(6,11),(9,8),(11,8)],fill='#ba8bb4',width=1)
    d.line([(22,8),(24,9),(27,12)],fill='#ba8bb4',width=1)
    d.rectangle((10,12,11,13),fill='#e0c4d7');d.rectangle((21,12,22,13),fill='#e0c4d7')
    for pts in ([(6,23),(8,23),(9,25),(8,29),(6,28)],[(15,25),(17,25),(18,27),(17,29),(15,29)],
                [(24,23),(26,23),(27,26),(26,29),(24,28)]):
        d.polygon(pts,fill='#bd86ab')
    d.point((11,18),fill='#b182a8');d.point((22,19),fill='#b182a8')
    return image_bytes(im)

def uid(k):return str(uuid5(NAMESPACE_URL,'origins/F012/'+ID+'/'+k))
def pose(r,t,s):return {'rotation':r,'translation':t,'scale':[s]*3}

def build():
    mat=atlas(); native=[];editable=[];groups=defaultdict(list)
    display={'gui':pose([12,24,0],[0,0,0],.91),
             'fixed':pose([0,180,0],[0,0,0],1),
             'ground':pose([0,0,0],[0,3,0],.55)}
    for k,g,material,a,b in PARTS:
        row=list(MATS).index(material)*8
        uv={face:[8*i+.05,row+.05,8*i+7.95,row+7.95] for i,face in enumerate(SIDES)}
        xyz={'from':a,'to':b}
        editable.append(dict(xyz,name=k,type='cube',uuid=uid(k),box_uv=False,origin=[8,8,8],
                            faces={f:dict(uv=u,texture=0) for f,u in uv.items()}))
        native.append(dict(xyz,faces={f:dict(uv=[n/4 for n in u],texture='#membrane') for f,u in uv.items()}))
        groups[g].append(uid(k))
    model={'gui_light':'front','textures':{'membrane':f'{NS}:item/{ID}'},'display':display,'elements':native}
    texture={'id':'0','uuid':uid('atlas'),'name':ID+'.png','internal':True,'mode':'bitmap','namespace':NS,
             'folder':'item','width':64,'height':64,'uv_width':64,'uv_height':64,
             'source':'data:image/png;base64,'+b64encode(mat).decode()}
    editor={'name':NAME,'meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},
            'resolution':{'width':64,'height':64},'textures':[texture],'display':display,'elements':editable,
            'outliner':[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ids,export=True,visibility=True)
                        for g,ids in groups.items()]}
    return editor,model,mat,sprite()

def export(out):
    out.mkdir(parents=True,exist_ok=False)
    bb,model,mat,icon=build()
    entries={ID+'.bbmodel':json.dumps(bb,indent=2).encode()+b'\n',
             f'assets/{NS}/models/item/{ID}.json':json.dumps(model,indent=2).encode()+b'\n',
             f'assets/{NS}/textures/item/{ID}.png':mat,ID+'_sprite_32.png':icon}
    for key,data in entries.items():
        p=out/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);export(p.parse_args().out)
