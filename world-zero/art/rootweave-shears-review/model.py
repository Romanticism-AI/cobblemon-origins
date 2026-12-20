"""Original Rootweave shears editable model; no installed resource pack."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from io import BytesIO
from math import cos,sin,radians
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5
import json
from PIL import Image, ImageDraw
import export

ROOT=Path(__file__).resolve().parent
NS='origins_rootweave_review'
REF=NS+':item/rootweave'
MATS=('d','m','e','h','s','w','a','b')
FACES=('north','east','south','west','up','down')
ORIGIN=[8,8,8]

def corners(part):
    _,_,_,a,b,angle=part
    c,s=cos(radians(angle)),sin(radians(angle))
    return tuple((8+c*(x-8)-s*(y-8),8+s*(x-8)+c*(y-8)) for x,y in
                 ((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1])))

def overlap(p,q):
    if min(p[4][2],q[4][2])<=max(p[3][2],q[3][2]):return False
    a,b=corners(p),corners(q)
    for poly in (a,b):
        for i in (0,1):
            u,v=poly[i],poly[i+1];axis=(u[1]-v[1],v[0]-u[0])
            left=[x*axis[0]+y*axis[1] for x,y in a]
            right=[x*axis[0]+y*axis[1] for x,y in b]
            if min(max(left),max(right))-max(min(left),min(right))<=1e-9:return False
    return True

def validate(parts):
    if len(parts)!=20 or len({p[0] for p in parts})!=20:raise ValueError('unexpected unique parts')
    for name,group,mat,a,b,angle in parts:
        if mat not in MATS or angle not in (-45,-22.5,0,22.5,45) or not all(0<=x<y<=16 for x,y in zip(a,b)):
            raise ValueError('invalid item cuboid '+name)
        if not all(0<=x<=16 and 0<=y<=16 for x,y in corners((name,group,mat,a,b,angle))):
            raise ValueError('rotated part clipped '+name)
    todo=[0];seen=set()
    while todo:
        i=todo.pop()
        if i in seen:continue
        seen.add(i);todo.extend(j for j in range(len(parts)) if j not in seen and overlap(parts[i],parts[j]))
    if len(seen)!=len(parts):raise ValueError('rotated solid geometry disconnected')

def atlas():
    palette=json.loads((ROOT/'pixels.json').read_text())['palette']
    im=Image.new('RGB',(64,64),tuple(palette['o']));draw=ImageDraw.Draw(im)
    for row,mat in enumerate(MATS):
        rgb=palette[mat]
        for i in range(6):
            x,y=i*8,row*8
            shade=(1,.87,.9,.8,1.08,.67)[i]
            tone=tuple(max(0,min(255,round(v*shade))) for v in rgb)
            draw.rectangle((x,y,x+7,y+7),fill=tone)
            if mat=='w':
                for k in range(7):
                    draw.point((x+k,y+(k+2)%8),fill=tuple(palette['a']))
                    draw.point((x+k,y+(k+5)%8),fill=tuple(palette['b']))
            elif mat=='s':
                draw.line((x+1,y+1,x+6,y+1),fill=tuple(palette['m']))
    f=BytesIO();im.save(f,'PNG');return f.getvalue()

def model():
    spec=json.loads((ROOT/'geometry.json').read_text());parts=spec['parts'];validate(parts)
    display={k:dict(rotation=r,translation=t,scale=[s]*3) for k,(r,t,s) in spec['poses'].items()}
    groups=defaultdict(list);cube=[];game=[];tex=atlas();uid=lambda label:str(uuid5(NAMESPACE_URL,NS+'/'+label))
    for name,group,mat,a,b,angle in parts:
        y=MATS.index(mat)*8
        uv={f:[i*8+.125,y+.125,i*8+7.875,y+7.875] for i,f in enumerate(FACES)}
        bounds={'from':a,'to':b}
        game.append(dict(bounds,rotation={'origin':ORIGIN,'axis':'z','angle':angle,'rescale':False},faces={f:{'uv':[v/4 for v in u],'texture':'#0'} for f,u in uv.items()}))
        cube.append(dict(bounds,name=name,uuid=uid(name),origin=ORIGIN,rotation=[0,0,angle],type='cube',box_uv=False,faces={f:{'uv':u,'texture':0} for f,u in uv.items()}))
        groups[group].append(uid(name))
    bb=dict(name='Rootweave Shears review',meta=dict(format_version='4.10',model_format='java_block',box_uv=False),resolution=dict(width=64,height=64),elements=cube,display=display,
            textures=[dict(id='0',uuid=uid('atlas'),name='rootweave.png',width=64,height=64,uv_width=64,uv_height=64,namespace=NS,folder='item',mode='bitmap',internal=True,source='data:image/png;base64,'+b64encode(tex).decode())],
            outliner=[dict(name=g,uuid=uid(g),origin=ORIGIN,children=ids,export=True,visibility=True) for g,ids in groups.items()])
    return bb,dict(gui_light='front',textures={'0':REF,'particle':REF},display=display,elements=game),tex

def write(out):
    bb,game,tex=model();out.mkdir(parents=True,exist_ok=False)
    (out/'Rootweave-Shears.bbmodel').write_text(json.dumps(bb,indent=2)+'\n')
    (out/'rootweave.json').write_text(json.dumps(game,indent=2)+'\n')
    (out/'rootweave.png').write_bytes(tex)
    export.icon().save(out/'rootweave_icon.png')
    (out/'review.json').write_text(json.dumps({'parts':len(game['elements']),'rotatedContactConnected':True,'gameClientTested':False,'selectorChanged':False,'packMounted':False},indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);write(p.parse_args().out)
