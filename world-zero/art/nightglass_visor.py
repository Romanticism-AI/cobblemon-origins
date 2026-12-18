"""F013 Nightglass Visor: unbound head-slot concept, native item JSON + editable model."""
import argparse
from base64 import b64encode
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from PIL import Image, ImageDraw

NAME, ID, NS = 'Nightglass Visor','nightglass_visor','origins_hoothoot'
SIDES = ('north','east','south','west','up','down')
# Original relief studies. The glass has a curved reflected sky, not an emission map.
MATS = {
 'dark_iron': (('#211821','#35313a','#4b4650','#69656f','#8e8997'),
               ('34444333','33433322','22321221','21222221','22232321','22222221','22122121','01111100')),
 'bronze': (('#302027','#564033','#7d5740','#a98254','#d9b077'),
            ('33444333','34433332','23332222','22221222','22233321','21222221','12222112','01111100')),
 'glass': (('#19162b','#392538','#5f3046','#a05262','#dd8f91'),
           ('11222111','12333221','23344221','33433221','23322221','22222211','11211110','01111000')),
 'beveled_glass': (('#1f192b','#39273a','#593346','#925363','#bf7880'),
                   ('11333111','12233221','22333321','22333221','22232211','22221111','11111110','00111000')),
 'leather': (('#221a24','#362731','#4e353f','#694852','#89646b'),
             ('22333322','22332221','22221221','11121111','22222221','22332322','22222211','11111100')),
 'lining': (('#211e2b','#322b3b','#4b3b4d','#655165','#8d7381'),
             ('43333322','32222321','32232211','22222111','22332211','33222221','22222211','11111100')),
 'lens_marks': (('#281e32','#402842','#674760','#ac7582','#e1ada3'),
                 ('22233322','23343322','22433221','22223221','22222211','22222221','22221111','11111100')),
 'hinge': (('#201d27','#34313e','#4d4a59','#666474','#91899b'),
            ('23344322','23443321','22333211','22332211','22333211','12332211','11222210','01111100')),
}
def optics():
    # Mirrored profile with a tapered lower casting. The central span is
    # visibly narrower than either lens and does not create a continuous slab.
    features=(
      ('Upper hood','Optic carrier','dark_iron',(2.86,9.93,3.38),(7.53,10.58,5.86)),
      ('Raised inner feather','Optic carrier','dark_iron',(4.0,10.53,3.77),(7.62,10.99,5.89)),
      ('Outer hood drop','Optic carrier','dark_iron',(2.36,9.2,3.92),(3.28,10.21,6.05)),
      ('Lens brow witness','Optic carrier','bronze',(4.05,10.39,3.28),(5.16,10.62,3.7)),
      ('Outer cast cheek','Lens assemblies','dark_iron',(2.63,7.58,3.7),(3.34,9.59,5.57)),
      ('Inner cast cheek','Lens assemblies','dark_iron',(7.02,7.65,3.7),(7.64,9.64,5.57)),
      ('Recess side cheeks','Lens assemblies','beveled_glass',(3.26,7.9,3.62),(7.1,9.89,4.95)),
      ('Broad ruby glass facet','Lens assemblies','glass',(3.37,8.13,3.47),(6.99,9.76,4.05)),
      ('Narrow lower ruby facet','Lens assemblies','glass',(4.02,7.67,3.55),(6.49,8.25,4.0)),
      ('Lower stepped skirt','Lens assemblies','dark_iron',(3.21,7.49,3.63),(7.15,7.88,5.05)),
      ('Lower inset lip','Lens assemblies','dark_iron',(3.85,7.20,3.70),(6.61,7.52,5.1)),
      ('Thin glass edge glint','Lens assemblies','lens_marks',(4.12,9.44,3.40),(5.35,9.58,3.49)),
    )
    for name,group,mat,a,b in features:
        yield 'Left '+name,group,mat,a,b
        yield 'Right '+name,group,mat,(16-b[0],a[1],a[2]),(16-a[0],b[1],b[2])


