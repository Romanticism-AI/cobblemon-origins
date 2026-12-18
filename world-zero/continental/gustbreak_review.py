"""Private Gustbreak native cartographic review; no generated surface pixels."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys
from zipfile import ZipFile
from PIL import Image,ImageDraw,ImageFont

from gustbreak_moor import R,read,digest
BOUNDS=(2138,-965,2428,-690)
COLORS={'andesite':(118,138,137),'polished_andesite':(158,169,163),'tuff':(118,122,102),
        'stone':(115,127,127),'basalt':(89,99,108),'smooth_basalt':(73,86,98),
        'moss_block':(89,125,80),'calcite':(221,222,201),'spruce_log':(139,107,78),
        'spruce_leaves':(57,88,64),'stone_bricks':(120,126,124),
        'stripped_spruce_log':(142,112,79),'copper_block':(189,127,87),
        'polished_tuff':(130,143,126),'snow_block':(228,236,233),
        'polished_basalt':(81,98,103),'light_gray_terracotta':(145,133,123)}
INK='#e9dfc5';BG='#1a2528';MUTED='#b7c9c3';HIGH='#fbca89';LOW='#84e1d1'
ORIGIN=(25,126)


def mapped(x,z):
    return ORIGIN[0]+2+3*(x-BOUNDS[0]),ORIGIN[1]+2+3*(z-BOUNDS[1])


def run(world,archive,out):
    sys.path[:0]=[str(world.resolve()/p) for p in ('continental','platform','')]
    with ZipFile(archive) as p:
        raw=p.read(R);proof=json.loads(p.read('Gustbreak-Moor-Proof.json'))
    if digest(raw)!=proof['candidateRegion']:
        raise ValueError('Region hash differs')
    _,b=read(raw)
    x0,z0,x1,z1=BOUNDS
    top={}
    for (x,y,z),m in b.items():
        if x0<=x<x1 and z0<=z<z1 and ((x,z) not in top or y>top[x,z][0]):
            top[x,z]=(y,m)
    native=Image.new('RGBA',(x1-x0,z1-z0))
    for (x,z),(y,m) in top.items():
        dx=top.get((x+1,z),(y,m))[0]-top.get((x-1,z),(y,m))[0]
        dz=top.get((x,z+1),(y,m))[0]-top.get((x,z-1),(y,m))[0]
        shade=max(.70,min(1.22,1+(dx+dz)*.052))
        color=tuple(round(v*shade) for v in COLORS[m])
        native.putpixel((x-x0,z-z0),(*color,255))
    assert sum(x!=0 for x in native.getchannel('A').tobytes())==len(top)
    native=native.resize((native.width*3,native.height*3),Image.Resampling.NEAREST)
    im=Image.new('RGB',(1180,1035),BG)
    im.paste(native,ORIGIN,native)
    d=ImageDraw.Draw(im)
    f=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
    d.text((25,22),'ORIGINS     /     ZAPDOS     /     PRIVATE TERRAIN REVIEW',font=f(15,True),fill=MUTED)
    d.text((25,51),'Gustbreak Moor',font=f(39,True),fill=INK)
    d.text((26,103),'North-up actual Anvil terrain  ·  Native block relief  ·  Drawn paths are geometric QA',font=f(14),fill=MUTED)
    d.rectangle((25,126,895,951),outline='#4e5e60')
    for i,path in enumerate(proof['routePoints']):
        color=INK if i<2 else HIGH if i==2 else LOW
        # Subdued connectors preserve visual hierarchy. Low route dashed.
        pts=[mapped(x,z) for x,y,z in path]
        for width,c in ((5,'#252528'),(2,color)):
            for j,(u,v) in enumerate(zip(pts,pts[1:])):
                if i!=3 or j%6<4:d.line((u,v),fill=c,width=width)
    for name,(x,y,z) in zip(('N','S','G'),(*proof['exactContacts'],proof['splitGaugeEyeStance'])):
        x,z=mapped(x,z)
        d.ellipse((x-9,z-9,x+9,z+9),fill=BG,outline=INK,width=2)
        d.text((x,z),name,font=f(10,True),anchor='mm',fill=INK)
    d.line((913,146,913,936),fill='#4c5c60')
    labs=[('N','North road contact',INK),('S','South road contact',INK),('G','Split Gauge outlook',INK),
          ('━━','Upper wind shelf',HIGH),('┄┄','Lower dry cleft',LOW)]
    for i,(c,name,col) in enumerate(labs):
        y=175+42*i
        d.text((934,y),c,font=f(14,True),fill=col)
        d.text((977,y),name,font=f(14),fill=INK)
    d.line((930,393,1144,393),fill='#4e5e60')
    d.text((932,412),'ADDED DRY FOOTPRINT',font=f(14,True),fill=MUTED)
    d.text((932,446),f'{proof["newColumns"]:,} columns',font=f(23,True),fill=INK)
    d.text((932,487),f'{proof["connectedDryGroundColumns"]:,} reachable',font=f(16),fill=INK)
    d.text((932,514),'in the floor geometry graph',font=f(14),fill=MUTED)
    d.text((932,568),'Ground contrast',font=f(14,True),fill=MUTED)
    for i,(mat,name) in enumerate((('basalt','Wind-scoured basalt'),('moss_block','Sheltered ground'),
                                  ('tuff','Dry tuff cleft'),('calcite','Mineral spine'))):
        y=602+i*29
        d.rectangle((932,y,946,y+13),fill=COLORS[mat])
        d.text((956,y-2),name,font=f(14),fill=INK)
    d.line((933,752,1135,752),fill='#4e5e60')
    d.text((934,778),'N ↑',font=f(14,True),fill=INK)
    d.line((933,837,1008,837),fill=INK,width=2)
    for x in (933,1008):d.line((x,831,x,842),fill=INK,width=2)
    d.text((933,851),'0',font=f(12),fill=MUTED)
    d.text((1008,851),'25 blocks',font=f(12),fill=MUTED,anchor='ra')
    d.text((25,984),'Dark background is not authored terrain. No water, live resources, Minecraft screenshots, or native walking claims.',font=f(14),fill=MUTED)
    with out.open('xb') as h:im.save(h,format='PNG',compress_level=9)
    return {'age':'Optional native plan','region':proof['candidateRegion'],'nativeTopColumnsInFrame':len(top),
            'outputSHA256':digest(out.read_bytes()),'sourceArchive':digest(archive.read_bytes()),
            'nativePlayerScreenshot':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for arg in ('world','archive','out'):p.add_argument('--'+arg,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.world,a.archive,a.out),indent=2))
