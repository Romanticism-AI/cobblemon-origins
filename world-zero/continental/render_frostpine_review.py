"""Rasterize the exact audited Frostpine Anvil: no generated or game terrain."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from PIL import Image,ImageDraw,ImageFont

SHA='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
BOUNDS=(-1392,-363,-1218,-190)  # exclusive maximum X and Z
BLOCK=5
LEFT,TOP=32,134
BG='#131c20'
PAPER='#e7e9df'
MUTED='#a3b5b5'
WEST='#f6c786'
EAST='#8bddda'
PALETTE={
 'andesite':(125,138,141),'tuff':(104,117,112),'spruce_leaves':(55,92,75),
 'calcite':(200,202,188),'polished_andesite':(148,157,151),
 'snow_block':(222,229,222),'packed_ice':(117,170,187),'stripped_spruce_log':(137,104,76),
}


def font(name,size):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+name+'.ttf',size)

def color(base,scale):
    return tuple(min(255,max(0,round(v*scale))) for v in base)

def centre(x,z):
    return LEFT+(x-BOUNDS[0])*BLOCK+BLOCK//2,TOP+(z-BOUNDS[1])*BLOCK+BLOCK//2

def derive(blocks):
    tops={}
    ground={}
    for (x,y,z),m in blocks.items():
        if not (BOUNDS[0]<=x<BOUNDS[2] and BOUNDS[1]<=z<BOUNDS[3]):
            continue
        k=x,z
        if k not in tops or y>tops[k][0]:
            tops[k]=y,m
        if m not in ('spruce_leaves','stripped_spruce_log','spruce_log'):
            ground[k]=max(y,ground.get(k,-65))
    if not set(m for y,m in tops.values())<=PALETTE.keys():
        raise ValueError('Unreviewed native material in crop')
    return tops,ground

def shade(x,z,tops,ground,canopy):
    y,m=tops[x,z]
    # Use native neighbors, not an artificial cliff against no-data.
    # The canopy uses actual surface relief; authored soil gets the ground slope.
    values=ground if m not in ('spruce_leaves','stripped_spruce_log') else canopy
    h=values.get((x,z),y)
    dx=(values.get((x+1,z),h)-values.get((x-1,z),h))*.5
    dz=(values.get((x,z+1),h)-values.get((x,z-1),h))*.5
    norm=(1+dx*dx+dz*dz)**.5
    sun=(.58*dx+.48*dz+.66)/norm
    horizon=max(((tops[k][0]-y)/d for d in (1,2,3,4,6,9,13,19)
                 if (k:=(x-d,z-d)) in tops),default=0)
    shadow=1-.21*max(0,min(1,(horizon-.75)/.55))
    return color(PALETTE[m],max(.63,min(1.23,.82+.31*sun+(y-100)*.0025))*shadow)

def trace_line(draw,points,ink,dashed):
    pixels=[centre(x,z) for x,h,z in points]
    for i,(a,b) in enumerate(zip(pixels,pixels[1:])):
        if not dashed or i%5<3:
            draw.line((a,b),fill='#252522',width=8)
    for i,(a,b) in enumerate(zip(pixels,pixels[1:])):
        if not dashed or i%5<3:
            draw.line((a,b),fill=ink,width=4)

def marker(d,p,type_,ink):
    cx,cy=centre(p[0],p[2])
    r=11
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=BG,outline=ink,width=2)
    d.text((cx,cy),type_,font=font('DejaVuSans-Bold',12),anchor='mm',fill=PAPER)

def plot(reader,source,out):
    if sha256(source.read_bytes()).hexdigest()!=SHA:
        raise ValueError('Exact Reviewed Six geometry required')
    from frostpine_deadice_fan import REGION,read_region,A,B,OBS,OLD_OUTWASH,WEST as W,EAST as E,trace
    with ZipFile(source) as z:
        raw=z.read(REGION)
    packets,blocks=read_region(raw,spruce=True)
    routes=[[(x,h,z) for x,z,h in trace(p)] for p in (W,E)]
    for endpoints,route,length in (([A,OBS],routes[0],94),([B,OBS],routes[1],145)):
        if [route[0],route[-1]]!=endpoints or len(route)!=length+1:
            raise ValueError('Route evidence drifted')
        for x,y,z in route:
            if blocks.get((x,y-1,z)) in (None,'spruce_leaves') or any((x,y+h,z) in blocks for h in range(3)):
                raise ValueError('Exact route lost headroom or support')
        if not all(abs(a[0]-b[0])+abs(a[2]-b[2])==1 and abs(a[1]-b[1])<=1
                   for a,b in zip(route,route[1:])):
            raise ValueError('Exact route ceased to be reciprocal walking geometry')
    x,y,z=OLD_OUTWASH
    if (x,y-1,z) not in blocks or any((x,y+h,z) in blocks for h in (0,1)):
        raise ValueError('Old Outwash Shelf waypoint lost footing')
    tops,ground=derive(blocks)
    im=Image.new('RGB',(1280,1070),BG)
    d=ImageDraw.Draw(im)
    label=font('DejaVuSans',16); big=font('DejaVuSerif',41); micro=font('DejaVuSansMono',13)
    bold=font('DejaVuSans-Bold',17)
    d.text((32,24),'ORIGINS     /     ARTICUNO     /     TERRAIN REVIEW 01',font=micro,fill='#a6bcb5')
    d.text((32,47),'Frostpine Dead-ice Fan',font=big,fill=PAPER)
    d.text((34,104),'Exact native terrain  ·  North-up plan  ·  No generated fill',font=label,fill=MUTED)
    d.line((32,124,1248,124),fill='#38494a')
    native=Image.new('RGBA',(BOUNDS[2]-BOUNDS[0],BOUNDS[3]-BOUNDS[1]))
    # Restrict relief to existing occupied pixels. Blank space is never painted.
    canopy={k:v[0] for k,v in tops.items()}
    for x,z in tops:
        native.putpixel((x-BOUNDS[0],z-BOUNDS[1]),(*shade(x,z,tops,ground,canopy),255))
    if sum(1 for a in native.getchannel('A').tobytes() if a)!=len(tops):
        raise ValueError('Raster writes outside native occupancy')
    layer=native.resize((native.width*BLOCK,native.height*BLOCK),Image.Resampling.NEAREST)
    im.paste(layer,(LEFT,TOP),layer)
    for i,p in enumerate(routes):
        trace_line(d,p,(WEST,EAST)[i],i==1)
    for p,tag,ink in ((A,'W',WEST),(B,'E',EAST),(OBS,'C',PAPER),(OLD_OUTWASH,'O',PAPER)):
        marker(d,p,tag,ink)
    d.rectangle((32,134,902,999),outline='#405052',width=1)
    d.line((925,143,925,986),fill='#405052')
    def note(y,k,title,detail,ink=PAPER):
        d.text((953,y),k,font=bold,fill=ink)
        d.text((985,y),title,font=bold,fill=PAPER)
        for j,line in enumerate(detail):
            d.text((986,y+27+j*22),line,font=label,fill=MUTED)
    d.text((953,160),'EVIDENCED WAYFINDING',font=micro,fill=MUTED)
    note(198,'O','Outwash Shelf',['Existing woodland waypoint.'])
    note(260,'W','West contact',['Upper contour to outlook','94 block-to-block steps.'],WEST)
    note(342,'E','East contact',['Lower wash to outlook','145 block-to-block steps.'],EAST)
    note(425,'C','Calcite outlook',['Shared standing point.'])
    d.line((953,506,1245,506),fill='#405052')
    d.text((953,528),'TOP MATERIALS',font=micro,fill=MUTED)
    for i,(block,name) in enumerate([
        ('andesite','Andesite'),('tuff','Tuff'),('spruce_leaves','Spruce canopy'),('calcite','Calcite'),
        ('polished_andesite','Polished andesite'),('snow_block','Snow'),('packed_ice','Packed ice'),
        ('stripped_spruce_log','Stripped spruce log')]):
        y=558+i*24
        d.rectangle((953,y,971,y+15),fill=PALETTE[block])
        d.text((984,y-2),name,font=label,fill=PAPER)
    d.rectangle((953,756,971,771),outline='#788d8c')
    d.text((984,754),'No authored top block',font=label,fill=MUTED)
    d.line((953,807,1245,807),fill='#405052')
    d.text((963,839),'N',font=bold,fill=PAPER)
    d.polygon([(970,865),(961,888),(970,883),(979,888)],fill=PAPER)
    # 25 blocks in the horizontal plan; steps are measured separately.
    d.line((1009,877,1134,877),fill=PAPER,width=2)
    for x in (1009,1134):
        d.line((x,872,x,882),fill=PAPER,width=2)
    d.text((1009,893),'0',font=micro,fill=MUTED)
    d.text((1134,893),'25 blocks',font=micro,fill=MUTED,anchor='ra')
    ymin,ymax=min(canopy.values()),max(canopy.values())
    d.text((953,947),f'Top Y: {ymin}–{ymax}',font=micro,fill=MUTED)
    d.text((32,1023),'REVIEWED SIX     /     ANVIL c3397bf0     /     CARTOGRAPHIC HILLSHADE, NOT A MINECRAFT SCREENSHOT',font=micro,fill=MUTED)
    with out.open("xb") as handle:
        im.save(handle,format="PNG",compress_level=9)
    return {'sourceSha256':SHA,'region':REGION,'regionSha256':sha256(raw).hexdigest(),
            'readerSha256':sha256((reader/'continental/frostpine_deadice_fan.py').read_bytes()).hexdigest(),
            'regionChunks':len(packets),'cropExclusiveMaxXZ':BOUNDS,'nativeTopColumns':len(tops),
            'backgroundColumns':native.width*native.height-len(tops),
            'topMaterials':dict(Counter(m for y,m in tops.values())),
            'topY':[ymin,ymax],
            'routeSteps':[len(p)-1 for p in routes],'routeHeadsAndFeetVerified':True,
            'minecraftScreenshot':False,'outputSha256':sha256(out.read_bytes()).hexdigest()}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--world-zero',type=Path,required=True)
    p.add_argument('--geometry',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    sys.path.insert(0,str(args.world_zero.resolve()/'continental'))
    print(json.dumps(plot(args.world_zero,args.geometry,args.out),indent=2))
