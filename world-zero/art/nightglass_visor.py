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
PARTS=(
 ('Left raised brow','Optic carrier','bronze',(2.80,9.93,3.65),(7.84,10.80,5.86)),
 ('Right raised brow','Optic carrier','bronze',(8.16,9.93,3.65),(13.20,10.80,5.86)),
 ('Left descending brow sweep','Optic carrier','iron',(2.05,9.48,4.55),(3.45,10.48,6.55)),
 ('Right descending brow sweep','Optic carrier','iron',(12.55,9.48,4.55),(13.95,10.48,6.55)),
 ('Centre high mounting bar','Optic carrier','iron',(6.36,10.45,4.35),(9.64,11.03,6.25)),
 ('Bridge adjuster','Optic carrier','bronze',(7.37,9.03,4.65),(8.63,10.59,6.17)),
 ('Bridge padding','Optic carrier','lining',(7.49,8.65,5.61),(8.51,9.53,6.29)),
 ('Left lower lens rail','Lens assemblies','iron',(3.08,6.95,3.27),(7.53,7.88,5.75)),
 ('Right lower lens rail','Lens assemblies','iron',(8.47,6.95,3.27),(12.92,7.88,5.75)),
 ('Left hinge-side rail','Lens assemblies','bronze',(2.78,7.52,3.52),(3.62,10.18,5.70)),
 ('Right hinge-side rail','Lens assemblies','bronze',(12.38,7.52,3.52),(13.22,10.18,5.70)),
 ('Left inside rail','Lens assemblies','iron',(7.02,7.42,3.52),(7.74,10.22,5.69)),
 ('Right inside rail','Lens assemblies','iron',(8.26,7.42,3.52),(8.98,10.22,5.69)),
 ('Left optical recess','Lens assemblies','beveled_glass',(3.37,7.64,3.39),(7.29,10.05,4.9)),
 ('Right optical recess','Lens assemblies','beveled_glass',(8.71,7.64,3.39),(12.63,10.05,4.9)),
 ('Left ruby viewing face','Lens assemblies','glass',(3.69,7.91,3.16),(6.99,9.79,3.89)),
 ('Right ruby viewing face','Lens assemblies','glass',(9.01,7.91,3.16),(12.31,9.79,3.89)),
 ('Left exposed edge','Lens assemblies','lens_marks',(4.18,9.38,3.08),(5.38,9.57,3.35)),
 ('Right exposed edge','Lens assemblies','lens_marks',(9.54,9.42,3.08),(10.74,9.61,3.36)),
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
    d.polygon([(2,13),(3,10),(7,7),(12,5),(19,5),(23,6),(27,8),(29,11),(30,14),
               (28,21),(24,24),(19,24),(16,21),(14,21),(12,24),(7,24),(3,21)],fill='#231b2b')
    d.polygon([(3,12),(5,10),(8,8),(12,6),(20,6),(24,8),(28,11),(26,13),(23,11),(20,9),(12,9),(7,11),(5,14)],fill='#65493f')
    d.line([(5,11),(9,8),(14,7),(19,7),(25,10),(27,12)],fill='#b08256',width=1)
    d.polygon([(4,14),(7,11),(12,11),(15,14),(15,20),(12,23),(7,23),(4,20)],fill='#a88256')
    d.polygon([(17,14),(20,11),(25,11),(28,14),(28,20),(25,23),(20,23),(17,20)],fill='#a88256')
    d.polygon([(5,15),(8,12),(12,12),(14,15),(14,19),(11,22),(8,22),(5,19)],fill='#55354d')
    d.polygon([(18,15),(21,12),(25,12),(27,15),(27,19),(24,22),(21,22),(18,19)],fill='#55354d')
    for x in (0,13):
        d.polygon([(5+x,16),(8+x,13),(11+x,13),(12+x,14),(9+x,15),(7+x,17)],fill='#ac6578')
        d.polygon([(6+x,19),(8+x,20),(11+x,19),(13+x,17),(13+x,19),(11+x,22),(8+x,22)],fill='#37263f')
        d.line([(7+x,14),(8+x,13),(10+x,13)],fill='#edacaa',width=1)
        d.point((11+x,17),fill='#d28090')
    d.line([(14,16),(17,16)],fill='#b58b5d',width=2)
    d.point((15,18),fill='#a97b4d')
    d.rectangle((2,16,3,19),fill='#636071')
    d.rectangle((28,16,29,19),fill='#636071')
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
