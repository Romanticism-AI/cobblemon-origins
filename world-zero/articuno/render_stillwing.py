"""Actual-voxel eye-height plates, not concept art or Minecraft screenshots."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PALETTE={
 'air':(166,185,196),'water':(76,121,147),'stone':(99,108,119),'tuff':(116,123,121),
 'andesite':(135,142,150),'cobblestone':(128,130,130),'stone_bricks':(147,151,153),
 'deepslate_bricks':(79,85,100),'deepslate_tiles':(71,77,91),'polished_deepslate':(87,95,103),
 'spruce_log':(89,69,58),'spruce_leaves':(52,78,81),'spruce_fence':(101,76,60),
 'spruce_planks':(108,84,66),'stripped_spruce_log':(123,100,74),
 'calcite':(207,213,208),'snow_block':(227,237,240),'snow':(231,239,243),
 'packed_ice':(153,190,211),'blue_ice':(114,164,202),'light_blue_stained_glass':(105,160,195),
 'blue_stained_glass':(91,145,183),'oxidized_copper':(89,132,133),'prismarine_bricks':(98,134,136),
 'soul_lantern':(157,220,230),'lantern':(251,197,112),'gravel':(146,142,130),
 'podzol':(106,112,91),'grass_block':(116,140,104),'dirt_path':(137,122,99),
 'dirt':(99,89,74),'coarse_dirt':(135,122,101),'mossy_stone_bricks':(124,136,125),
}
LIGHTS={'lantern','soul_lantern','sea_lantern','glowstone','shroomlight'}

def volume(data):
    h,d,w=186,data['depth'],data['width']
    base=data['base_y']
    mat={'air':0}
    def mid(k):
        if k not in mat:mat[k]=len(mat)
        return mat[k]
    vox=np.zeros((h-base,d,w),dtype=np.uint8)
    for z,row in enumerate(data['terrain']):
        for x,(y,m,water) in enumerate(row):
            if y>base:vox[:y-base,z,x]=mid('stone')
            if m=='grass_block' and y-2>=base:vox[y-base-2:y-base,z,x]=mid('dirt')
            vox[y-base,z,x]=mid(m)
            if water is not None:vox[y-base+1:water-base+1,z,x]=mid('water')
    for x,y,z,m in data['blocks']:vox[y-base,z,x]=mid(m)
    return vox,mat

def look(vox,mat,base,feet,aim,pixels=(620,352),far=190):
    W,H=pixels
    origin=np.array((feet[0]+.5,feet[1]+1.62,feet[2]+.5))
    f=np.array(aim)-origin;f/=np.linalg.norm(f)
    right=np.cross(f,(0,1,0));right/=np.linalg.norm(right)
    up=np.cross(right,f)
    U,V=np.meshgrid(np.linspace(-.81,.81,W),np.linspace(.46,-.46,H))
    rays=(f+U[:,:,None]*right+V[:,:,None]*up).reshape(-1,3)
    rays/=np.linalg.norm(rays,axis=1)[:,None]
    hit=np.zeros(W*H,dtype=np.uint8)
    xyz=np.zeros((W*H,3),dtype=np.int32)
    normals=np.zeros((W*H,3))
    distances=np.zeros(W*H)
    active=np.arange(W*H)
    for t in np.arange(.25,far,.31):
        if not active.size:break
        axis=np.floor(origin+t*rays[active]).astype(np.int32)
        x,y,z=axis.T
        ok=(x>=0)&(x<vox.shape[2])&(z>=0)&(z<vox.shape[1])&(y>=base)&(y<base+vox.shape[0])
        values=np.where(ok,vox[np.clip(y-base,0,vox.shape[0]-1),np.clip(z,0,vox.shape[1]-1),np.clip(x,0,vox.shape[2]-1)],0)
        entered=values!=0
        found=active[entered]
        if found.size:
            hit[found]=values[entered];distances[found]=t;xyz[found]=axis[entered]
            before=np.floor(origin+(t-.31)*rays[found]).astype(np.int32)
            faces=axis[entered]!=before
            normals[found]=-(faces.astype(float)*np.sign(rays[found]))
        active=active[~entered & ok]
    sky=np.array((169,192,211),dtype=float)+np.clip(rays[:,1],-.3,.6)[:,None]*np.array((-60,-27,-3))
    light=np.maximum(0,normals@np.array((-.59,.71,.38)))
    lum=.64+light*.40
    colors=np.array([PALETTE.get(m,(138,141,144) if 'stone' in m or 'brick' in m else (120,109,96)) for m in mat])
    minute=((xyz@np.array((6113,313,2987)))%13-6)/126
    rgb=colors[hit]*(lum+minute)[:,None]
    bright=np.isin(hit,[mat[k] for k in LIGHTS if k in mat])
    rgb[bright]=colors[hit[bright]]
    fog=np.clip((distances-17)/204,0,.70)[:,None]
    rgb=np.where(hit[:,None]>0,rgb*(1-fog)+sky*fog,sky)
    return Image.fromarray(np.uint8(np.clip(rgb,0,255).reshape(H,W,3)))

def overview(data,vox,mat):
    h,d,w=vox.shape
    top=h-1-np.argmax((vox!=0)[::-1],axis=0)
    material=vox[top,np.arange(d)[:,None],np.arange(w)[None,:]]
    derivative=np.roll(top,1,axis=0)+np.roll(top,1,axis=1)-2*top
    light=np.clip(.73+top*.003+derivative*.034,.52,1.18)
    colors=np.array([PALETTE.get(m,(126,129,128)) for m in mat])
    im=Image.fromarray(np.uint8(np.clip(colors[material]*light[:,:,None],0,255)))
    return im.resize((640,512),Image.Resampling.NEAREST)

def render(data,out):
    out.mkdir(parents=True,exist_ok=True)
    vox,mat=volume(data)
    try:
        label=ImageFont.truetype('DejaVuSans.ttf',21)
        title=ImageFont.truetype('DejaVuSans.ttf',32)
        cap=ImageFont.truetype('DejaVuSans.ttf',16)
    except OSError:
        label=title=cap=ImageFont.load_default()
    frames=[]
    for i,c in enumerate(data['cameras']):
        im=look(vox,mat,data['base_y'],c['feet'],c['toward'])
        im.save(out/f'{i+1:02d}-{c["label"].lower().replace(" ","-")}.png')
        frames.append(im)
    sheet=Image.new('RGB',(1296,1340),(25,36,42));p=ImageDraw.Draw(sheet)
    p.text((18,15),'STILLWING SANCTUARY / ARTICUNO',font=title,fill=(224,236,244))
    p.text((19,60),('Escenas de bloques integrados' if data['authored_architecture'] else 'Terreno preliminar; arquitectura ausente')+
        ' · Cámara a 1,62 bloques sobre los pies · No son capturas de Minecraft',font=cap,fill=(166,196,218))
    for i,c in enumerate(data['cameras']):
        left=(i%2)*642+18;top=(i//2)*410+100
        x,y,z=c['feet']
        p.text((left,top),c['label']+f'  /  {x}, {y}, {z}',font=label,fill=(225,228,225))
        sheet.paste(frames[i],(left,top+34))
    sheet.save(out/'Stillwing-Sanctuary-Player-Eye.jpg',quality=91)
    overview(data,vox,mat).save(out/'Stillwing-Topography.png')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('geometry',type=Path);ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args();render(json.loads(args.geometry.read_text(encoding='utf8')),args.out)

if __name__=='__main__':main()
