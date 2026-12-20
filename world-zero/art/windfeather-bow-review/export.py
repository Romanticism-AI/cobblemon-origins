"""Original Windfeather Bow inventory and editable idle / full draw review models."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256,sha1
from io import BytesIO
from math import cos,sin,radians
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5
from zipfile import ZipFile
import json,sys
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from pixel_studio_seed import glyph
from pixel_studio_actions import ACTION_STUDIES
FACES=('north','east','south','west','up','down')
NS='origins_windfeather_review'

def icon():
    data=json.loads((ROOT/'pixels.json').read_text());im=Image.new('RGBA',(32,32))
    for y,(start,row) in enumerate(data['rows']):
        if not 0<=start<=32-len(row):raise ValueError('clipped icon')
        for x,k in enumerate(row,start):
            if k!='.':im.putpixel((x,y),(*data['palette'][k],255))
    if sha256(im.tobytes()).hexdigest()!=data['rgbaSha256']:raise ValueError('manual pixels drifted')
    return im

def atlas():
    data=json.loads((ROOT/'atlas.json').read_text());im=Image.new('RGB',(64,64),'#302725')
    for r,mat in enumerate(data['materials']):
        for face,shift in enumerate((0,-1,0,-1,1,-1)):
            for y,row in enumerate(data['grids'][mat]):
                for x in range(8):
                    k=int(row[7-x if face in (2,3) else x])
                    im.putpixel((8*face+x,8*r+y),tuple(bytes.fromhex(data['palettes'][mat][max(0,min(4,k+shift))][1:])))
    f=BytesIO();im.save(f,'PNG');return f.getvalue(),data['materials']

def corners(part):
    _,_,_,a,b,angle,origin=part;s=sin(radians(angle));c=cos(radians(angle));ox,oy,_=origin
    return [(ox+c*(x-ox)-s*(y-oy),oy+s*(x-ox)+c*(y-oy)) for x,y in
            ((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1]))]
def overlap(p,q):
    if min(p[4][2],q[4][2])<=max(p[3][2],q[3][2]):return False
    a,b=corners(p),corners(q)
    for poly in (a,b):
        for i in (0,1):
            u,v=poly[i],poly[i+1];axis=(u[1]-v[1],v[0]-u[0])
            aa=[x*axis[0]+y*axis[1] for x,y in a];bb=[x*axis[0]+y*axis[1] for x,y in b]
            if min(max(aa),max(bb))-max(min(aa),min(bb))<=1e-9:return False
    return True
def validate(parts,size):
    if len(parts)!=size or len({p[0] for p in parts})!=size:raise ValueError('incorrect bow parts')
    for p in parts:
        if p[5] not in (-45,-22.5,0,22.5,45) or any(not 0<=x<y<=16 for x,y in zip(p[3],p[4])) or any(not 0<=x<=16 or not 0<=y<=16 for x,y in corners(p)):
            raise ValueError('illegal part bounds '+p[0])
    seen=set();stack=[0]
    while stack:
        i=stack.pop()
        if i in seen:continue
        seen.add(i);stack.extend(j for j in range(size) if j not in seen and overlap(parts[i],parts[j]))
    if len(seen)!=size:raise ValueError('disconnected bow geometry')

def model(state):
    spec=json.loads((ROOT/'geometry.json').read_text())
    parts=spec['parts'] if state=='idle' else spec['parts'][:-1]+spec['drawString'];validate(parts,23 if state=='idle' else 25)
    display={k:dict(rotation=r,translation=t,scale=[s]*3) for k,(r,t,s) in spec['poses'].items()}
    tex,mats=atlas();uid=lambda label:str(uuid5(NAMESPACE_URL,NS+'/'+state+'/'+label))
    groups=defaultdict(list);cubes=[];game=[]
    for name,group,mat,a,b,angle,origin in parts:
        y=mats.index(mat)*8;uv={f:[col*8+.125,y+.125,col*8+7.875,y+7.875] for col,f in enumerate(FACES)}
        bounds={'from':a,'to':b};cubes.append(dict(bounds,name=name,uuid=uid(name),origin=origin,rotation=[0,0,angle],type='cube',box_uv=False,faces={f:{'uv':u,'texture':0} for f,u in uv.items()}))
        game.append(dict(bounds,rotation={'origin':origin,'axis':'z','angle':angle,'rescale':False},faces={f:{'uv':[v/4 for v in u],'texture':'#0'} for f,u in uv.items()}))
        groups[group].append(uid(name))
    bb=dict(name='Windfeather Bow '+state,meta=dict(format_version='4.10',model_format='java_block',box_uv=False),resolution=dict(width=64,height=64),
            elements=cubes,display=display,textures=[dict(id='0',uuid=uid('atlas'),name='windfeather.png',width=64,height=64,uv_width=64,uv_height=64,namespace=NS,folder='item',mode='bitmap',internal=True,source='data:image/png;base64,'+b64encode(tex).decode())],
            outliner=[dict(name=g,uuid=uid(g),origin=[8,8,8],children=ids,export=True,visibility=True) for g,ids in groups.items()])
    return bb,dict(gui_light='front',textures={'0':NS+':item/windfeather','particle':NS+':item/windfeather'},display=display,elements=game),tex

def write(out,client=None):
    new=icon()
    entry=next(s for s in ACTION_STUDIES if s[0]=='windfeather_bow')
    old=glyph(entry[2],entry[3])
    # The old archived source may have multiple action variants; do not
    # silently change its dispatch. This output is only new asset review.
    out.mkdir(exist_ok=False,parents=True)
    for state in ('idle','draw'):
        bb,g,tex=model(state)
        (out/('Windfeather-'+state+'.bbmodel')).write_text(json.dumps(bb,indent=2)+'\n')
        (out/('windfeather_'+state+'.json')).write_text(json.dumps(g,indent=2)+'\n')
    (out/'windfeather.png').write_bytes(tex);new.save(out/'windfeather_icon.png')
    samples=[('previous',old),('new',new)];slot=None
    if client is not None:
        if sha1(client.read_bytes()).hexdigest()!='30c73b1c5da787909b2f73340419fdf13b9def88':
            raise ValueError('exact stock Java 1.21.1 required')
        with ZipFile(client) as z:
            for name,file in [('Vanilla bow','bow.png'),('crossbow','crossbow_standby.png')]:
                samples.insert(0,(name,Image.open(BytesIO(z.read('assets/minecraft/textures/item/'+file))).convert('RGBA')))
            slot=Image.open(BytesIO(z.read('assets/minecraft/textures/gui/container/generic_54.png'))).convert('RGBA').crop((7,17,25,35))
    comparison=Image.new('RGB',(110*len(samples),140),'#202833');draw=ImageDraw.Draw(comparison)
    draw.text((8,5),'Windfeather Bow | slot-size review, not game',fill='white')
    for k,(label,orig) in enumerate(samples):
        x=8+k*110;draw.text((x,23),label,fill='white')
        for i,size in enumerate((16,32)):
            for j,bg in enumerate(('#c6c6c6','#363638')):
                a=x+j*44;y=40+i*45
                patch=orig.resize((size,size),Image.Resampling.NEAREST)
                if slot is not None and j==0:
                    comparison.paste(slot.resize((size+size//8,size+size//8),Image.Resampling.NEAREST),(a-size//16,y-size//16))
                else:comparison.paste(bg,(a-2,y-2,a+size+2,y+size+2))
                comparison.paste(patch,(a,y),patch)
    comparison.save(out/'Windfeather-Scale-Review.png')
    (out/'proof.json').write_text(json.dumps({'idleParts':23,'drawParts':25,'staticLimbs':True,'iconRGBA':sha256(new.tobytes()).hexdigest(),
        'previousRGBA':sha256(old.tobytes()).hexdigest(),'exactStockComparison':slot is not None,
        'clientTested':False,'selectorChanged':False,'mounted':False},indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);p.add_argument('--client',type=Path);a=p.parse_args();write(a.out,a.client)
