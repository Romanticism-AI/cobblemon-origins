"""Compare the five exact native crown edits in matched top and oblique crops."""
from argparse import ArgumentParser
from hashlib import sha256
from importlib.util import spec_from_file_location,module_from_spec
from collections import deque
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from PIL import Image,ImageDraw,ImageFont

from frostpine_canopy_trial import PROFILES,SHA,LEAF,require,adjoining


def text(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)


def top(blocks,palette,cx,cz):
    image=Image.new('RGB',(120,120),'#182329')
    d=ImageDraw.Draw(image)
    top={}
    for (x,y,z),m in blocks.items():
        if abs(x-cx)<=7 and abs(z-cz)<=7 and ((x,z) not in top or top[x,z][0]<y):
            top[x,z]=(y,m)
    for (x,z),(y,m) in top.items():
        tone=palette[m]
        west=top.get((x-1,z),(y,None))[0]
        north=top.get((x,z-1),(y,None))[0]
        scale=max(.67,min(1.22,1+(2*y-west-north)*.035))
        px,pz=(x-cx+7)*8,(z-cz+7)*8
        d.rectangle((px,pz,px+7,pz+7),fill=tuple(round(i*scale) for i in tone))
    return image


def oblique(blocks,palette,cx,cy,cz,h):
    im=Image.new('RGB',(240,150),'#182329')
    d=ImageDraw.Draw(im)
    # Use an identical camera and cut-volume for the two native Anvil inputs;
    # no synthetic foliage, ground, sky, shadowing or orientation randomization.
    cells={(x,y,z):m for (x,y,z),m in blocks.items() if abs(x-cx)<=5 and
           abs(z-cz)<=5 and cy<=y<=cy+h+3}
    vol={(x,y,z):m for (x,y,z),m in cells.items() if m in (LEAF,'spruce_log')}
    # Restrict the oblique crop to the crown joined to the exact selected
    # trunk; neighboring crowns remain visible in the top-down crop only.
    live={(cx,y,cz) for y in range(cy,cy+h)}
    pending=deque(sorted(live))
    while pending:
        for n in adjoining(pending.popleft()):
            if vol.get(n)==LEAF and n not in live:
                live.add(n)
                pending.append(n)
    vol={p:m for p,m in vol.items() if p in live}
    def project(x,y,z):return 120+7*(x-cx-(z-cz)),123+3*(x-cx+z-cz)-6*(y-cy)
    for (x,y,z),m in sorted(vol.items(),key=lambda t:(sum(t[0]),t[0][1],t[0])):
        for p,factor,corners in (
            ((x,y,z+1),.83,[(x,y,z+1),(x+1,y,z+1),(x+1,y+1,z+1),(x,y+1,z+1)]),
            ((x+1,y,z),.65,[(x+1,y,z),(x+1,y,z+1),(x+1,y+1,z+1),(x+1,y+1,z)]),
            ((x,y+1,z),1.15,[(x,y+1,z),(x+1,y+1,z),(x+1,y+1,z+1),(x,y+1,z+1)])):
            if p not in vol:
                base=palette[m]
                d.polygon([project(*v) for v in corners],fill=tuple(round(a*factor) for a in base))
    return im


def compare(world,review,geometry,trial,out):
    sys.path.insert(0,str(world.resolve()/'continental'))
    from frostpine_deadice_fan import REGION,read_region
    spec=spec_from_file_location('previous_raster',review)
    r=module_from_spec(spec);spec.loader.exec_module(r)
    palette={**r.PALETTE,'spruce_log':(126,97,65)}
    require(sha256(geometry.read_bytes()).hexdigest()==SHA,'Not exact native source')
    with ZipFile(geometry) as a, ZipFile(trial) as b:
        left,right=a.read(REGION),b.read(REGION)
        info=json.loads(b.read('Canopy-Trial-Proof.json'))
        for packet,field in ((left,'beforeRegionSha256'),(right,'afterRegionSha256')):
            require(sha256(packet).hexdigest()==info[field],'Trial lineage mismatch')
    _,before=read_region(left,spruce=True)
    _,after=read_region(right,spruce=True)
    page=Image.new('RGB',(1100,1050),'#142025')
    d=ImageDraw.Draw(page)
    d.text((24,19),'FROSTPINE  /  FIVE-CROWN TRIAL',fill='#ebeee4',font=text(30,True))
    d.text((24,65),'Matched Anvil crops   ·   Equal cameras and scale   ·   Oblique views isolate each crown and trunk',fill='#adc5bf',font=text(16))
    for x,name in ((345,'ORIGINAL TOP'),(473,'TRIAL TOP'),(604,'ORIGINAL OBLIQUE'),(851,'TRIAL OBLIQUE')):
        d.text((x,112),name,font=text(13,True),fill='#adc5bf')
    descriptions={
      'W1':('Exposed frost bank','West-pruned; hooked lee tip.'),
      'W2':('Outer shoulder','Bare leader; retained lower boughs.'),
      'E1':('Sheltered eastern toe','Narrow tower; broad low skirt.'),
      'E2':('Raised eastern lip','Low branches sweep downfan.'),
      'E3':('Lower deposited toe','Uneven crown and northern notch.'),
    }
    for i,(tag,(x,z,h),reason,_) in enumerate(PROFILES):
        y0=info['trees'][i]['originalTrunk'][1]
        row=143+i*170
        d.line((24,row-5,1077,row-5),fill='#3e5254')
        d.text((24,row+18),tag+'   '+descriptions[tag][0],font=text(18,True),fill='#ebe4cb')
        d.text((24,row+50),descriptions[tag][1],font=text(14),fill='#adc5bf')
        d.text((24,row+76),f'X {x}   Z {z}',font=text(12),fill='#adc5bf')
        for j,state in enumerate((before,after)):
            page.paste(top(state,palette,x,z),(345+j*128,row+13))
            page.paste(oblique(state,palette,x,y0,z,h),(598+j*240,row))
    d.text((24,1004),'Offline voxel render. No ground was modified; no Minecraft client, install or server.',font=text(14),fill='#adc5bf')
    with out.open("xb") as handle:
        page.save(handle,format="PNG",compress_level=9)

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('world','review','geometry','trial','out'):
        parser.add_argument('--'+arg,type=Path,required=True)
    a=parser.parse_args()
    compare(a.world,a.review,a.geometry,a.trial,a.out)