PARTS=(*optics(),
 ('Suspended nose bridge','Optic carrier','bronze',(7.54,9.14,4.72),(8.46,9.7,6.1)),
 ('Soft bridge backing','Optic carrier','lining',(7.64,8.82,5.21),(8.36,9.19,6.3)),
 ('Left enclosed side hinge','Pivot and strap','hinge',(2.08,8.73,5.96),(3.33,10.26,7.87)),
 ('Right enclosed side hinge','Pivot and strap','hinge',(12.67,8.73,5.96),(13.92,10.26,7.87)),
 ('Left bronze hinge rivet','Pivot and strap','bronze',(1.92,9.07,6.44),(2.24,9.87,7.16)),
 ('Right bronze hinge rivet','Pivot and strap','bronze',(13.76,9.07,6.44),(14.08,9.87,7.16)),
 ('Left temple pad','Pivot and strap','lining',(2.58,8.88,6.60),(3.27,10.12,9.05)),
 ('Right temple pad','Pivot and strap','lining',(12.73,8.88,6.60),(13.42,10.12,9.05)),
 ('Left leather strap','Pivot and strap','leather',(2.30,9.06,7.61),(2.99,10.28,11.85)),
 ('Right leather strap','Pivot and strap','leather',(13.01,9.06,7.61),(13.70,10.28,11.85)),
 ('Left rear facet strap','Pivot and strap','leather',(2.86,9.21,11.62),(4.48,10.36,12.91)),
 ('Right rear facet strap','Pivot and strap','leather',(11.52,9.21,11.62),(13.14,10.36,12.91)),
 ('Rear adjustable strap','Pivot and strap','leather',(4.21,9.23,12.25),(11.79,10.43,13.03)),
 ('Rear strap box','Pivot and strap','iron',(7.24,9.15,12.77),(8.77,10.57,13.29)),
 ('Rear strap buckle tongue','Pivot and strap','bronze',(7.76,9.52,13.24),(8.12,10.28,13.50)),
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
    d.polygon([(2,12),(4,9),(8,7),(13,6),(16,8),(19,6),(24,7),(28,9),
               (30,12),(29,18),(27,21),(23,24),(19,22),(16,18),(13,22),
               (9,24),(5,21),(3,18)],fill='#231b2b')
    for x in (0,13):
        d.polygon([(3+x,13),(5+x,10),(9+x,8),(14+x,8),(16+x,10),(16+x,12),
                   (9+x,10),(5+x,13)],fill='#77717f')
        d.line([(6+x,11),(9+x,10),(11+x,10)],fill='#c6a46f')
        d.polygon([(4+x,15),(6+x,12),(13+x,12),(15+x,14),(15+x,18),
                   (12+x,22),(8+x,22),(5+x,19)],fill='#754354')
        d.polygon([(5+x,16),(7+x,13),(12+x,13),(14+x,15),(13+x,19),
                   (11+x,21),(8+x,21),(6+x,18)],fill='#925363')
        d.line([(7+x,15),(8+x,14),(11+x,14)],fill='#dd8f91')
        d.line([(8+x,21),(11+x,21)],fill='#453948')
        d.line([(7+x,18),(9+x,19),(11+x,19)],fill='#643a52')
        d.point((8+x,16),fill='#bf7482')
        d.point((12+x,16),fill='#a95c70')
        d.point((12+x,19),fill='#6f455d')
    d.line([(14,15),(17,15)],fill='#b08b5e',width=1)
    d.rectangle((2,14,3,16),fill='#636071')
    d.rectangle((28,14,29,16),fill='#636071')
    return image_bytes(im)

def uid(k):return str(uuid5(NAMESPACE_URL,'origins/F013/'+ID+'/'+k))
def pose(r,t,s):return {'rotation':r,'translation':t,'scale':[s]*3}

def build():
    mat=atlas(); native=[];editable=[];groups=defaultdict(list)
    display={'gui':pose([14,158,-8],[0,0,0],1),
             'fixed':pose([0,180,0],[0,0,0],1),
             'ground':pose([0,0,0],[0,3,0],.55)}
    for k,g,material,a,b in PARTS:
        if material=='iron':material='dark_iron'
        row=list(MATS).index(material)*8
        uv={face:[8*i+.05,row+.05,8*i+7.95,row+7.95] for i,face in enumerate(SIDES)}
        xyz={'from':a,'to':b}
        editable.append(dict(xyz,name=k,type='cube',uuid=uid(k),box_uv=False,origin=[8,8,8],
                            faces={f:dict(uv=u,texture=0) for f,u in uv.items()}))
        native.append(dict(xyz,faces={f:dict(uv=[n/4 for n in u],texture='#visor') for f,u in uv.items()}))
        groups[g].append(uid(k))
    model={'gui_light':'front','textures':{'visor':f'{NS}:item/{ID}'},'display':display,'elements':native}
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
