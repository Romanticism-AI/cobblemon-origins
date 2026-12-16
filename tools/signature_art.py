"""ORIGINS Stage II signature-art preview, Minecraft Java 1.21–1.21.1."""
from __future__ import annotations

import argparse
from base64 import b64encode, b64decode
from collections import defaultdict
from io import BytesIO
import json
from math import atan2, cos, sin, radians, degrees
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build'
NS = 'origins_rpg'
FACES = ('north', 'east', 'south', 'west', 'up', 'down')
GEAR = {
    'stonefist_gauntlets': ('Stonefist Gauntlets', 'Geodude', 'iron_ingot', 423200),
    'boulder_mace': ('Boulder Mace', 'Geodude', 'iron_axe', 423201),
    'windfeather_bow': ('Windfeather Bow', 'Pidgey', 'bow', 423202),
}
COLORS = {
    'slate': ('#233035','#3a4645','#68766b','#98a185','#cbd0aa','#78856e'),
    'basalt': ('#20292c','#374041','#4c5853','#6a7461','#8c936f','#515b4e'),
    'wood': ('#261a17','#483126','#754735','#9a6043','#ce8a52','#845537'),
    'bronze': ('#282320','#5b4234','#8c643e','#cc9952','#f0c678','#a27c49'),
    'hide': ('#261c1c','#3d2929','#65433b','#966655','#b48361','#755345'),
    'bone': ('#79664e','#947757','#ad9671','#d3b784','#f4da9b','#c5a373'),
    'cord': ('#665140','#776653','#aa967b','#b9a38a','#e9d7b0','#c5b28c'),
}
PALETTE = [c for ramp in COLORS.values() for c in ramp]
MATERIALS = list(COLORS)

# Each tuple: purpose, group, material, bounds, optional Java rotation.
# Additions are solid parts rather than thousands of voxel tiles; edit groups in Blockbench.
def b(name, group, mat, a, z, rotate=None):
    assert mat in COLORS and all(l < h for l,h in zip(a,z))
    return dict(name=name, group=group, mat=mat, a=list(a), z=list(z), rotation=rotate)


def gauntlets():
    # Pair in editor; keep the primary hand's grip at x=8/y=7/z=8.
    # Left unit is a presentation preview of the pair; no free duplicate item/ability.
    out = []
    for i,cx in enumerate((4.7,10.8)):
        def q(n, m, x0,y0,z0, x1,y1,z1):
            out.append(b(n, ('Left gauntlet','Right gauntlet')[i], m,
                         (cx+x0,y0,z0),(cx+x1,y1,z1)))
        q('Cuff heel','hide', -1.65,3.25,6.7,1.65,5.25,9.9)
        q('Fitted inner grip','hide', -1.35,5.25,7.05,1.35,11.05,9.75)
        q('Backplate slab','slate', -1.77,6.25,6.0,1.77,10.85,7.05)
        q('Backplate uplift','basalt', -1.4,7.05,5.35,1.4,9.7,6.0)
        q('Bronze wrist bridge','bronze', -1.9,4.75,6.2,1.9,5.5,10.05)
        for j,x in enumerate((-1.25,-.4,.45,1.22)):
            q(f'Knuckle {j+1}','slate',x-.39,9.65,5.15,x+.39,11.95,6.82)
        xu = -1 if i == 0 else 1
        q('Thumb stone','basalt',xu*1.98-.49,6.45,6.15,xu*1.98+.49,8.8,8.15)
        q('Clasp','bronze',-.45,4.3,5.75,.45,6.0,6.3)
    return out


