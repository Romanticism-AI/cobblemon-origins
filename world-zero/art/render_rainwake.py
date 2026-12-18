"""Review true Rainwake Anvil top blocks. Blank is unbuilt; relief is only coloring."""
from pathlib import Path
from zipfile import ZipFile
import sys,json
from PIL import Image, ImageFont,ImageDraw
from rainwake_scarp import REGION,read,digest,pinned,SOURCE,HOST
parent,trial,out=map(Path,sys.argv[1:])
pinned(parent.read_bytes(),HOST)
with ZipFile(parent) as z: _,old=read(pinned(z.read(REGION),SOURCE))
with ZipFile(trial) as z:
    proof=json.loads(z.read('Rainwake-Scarp-Proof.json'))
    _,b=read(pinned(z.read(REGION),proof['candidateRegion']))
assert all(b[k]==v for k,v in old.items())
R=(2310,-332,2481,-197)
s=4
w,h=(R[2]-R[0])*s,(R[3]-R[1])*s
im=Image.new('RGB',(w+316,h+192),'#19191c'); d=ImageDraw.Draw(im)
top=lambda x,z:(30+(x-R[0])*s,105+(z-R[1])*s)
font=lambda n,sz:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+n+'.ttf',sz)
def caption(x,y,text,size=18,bold=False,color='#efe1cf'):
    d.text((x,y),text,font=font('-Bold' if bold else '',size),fill=color)
caption(30,16,'RAINWAKE SCARP',36,True)
caption(31,65,'ZAPDOS / LATE FULGAR–THUNDERHEAD LINK • EXACT ANVIL',16,True,'#d89570')
P={'moss_block':(88,111,75),'basalt':(88,75,71),'tuff':(119,103,89),'terracotta':(151,94,65),'obsidian':(57,47,60),
'polished_tuff':(157,135,119),'blackstone':(70,65,67),'polished_andesite':(159,150,137),'copper_block':(209,124,67),
'andesite':(119,107,101),'smooth_basalt':(91,75,71),'calcite':(204,190,168),'stone':(129,119,117),
'stone_bricks':(115,104,97),'red_terracotta':(159,76,55),'black_terracotta':(104,76,68),
'dripstone_block':(116,85,71),'deepslate':(85,75,81),'brown_terracotta':(108,76,62),
'yellow_terracotta':(151,119,68)}
ground={}
for (x,y,z),m in b.items():
    if R[0]<=x<R[2] and R[1]<=z<R[3] and y>ground.get((x,z),(-100,''))[0]:
        ground[x,z]=y,m
for (x,z),(y,m) in ground.items():
    el=lambda i,j:ground.get((i,j),(y,''))[0]
    dx=(el(x+1,z)-el(x-1,z))*.5; dz=(el(x,z+1)-el(x,z-1))*.5
    relief=max(.67,min(1.28,.88+(y-145)*.004+(dx*.35+dz*.48)/(1+dx*dx+dz*dz)**.5))
    pigment=P.get(m,(135,129,118))
    p,q=top(x,z)
    d.rectangle((p,q,p+s-1,q+s-1),fill=tuple(round(min(255,v*relief)) for v in pigment))
for path,color in zip(proof['trails'],('#e4ceb4','#e4ceb4','#f2a467','#b3d7cc')):
    pts=[top(x,z) for x,y,z in path]
    d.line(pts,fill='#2d2825',width=6);d.line(pts,fill=color,width=2)
for p,txt,xy in [((2340,-264),'Rainwake Gauge',(2314,-299)),
                  ((2430,-310),'North tie',(2444,-320)),((2447,-215),'South tie',(2442,-202))]:
    px,py=top(*p);xx,yy=top(*xy)
    d.line(((px,py),(xx,yy+8)),fill='#ead9c1',width=1)
    d.ellipse((px-3,py-3,px+3,py+3),outline='#fff2d2',width=2)
    d.text((xx+4,yy-3),txt,font=font('-Bold',15),fill='#fcedd8',stroke_width=2,stroke_fill='#2b2725')
x=w+57
caption(x,120,'N ↑',21,True)
caption(x,188,'SIGNED TERRAIN',18,True)
for i,(name,num,col) in enumerate((('Old-road joins','28 / 32 edges','#e4ceb4'),
                                   ('Sheltered tread','140 edges','#f2a467'),('Exposed rim','262 edges','#b3d7cc'))):
    y=230+i*58;d.line((x,y+9,x+24,y+9),fill=col,width=3);caption(x+35,y-2,name,15,True);caption(x+35,y+21,num,14)
caption(x,420,'MATERIALS',18,True)
for i,(m,k) in enumerate((('tuff','Lee floor'),('moss_block','Sheltered moss'),('basalt','Flow ribs'),('blackstone','Exposed dark scarp'),('copper_block','Gauge copper'))):
    y=449+i*28;d.rectangle((x,y,x+18,y+18),fill=P[m]);caption(x+29,y,k,15)
caption(x,598,'Blank = unbuilt',17,True)
caption(x,633,'40 blocks',15);d.line((x,668,x+160,668),fill='#efdccc',width=2)
for a in (0,80,160):d.line((x+a,663,x+a,673),fill='#efdccc',width=2)
caption(30,h+152,'Native block elevations, custom relief colors, no generated fill. Paths checked offline, not walked in this trial.',15)
im.save(out)
