"""Top-down coordinate raster of the exact private Kilnward blocks, not a game view."""
from pathlib import Path
from zipfile import ZipFile
import sys,json
from PIL import Image,ImageDraw,ImageFont
from kilnward_fumarole_basin import REGION,WORLD,read,pinned,HOST

host,candidate,out=map(Path,sys.argv[1:])
pinned(host.read_bytes(),HOST)
with ZipFile(host) as z: _,old=read(z.read(WORLD+'/'+REGION))
with ZipFile(candidate) as z:
    _,new=read(z.read(REGION)); report=json.loads(z.read('Kilnward-Fumarole-Proof.json'))
terrain={}
for (x,y,z),mat in new.items():
    if -1168<=x<=-1018 and 2207<=z<=2348 and y>terrain.get((x,z),(-100,0))[0]:
        terrain[x,z]=(y,mat,(x,y,z) in old)
img=Image.new('RGB',(1110,910),'#141a20')
d=ImageDraw.Draw(img)
hi=ImageFont.truetype('DejaVuSans.ttf',30);md=ImageFont.truetype('DejaVuSans.ttf',17)
m=ImageFont.truetype('DejaVuSans.ttf',14)
px=lambda x,z:(65+(x+1168)*5,103+(z-2207)*5)
pal={'basalt':(80,70,65),'blackstone':(55,51,50),'tuff':(141,110,87),'smooth_basalt':(98,94,90),
     'terracotta':(155,86,59),'yellow_terracotta':(204,152,68)}
for (x,z),(y,mat,base) in terrain.items():
    u,v=px(x,z)
    c=(71,80,88) if base else pal.get(mat,(85,81,70))
    factor=max(.65,min(1.2,1+(y-130)*.018))
    d.rectangle((u,v,u+4,v+4),fill=tuple(round(n*factor) for n in c))
for i,x in enumerate(range(-1160,-1018,20)):
    u,v=px(x,2207);d.line((u,v-7,u,v),fill='#839499');d.text((u-21,v-24),str(x),font=m,fill='#b8c4c8')
for z in range(2220,2349,20):
    u,v=px(-1168,z);d.line((u-6,v,u,v),fill='#839499');d.text((8,v-7),str(z),font=m,fill='#b8c4c8')
for path,color in zip(report['paths'],('#f9d18b','#f9d18b','#f38e62','#e4c887')):
    d.line([px(x,z) for x,y,z in path],fill=color,width=3)
for x,y,z in report['ties']:
    u,v=px(x,z);d.ellipse((u-5,v-5,u+5,v+5),fill='#eae7de',outline='#181619',width=2)
for x,z,num in [(-1095,2255,'1'),(-1081,2269,'2'),(-1045,2282,'3')]:
    u,v=px(x,z);d.ellipse((u-10,v-10,u+10,v+10),fill='#241f1e',outline='#f4e6ca',width=2)
    d.text((u-4,v-8),num,font=m,fill='#f4e6ca')
d.text((31,19),'Kilnward Fumarole Basin',font=hi,fill='#fff1df')
d.text((34,57),'Exact native blocks · private terrain review · north up',font=md,fill='#abb9bf')
x=844
for yy,label,txt,color in [(126,'Existing road shoulders','Old terrain shown in slate.','#99a9b0'),
                           (206,'Lower cinder run','158 steps between junctions.','#f38e62'),
                           (286,'Outer basalt levee','240 steps between junctions.','#e4c887'),
                           (366,'1  Fractured basalt plug','2  Ochre dry vent lip','#f4e6ca'),
                           (421,'3  Cooled basalt levee','No active steam or lava.','#f4e6ca')]:
    d.text((x,yy),label,font=md,fill=color);d.text((x,yy+24),txt,font=m,fill='#abb9bf')
d.line((65,849,165,849),fill='#e4c887',width=3)
d.text((66,860),'20 blocks',font=m,fill='#abb9bf')
d.text((274,855),'Coordinate plan, not a Minecraft screenshot or an on-foot approval.',font=m,fill='#abb9bf')
img.save(out)