def mace():
    return [
        b('Palm shaft','Grip','wood',(7.22,1.35,7.38),(8.78,10.1,8.62)),
        b('Pommel shoe','Grip','bronze',(7.0,.85,7.15),(9.0,1.55,8.85)),
        b('Octagonal grip faces','Grip','hide',(7.02,1.5,7.15),(8.98,5.0,8.85)),
        b('Wrist stop','Grip','bronze',(6.92,4.87,7.02),(9.08,5.58,8.98)),
        b('Neck joint','Anchor','bronze',(6.65,8.62,6.7),(9.35,9.67,9.3)),
        b('Central boulder','Impact head','slate',(4.55,9.62,5.9),(11.45,13.58,10.3)),
        b('Lower cleavage face','Impact head','basalt',(5.35,8.91,6.11),(10.78,9.62,9.93)),
        b('Upper cleavage face','Impact head','slate',(5.36,13.58,6.45),(10.65,14.65,9.94)),
        b('Left spur','Impact head','basalt',(3.8,10.04,6.7),(4.55,13.0,9.81)),
        b('Right spur','Impact head','slate',(11.45,10.2,6.66),(12.5,13.05,9.64)),
        b('Front crystal plane','Impact head','slate',(5.22,10.35,5.12),(7.82,12.92,5.9)),
        b('Offset seam','Impact head','basalt',(7.82,10.05,5.46),(10.5,12.72,5.9)),
        b('Back ring brace','Anchor','bronze',(7.18,9.48,10.3),(8.86,13.85,10.78)),
        b('Front ring brace','Anchor','bronze',(6.07,9.42,5.04),(7.02,14.22,5.54)),
        b('Left rivet','Anchor','bronze',(4.75,11.03,5.54),(5.37,11.72,6.0)),
        b('Right rivet','Anchor','bronze',(10.57,11.24,5.59),(11.28,11.92,6.02)),
    ]


def bow(state):
    stage = {'idle':0,'pull0':1,'pull1':2,'pull2':3}[state]
    # Recurve visibly closes at the far limb and string moves toward hand; four model predicates.
    flex = stage*.38
    handle = [
        b('Layered maple riser','Riser','wood',(7.7,6.2,7.25),(9.3,9.8,8.75)),
        b('Split grip binding','Riser','hide',(7.37,6.72,7.08),(9.63,9.28,8.92)),
        b('Upper reinforcing plate','Riser','bronze',(7.44,9.24,7.0),(9.47,9.82,9.0)),
        b('Lower reinforcing plate','Riser','bronze',(7.44,6.18,7.0),(9.47,6.76,9.0)),
    ]
    for side,f in (('Upper limb',1),('Lower limb',-1)):
        def piece(name,mat,x0,y0,z0,x1,y1,z1,angle=0):
            y0,y1=sorted((8+f*y0,8+f*y1))
            rotation = None
            if angle: rotation=dict(origin=[(x0+x1)/2,(y0+y1)/2,8],axis='z',angle=f*angle,rescale=False)
            handle.append(b(name,side,mat,(x0,y0,z0),(x1,y1,z1),rotation))
        piece('Inner lamination','wood',7.8,1.45,7.32,9.08,4.1,8.66,22.5)
        piece('Main limb hardwood','wood',6.48+flex*.25,3.02,7.4,7.72+flex*.25,5.65-flex*.18,8.61,22.5)
        piece('Outer limb hardwood','wood',5.6+flex,4.85-flex*.18,7.55,6.61+flex,7.15-flex*.38,8.44,22.5)
        piece('Pale crest insert','bone',5.48+flex,5.1-flex*.18,7.25,6.17+flex,6.92-flex*.38,7.57,22.5)
        piece('Crest nock','bone',5.25+flex,6.7-flex*.35,7.52,6.76+flex,7.55-flex*.48,8.48,-22.5)
        piece('Limb lock','bronze',6.68+flex*.3,4.52-flex*.1,7.13,7.55+flex*.3,5.18-flex*.17,8.79,22.5)
        # Java item elements rotate in 22.5° increments. Stepped cord uses short axis-aligned voxels.
        startx, starty = 5.94+flex, 8+f*(7.15-flex*.48)
        endx, endy = 5.94-stage*.91, 8.
        segments = 33
        for j in range(segments):
            t0,t1 = j/segments,(j+1)/segments
            x0, x1 = sorted((startx+(endx-startx)*t0,startx+(endx-startx)*t1))
            y0, y1 = sorted((starty+(endy-starty)*t0,starty+(endy-starty)*t1))
            handle.append(b(f'Cord {j+1:02}', 'String', 'cord', (x0-.07,y0-.025,7.84),(x1+.07,y1+.025,8.16)))
    return handle


def shape(key,state):
    return {'stonefist_gauntlets':gauntlets,'boulder_mace':mace}.get(key,lambda:bow(state))()


def rgba(image):
    data = BytesIO()
    image.save(data,format='PNG',optimize=True)
    return data.getvalue()


def texture_atlas():
    atlas = Image.new('RGBA',(64,64),(0,0,0,0))
    draw = ImageDraw.Draw(atlas)
    for i,mat in enumerate(MATERIALS):
        for f in range(6):
            x,y=f*9,i*9
            ramp = COLORS[mat]
            c=(3,1,2,2,4,1)[f]
            draw.rectangle((x,y,x+7,y+7),fill=ramp[c])
            draw.line((x,y,x+7,y),fill=ramp[max(0,c-1)])
            draw.line((x,y+7,x+7,y+7),fill=ramp[max(0,c-1)])
            draw.line((x,y,x,y+7),fill=ramp[min(5,c+1)])
            for px,py in ((2,4),(4,2),(6,5),(3,6)):
                draw.point((x+px,y+py),fill=ramp[(c+1) % 6] if (px+f)%2 else ramp[max(0,c-1)])
            if mat in ('wood','hide','slate','basalt'):
                draw.line((x+1,y+6,x+5,y+2),fill=ramp[max(0,c-1)])
    return atlas


def pose(r,t,s): return dict(rotation=r,translation=t,scale=[s]*3)


def poses(key,state):
    if key=='windfeather_bow':
        stage = {'idle':0,'pull0':1,'pull1':2,'pull2':3}[state]
        right=pose([0,-90,18+4*stage],[1-stage*.35,2,1],.8)
        third=pose([-75,255,-37],[-1,-1.5,1.8],.86)
    elif key=='boulder_mace':
        right=pose([0,-56,16],[.5,2,0],.9)
        third=pose([0,90,15],[0,4,1],.99)
    else:
        right=pose([5,-62,12],[0,1.9,-.8],.76)
        third=pose([5,91,4],[0,3,1.8],.78)
    return dict(gui=pose([14,-23,0],[0,0,0],.94),ground=pose([0,0,0],[0,3,0],.55),
                fixed=pose([0,180,0],[0,0,0],.94),firstperson_righthand=right,
                firstperson_lefthand=pose(right['rotation'],right['translation'],right['scale'][0]),
                thirdperson_righthand=third,thirdperson_lefthand=pose(third['rotation'],third['translation'],third['scale'][0]))


def model(key,state,parts):
    elements=[]
    for part in parts:
        material = MATERIALS.index(part['mat'])
        faces={}
        for f,face in enumerate(FACES):
            x,y=f*9,material*9
            faces[face]=dict(uv=[(x+.25)/4,(y+.25)/4,(x+7.75)/4,(y+7.75)/4],texture='#0')
        element={'from':part['a'],'to':part['z'],'faces':faces}
        if part['rotation']: element['rotation']=part['rotation']
        elements.append(element)
    return dict(credit='ORIGINS original voxel art',gui_light='front',
                textures={'0':NS+':signature/material_atlas','particle':NS+':signature/material_atlas'},
                elements=elements,display=poses(key,state))


def editor(key,state,parts,render,tex):
    uid = lambda n: str(uuid5(NAMESPACE_URL,f'origins/signature/{key}/{state}/{n}'))
    grouped=defaultdict(list)
    editable=[]
    for i,(part,e) in enumerate(zip(parts,render['elements'],strict=True)):
        ident=uid(i)
        grouped[part['group']].append(ident)
        ang=[0,0,0]
        if part['rotation']: ang['xyz'.index(part['rotation']['axis'])]=part['rotation']['angle']
        editable.append(dict(name=part['name'],from_=e['from'],to=e['to'],uuid=ident,type='cube',box_uv=False,
                      origin=part['rotation']['origin'] if part['rotation'] else [8,8,8],rotation=ang,
                      faces={k:dict(uv=[round(n*4,4) for n in face['uv']],texture=0) for k,face in e['faces'].items()}))
        editable[-1]['from']=editable[-1].pop('from_')
    outliner=[dict(name=group,uuid=uid('group:'+group),origin=[8,8,8],children=ids,export=True,visibility=True)
              for group,ids in grouped.items()]
    return dict(meta=dict(format_version='4.10',model_format='java_block',box_uv=False),name=GEAR[key][0]+' — '+state,
                resolution=dict(width=64,height=64),credit='ORIGINS original voxel art',
                elements=editable,outliner=outliner,display=render['display'],
                textures=[dict(id='0',uuid=uid('paint'),name='ORIGINS Signature Material Atlas.png',namespace=NS,
                   folder='signature',source='data:image/png;base64,'+b64encode(tex).decode(),mode='bitmap',
                   internal=True,width=64,height=64,uv_width=64,uv_height=64)])

def icon(key,state):
    im=Image.new('RGBA',(32,32),(0,0,0,0))
    p=ImageDraw.Draw(im)
    D='#242327'
    def poly(points,fill,edge=None): p.polygon(points,fill=fill,outline=edge)
    def line(points,fill,width=1): p.line(points,fill=fill,width=width)
    if key=='stonefist_gauntlets':
        def fist(ox,oy,small=False):
            def q(points,fill,edge=None):poly([(x+ox,y+oy) for x,y in points],fill,edge)
            q([(1,13),(1,8),(2,6),(3,2),(6,1),(7,2),(8,1),(10,2),(12,3),(13,7),(14,9),(14,14),(12,17),(12,19),(4,19),(3,17)],'#434e48',D)
            q([(2,12),(3,9),(5,9),(5,14),(3,15)],'#76806d',D)
            q([(4,4),(5,3),(7,3),(7,7),(5,9),(3,8)],'#a2a889',D)
            q([(7,4),(8,3),(10,4),(11,6),(10,10),(7,9)],'#c4c598',D)
            q([(10,5),(11,4),(12,6),(12,10),(10,12),(9,10)],'#7e876f',D)
            q([(5,10),(8,8),(10,12),(12,11),(12,15),(10,16),(5,16)],'#687567',D)
            q([(4,15),(11,15),(13,16),(12,18),(4,18)],'#a77743',D)
            q([(5,16),(11,16),(11,17),(5,17)],'#d4a35d')
            q([(6,11),(8,11),(8,13),(6,12)],'#a0a889')
            if not small:q([(7,17),(8,17),(9,18),(8,19),(7,18)],'#dfb979')
        fist(1,3,True);fist(14,9)
    elif key=='boulder_mace':
        poly([(2,26),(12,16),(15,15),(16,18),(7,30),(4,30)],'#694333',D)
        line([(5,26),(13,18)],'#a4774e',2)
        poly([(3,26),(6,25),(8,27),(6,29),(4,30),(2,28)],'#ad773e',D)
        poly([(10,18),(12,15),(15,13),(17,13),(18,17),(16,20),(13,21)],'#bc8848',D)
        poly([(10,12),(11,7),(15,4),(20,2),(25,3),(29,6),(29,11),(27,15),(24,18),(17,19),(13,17)],'#697363',D)
        poly([(12,11),(12,8),(16,5),(21,3),(25,4),(23,7),(19,8),(16,10)],'#a2ac88',D)
        poly([(20,8),(24,6),(28,7),(28,11),(25,15),(21,15),(19,10)],'#7d886e',D)
        poly([(12,12),(16,10),(19,10),(21,15),(17,18),(14,16)],'#4f5a51',D)
        poly([(18,4),(20,3),(21,4),(19,7),(17,10),(17,15),(16,16),(15,15),(15,10)],'#bc8848',D)
        line([(19,4),(16,10),(16,14)],'#efc674')
        line([(23,8),(26,8),(25,11),(23,13)],'#aaa982')
        poly([(18,16),(21,15),(24,16),(22,17),(19,18)],'#88957a')
    else:
        stage={'idle':0,'pull0':1,'pull1':2,'pull2':3}[state]
        poly([(20,2+stage),(22,2+stage),(21,5+stage//2),(18,8),(18,11),(15,14),(15,17),(17,20),
              (19,23),(20,26-stage//2),(23,28-stage),(23,30-stage),(20,30-stage),(18,27-stage//2),(16,24),
              (15,21),(12,18),(12,13),(15,9),(17,5+stage//2)],'#7d5440',D)
        line([(20,3+stage),(17,7),(16,10),(13,14),(13,17),(16,21),(17,24),(21,29-stage)],'#cb915d',2)
        line([(20,4+stage),(21+2*stage,15),(21,28-stage)],'#d8c698')
        line([(13,13),(13,18)],'#3b2a2b',2)
        line([(14,13),(14,17)],'#9e7355')
        poly([(16,6+stage//2),(17,4+stage),(20,2+stage),(21,3+stage),(19,5+stage//2),(19,6+stage//2)],
             '#e4c492',D)
        poly([(18,24),(20,25),(22,28-stage),(22,29-stage),(20,29-stage),(18,26-stage//2)],'#ebc991',D)
        p.point((16,9),fill='#f0c678');p.point((17,22),fill='#f0c678')
        if stage:
            line([(14,15),(21+stage*2,15)],'#b28e57')
            poly([(12,15),(14,14),(14,16)],'#d4c4a5',D)
    return im


def write(zipper,path,data):
    if not isinstance(data,(str,bytes)): data=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    zipper.writestr(path,data)


def legacy_model(base,root):
    path='assets/minecraft/models/item/'+base+'.json'
    original=None
    if base=='bow':
        # Decline layering over an unknown third-party override rather than erasing it.
        # Compiler output from the matching ORIGINS branch is required for the shared vanilla path.
        with ZipFile(root/'ORIGINS-Models.zip') as z: original=json.loads(z.read(path))
    if original is None:
        original=dict(parent='minecraft:item/'+('handheld' if base=='iron_axe' else 'generated'),
                      textures={'layer0':'minecraft:item/'+base})
    return path,original


def resolved(rules,props):
    return next((item['model'] for item in reversed(rules) if all(props.get(k,-1)>=v for k,v in item['predicate'].items())),None)


def entry(key,state):
    return key if state=='idle' else key+'_'+state

def states(base):
    rules=[('idle',{})]
    if base=='bow': rules += [('pull0',{'pulling':1}),('pull1',{'pulling':1,'pull':.65}),('pull2',{'pulling':1,'pull':.9})]
    return rules


def standalone_gallery(target,assets):
    target.write_text('''<!doctype html><html lang="es"><meta charset=utf-8>
<title>ORIGINS · Taller de armas</title><style>
*{box-sizing:border-box}body{margin:0;background:#15191a;color:#f2e4c6;font:16px system-ui}
header,section,footer{max-width:1000px;margin:auto;padding:20px}
header{padding-top:35px}h1{color:#efc784;font-weight:740;margin:0}p{color:#c9c0a8}
.controls{display:flex;flex-wrap:wrap;gap:12px;align-items:center}.controls>*{font:inherit}
button,select{padding:8px 11px;background:#262f2e;border:1px solid #786c52;color:inherit;border-radius:4px}
canvas{width:100%;height:auto;display:block;background:radial-gradient(ellipse,#424537 0%,#252b27 59%,#151a19 100%);touch-action:none}
img{image-rendering:pixelated;width:80px;height:80px;background:#30342d;border:1px solid #696651}
.readout{display:flex;gap:14px;align-items:center}.note{color:#acb4a6}
</style><header><h1>Taller de los Tres Reinos</h1><p>Slice de Signature Equipment · Geodude / Pidgey · Modelo de voxel original</p></header>
<section><div class=controls><label>Pieza <select id=item></select></label><label>Tensado <select id=state></select></label>
<button id=reset type=button>Restablecer cámara</button></div><p class=note>Arrastra el modelo o usa las flechas con el lienzo enfocado.</p>
<canvas width=800 height=580 id=scene tabindex=0 aria-label="Modelo tridimensional giratorio"></canvas>
<div class=readout><img id=icon alt="Sprite del inventario"><p id=details></p></div></section>
<footer class=note>Visualizador independiente: la vista usa colores de la textura por cara; no reemplaza la prueba dentro de Minecraft ni Blockbench.</footer>
<script>const assets=/*ASSETS*/;
const item=document.querySelector('#item'),state=document.querySelector('#state'),cv=document.querySelector('canvas'),ctx=cv.getContext('2d');
let yaw=2.64,pitch=.18,drag=null;
const cand=(a,t)=>{const c=Math.cos(t),s=Math.sin(t);return[a[0]*c-a[1]*s,a[0]*s+a[1]*c]};
const axis=(v,a,t)=>{const w=[...v], i=([1,2,0])[a],j=([2,0,1])[a];[w[i],w[j]]=cand([v[i],v[j]],t);return w};
for(const [key,val] of Object.entries(assets))item.add(new Option(val.name,key));
function choose(){state.innerHTML='';for(const k of Object.keys(assets[item.value].variants))state.add(new Option(k==='idle'?'Reposo':{'pull0':'Inicial','pull1':'Parcial','pull2':'Completo'}[k],k));state.disabled=state.length===1;draw()}
function draw(){
 const a=assets[item.value], v=a.variants[state.value];if(!v)return;
 const variant=document.querySelector('#icon');variant.src=v.icon;
 document.querySelector('#details').textContent=a.name+' · '+v.parts.length+' piezas editables · '+a.base+' / '+a.cmd;
 ctx.clearRect(0,0,cv.width,cv.height);
 const faces=[[0,1,3,2],[1,5,7,3],[4,6,7,5],[0,2,6,4],[2,3,7,6],[0,4,5,1]], order=[];
 for(const p of v.parts){
 const boxes=[[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]];
 const vert=boxes.map(bits=>{let x=bits.map((g,n)=>(g?p.z:p.a)[n]);if(p.rotation){
 const o=p.rotation.origin;
 x=axis(x.map((n,i)=>n-o[i]),'xyz'.indexOf(p.rotation.axis),p.rotation.angle*Math.PI/180).map((n,i)=>n+o[i]);}
 x=axis(axis(x.map(n=>n-8),1,yaw),0,pitch);return x});
 faces.forEach((h,i)=>{
 const verts=h.map(n=>vert[n]), r=verts[0],q=verts[1],s=verts[2];
 const normal=(q[0]-r[0])*(s[1]-r[1])-(q[1]-r[1])*(s[0]-r[0]);
 if(normal<=0)order.push({v:verts,depth:verts.reduce((a,b)=>a+b[2],0)/4,fill:a.colors[p.mat][[3,1,2,2,4,1][i]]});});
 }
 order.sort((a,b)=>a.depth-b.depth);
 for(const face of order){ctx.beginPath();for(const [x,y] of face.v)ctx.lineTo(cv.width*.5+x*28,cv.height*.5-y*28);ctx.closePath();ctx.fillStyle=face.fill;ctx.fill();ctx.strokeStyle='rgba(28,23,19,.25)';ctx.lineWidth=.65;ctx.stroke()}
 cv.dataset.ready='true';cv.dataset.faces=String(order.length);
}
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY]});
cv.addEventListener('pointermove',e=>{if(!drag)return;yaw+=(e.clientX-drag[0])*.012;pitch+=(e.clientY-drag[1])*.012;drag=[e.clientX,e.clientY];draw()});
cv.addEventListener('pointerup',()=>{drag=null});cv.addEventListener('pointercancel',()=>{drag=null});
cv.addEventListener('keydown',e=>{const dirs={ArrowLeft:[-.18,0],ArrowRight:[.18,0],ArrowUp:[0,-.18],ArrowDown:[0,.18]};if(e.key in dirs){e.preventDefault();yaw+=dirs[e.key][0];pitch+=dirs[e.key][1];draw()}});
item.addEventListener('change',choose);state.addEventListener('change',draw);
document.querySelector('#reset').onclick=()=>{yaw=2.64;pitch=.18;draw()};choose();
</script></html>'''.replace('/*ASSETS*/',json.dumps(assets,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')),encoding='utf-8')


def build(root):
    root.mkdir(parents=True,exist_ok=True)
    tex=rgba(texture_atlas())
    gallery={}
    resource='assets/'+NS+'/'
    with ZipFile(root/'ORIGINS-Signature-Art-Overlay.zip','w',ZIP_DEFLATED) as packed, \
         ZipFile(root/'ORIGINS-Signature-Blockbench.zip','w',ZIP_DEFLATED) as editable:
        write(packed,'pack.mcmeta',dict(pack=dict(pack_format=34,description='ORIGINS Signature Equipment · visual preview')))
        write(packed,resource+'textures/signature/material_atlas.png',tex)
        write(editable,'textures/material_atlas.png',tex)
        for key,(name,species,base,cmd) in GEAR.items():
            a=gallery[key]=dict(name=name,species=species,base=base,cmd=cmd,colors=COLORS,variants={})
            topath,orig=legacy_model(base,root)
            old=orig.pop('overrides',[])
            boundary=[i for i,r in enumerate(old) if r['predicate'].get('custom_model_data',0)>cmd]
            idx=min(boundary,default=len(old))
            entries=[]
            for state,extra in states(base):
                ref=entry(key,state)
                parts=shape(key,state)
                render=model(key,state,parts)
                sprite=rgba(icon(key,state))
                textref=NS+':signature/'+ref
                # Render line art in GUI, original solid in hands. 1.21.1 uses one Java model per predicate,
                # so export the PNG independently for docs/resource authors; the default in-game model is solid.
                write(packed,resource+'models/signature/'+ref+'.json',render)
                write(packed,resource+'textures/signature/'+ref+'.png',sprite)
                write(editable,f'{species}/{ref}.bbmodel',editor(key,state,parts,render,tex))
                write(editable,f'{species}/{ref}.png',sprite)
                entries.append(dict(predicate=dict(custom_model_data=cmd,**extra),model=textref))
                a['variants'][state]=dict(parts=parts,icon='data:image/png;base64,'+b64encode(sprite).decode())
            if base=='bow':
                previous=max(r['predicate'].get('custom_model_data',0) for r in old[:idx])
                entries.extend(dict(model=r['model'],predicate=dict(r['predicate'],custom_model_data=cmd+1))
                               for r in old[:idx] if r['predicate'].get('custom_model_data',0)==previous)
            if base!='bow':
                catch=NS+':signature/vanilla_'+base
                write(packed,resource+'models/signature/vanilla_'+base+'.json',orig)
                entries.append(dict(predicate={'custom_model_data':cmd+1},model=catch))
            write(packed,topath,dict(orig,overrides=old[:idx]+entries+old[idx:]))
        write(editable,'READ-ME.txt','Open a .bbmodel via File > Open Model in Blockbench. Textures are embedded; external atlas is included for editing. Colors are ORIGINS original. All states are independent editable Java Block/Item models. The gauntlet file shows the pair as one item; it does not duplicate gameplay mechanics.')
    standalone_gallery(root/'ORIGINS-Signature-Gallery.html',gallery)
    verify(root)


def verify(root):
    P='assets/'+NS+'/'
    with ZipFile(root/'ORIGINS-Signature-Art-Overlay.zip') as p,ZipFile(root/'ORIGINS-Signature-Blockbench.zip') as bb:
        for zipper in (p,bb):
            assert zipper.testzip() is None and len(set(zipper.namelist()))==len(zipper.namelist())
        assert json.loads(p.read('pack.mcmeta'))['pack']['pack_format']==34
        for key,(_,species,base,cmd) in GEAR.items():
            path,orig=legacy_model(base,root)
            new=json.loads(p.read(path))['overrides']
            before=orig.get('overrides',[])
            # No legacy third-party or ORIGINS behavior changes below this new model range or at reset marker.
            for probe in ({},{'custom_model_data':421807},{'custom_model_data':423203},{'custom_model_data':423203,'pulling':1,'pull':.95},{'custom_model_data':424000},
                          {'pulling':1,'pull':.95},{'custom_model_data':421807,'pulling':1,'pull':.95}):
                assert resolved(new,probe)==resolved(before,probe) or (
                    base!='bow' and probe.get('custom_model_data',0)>=cmd+1 and
                    resolved(new,probe)==NS+':signature/vanilla_'+base
                ),(key,probe)
            for state,extra in states(base):
                ref=entry(key,state)
                assert resolved(new,dict(custom_model_data=cmd,**extra))==NS+':signature/'+ref
                r=json.loads(p.read(P+'models/signature/'+ref+'.json'))
                project=json.loads(bb.read(f'{species}/{ref}.bbmodel'))
                assert project['meta']['model_format']=='java_block' and project['resolution']=={'width':64,'height':64}
                oldtex=b64decode(project['textures'][0]['source'].split(',')[1])
                assert oldtex==p.read(P+'textures/signature/material_atlas.png')
                assert len(r['elements'])==len(project['elements'])
                ee={e['uuid'] for e in project['elements']}
                gg=[v for g in project['outliner'] for v in g['children']]
                assert len(gg)==len(ee)==len(set(gg)) and ee==set(gg)
                assert len(project['outliner'])>=2
                for model,element in zip(r['elements'],project['elements'],strict=True):
                    assert all(-16<=a<z<=32 for a,z in zip(model['from'],model['to']))
                    assert all(model[f]==element[f] for f in ('from','to'))
                    if 'rotation' in model:
                        assert model['rotation']['angle'] in (-45,-22.5,0,22.5,45)
                    for face in FACES:
                        assert all(0<=u<=16 for u in model['faces'][face]['uv'])
                        assert element['faces'][face]['uv']==[round(u*4,4) for u in model['faces'][face]['uv']]
                sprite=bb.read(f'{species}/{ref}.png')
                assert p.read(P+'textures/signature/'+ref+'.png')==sprite
                im=Image.open(BytesIO(sprite))
                assert im.size==(32,32) and im.mode=='RGBA' and im.getextrema()[3]==(0,255)
        for group in ('Geodude','Pidgey'):
            assert len([n for n in bb.namelist() if n.startswith(group) and n.endswith('.bbmodel')])=={'Geodude':2,'Pidgey':4}[group]
    print('PASS: 3 distinct art sets / 6 native model states / 6 PNG sprites; all IDs, UVs, transforms, textures and pack overrides verified.')


def merged_files(base,overlay):
    allowed={f'assets/minecraft/models/item/{params[2]}.json' for params in GEAR.values()}
    edits=set(overlay.namelist())-{'pack.mcmeta'}
    assert edits & set(base.namelist()) <= allowed, 'Signature model would replace an unrelated base entry'
    assert allowed <= edits
    return {name:(overlay if name in edits else base).read(name) for name in sorted(set(base.namelist())|edits)}


def read_zip(path):
    zipper=ZipFile(path)
    assert zipper.testzip() is None and len(zipper.namelist())==len(set(zipper.namelist())), str(path)
    return zipper


def verify_merge(root):
    with read_zip(root/'ORIGINS-Models.zip') as base, read_zip(root/'ORIGINS-Signature-Art-Overlay.zip') as ext, \
         read_zip(root/'ORIGINS-Models-Signature.zip') as full:
        intended=merged_files(base,ext)
        assert full.namelist()==list(intended)
        assert all(full.read(name)==data for name,data in intended.items())
        assert full.read('pack.mcmeta')==base.read('pack.mcmeta')
        for key,(_,_,kind,cmd) in GEAR.items():
            location,original=legacy_model(kind,root)
            prior=original.get('overrides',[])
            rules=json.loads(full.read(location))['overrides']
            wrapper=NS+':signature/vanilla_'+kind
            if kind!='bow':
                assert json.loads(full.read('assets/'+wrapper.replace(':','/models/')+'.json'))==original
            props=({}, {'pulling':1}, {'pulling':1,'pull':.649}, {'pulling':1,'pull':.65},
                   {'pulling':1,'pull':.899}, {'pulling':1,'pull':.9}, {'pulling':1,'pull':1})
            ids=(None,0,421799,*range(421800,424003),500000)
            for id_ in ids:
                for pose_props in props if kind=='bow' else ({},):
                    values=dict(pose_props,custom_model_data=id_) if id_ is not None else dict(pose_props)
                    actual=resolved(rules,values)
                    if id_==cmd:
                        state=next(state for state,checks in reversed(states(kind))
                                   if all(values.get(field,-1)>=value for field,value in checks.items()))
                        assert actual==NS+':signature/'+entry(key,state),(key,values,actual)
                        assert 'assets/'+actual.replace(':','/models/')+'.json' in intended
                    else:
                        expected=resolved(prior,values)
                        assert actual==expected or (kind!='bow' and expected is None and actual==wrapper),(key,values,actual,expected)
    print('PASS: combined pack preserves base metadata, files and unrelated custom-model fallbacks, including all Windfeather draw thresholds.')


def merge_pack(root):
    target=root/'ORIGINS-Models-Signature.zip'
    with read_zip(root/'ORIGINS-Models.zip') as base, read_zip(root/'ORIGINS-Signature-Art-Overlay.zip') as ext:
        contents=merged_files(base,ext)
        with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=9) as full:
            for name,data in contents.items():
                info=ZipInfo(name,date_time=(1980,1,1,0,0,0))
                info.compress_type=ZIP_DEFLATED
                info.create_system=3
                info.external_attr=(0o100644 << 16)
                full.writestr(info,data,compresslevel=9)
    verify_merge(root)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build-dir',type=Path,default=BUILD)
    p.add_argument('--verify-only',action='store_true')
    p.add_argument('--merge-base',action='store_true',help='Also produce a standalone ORIGINS-Models-Signature.zip from the matching base pack')
    args=p.parse_args()
    if args.verify_only: verify(args.build_dir)
    else: build(args.build_dir)
    if args.merge_base:
        (verify_merge if args.verify_only else merge_pack)(args.build_dir)

if __name__=='__main__':main()
