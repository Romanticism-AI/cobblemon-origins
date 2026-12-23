"""F047 Magnemite Bipolar Fork — original unbound mage focus art."""
from pathlib import Path
from argparse import ArgumentParser
from base64 import b64encode
from uuid import uuid5,NAMESPACE_URL
from PIL import Image
import importlib.util,json,math,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'nightwatch-longbow-identity-v3'))
spec=importlib.util.spec_from_file_location('mantid_helpers',HERE.parent/'mantid-sickles-identity-v3/build.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
from build import q,vec,SIDES
NS='origins_bipolar_v3_review';GRIP=(8.,3.9,8.)
# Original 8x16 oriented material panels: steel facets, oxide brass winding,
# slate isolation, ceramic separator, anodized polarity and copper wire.
P={
'steel':('263643','435564','647a86','a0b7bf','d4e0df'),
'iron':('202a35','344351','4e6069','7d8c91','a8b4b5'),
'copper':('483532','805340','b1794d','d4ad70','f2d6a3'),
'wrap':('222b36','394555','576678','8392a2','a8b6bc'),
'ivory':('514d40','8c8270','b7af95','e7d9b6','fff1d2'),
'red':('492e34','793d47','a95353','d27969','efae8e'),
'blue':('243c53','38617b','488fa7','76c9d3','c6f0e9'),
}
T={
'steel': ['34443321','34433321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','32222211','21111100'],
'iron':['23333210','23332210','23332210','23332210','23332210','23332210','23332210','23332210','23332210','23332210','23332210','23332210','23332210','23332210','22222110','11111000'],
'copper':['34444321','33333221','23322221','33222221','34433321','33333221','23322221','33222221','34433321','33333221','23322221','33222221','34433321','33333221','32222211','21111000'],
'wrap':['33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221'],
'ivory':['34444321','34433321','34333321','33333321','33333321','33333321','33333221','33333221','33333221','33333221','33333221','33333221','33333321','33333221','32222211','21111100'],
'red':['34444321','34433321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','32222211','21111100'],
'blue':['34444321','34433321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','34333321','32222211','21111100'],
}
KEY=list(P)
def atlas():
 im=Image.new('RGB',(64,64),'#263643')
 for j,p in enumerate(KEY):
  for face in range(2):
   k=j*2+face;x=k%4*16;y=k//4*16
   for i,row in enumerate(T[p]):
    if face:row=row[::-1]
    for a,v in enumerate(row[0]*4+row+row[-1]*4):im.putpixel((x+a,y+i),tuple(bytes.fromhex(P[p][int(v)])))
 return im
def uv(p,s,h):
 i=KEY.index(p)*2+(s in ('south','west'));x=i%4*16;y=i//4*16
 if s in ('up','down'):return[x+4.25,y+2.25,x+11.75,y+13.75]
 if h and s in ('north','south'):return[x+.25,y+4.25,x+15.75,y+11.75]
 return[x+4.25,y+.25,x+11.75,y+15.75]
def uid(n):return str(uuid5(NAMESPACE_URL,NS+'/'+n))
def authored():
 a=[]
 def box(name,g,mat,x,y,z,w,l,d,ang=0,h=False):
  a.append(dict(name=name,group=g,material=mat,**{'from':vec(x-w/2,y-l/2,z-d/2),'to':vec(x+w/2,y+l/2,z+d/2)},origin=vec(x,y,z),angle=ang,horizontal=h))
 box('Steel focus stem','wand','iron',8,5.30,8,1.20,9.50,1.12)
 box('Insulating slate sleeve','wand','wrap',8,3.90,8,1.52,4.70,1.47)
 for i,y in enumerate((2.12,2.86,3.60,4.34,5.08,5.82)):
  box(f'Woven pressure band {i}','wand','wrap',8,y,8,1.68,.19,1.61)
 box('Copper foot collar','wand','copper',8,1.41,8,1.76,.52,1.68)
 box('Steel rounded foot','wand','steel',8,.91,8,1.54,.62,1.49)
 box('Ivory isolation ferrule','wand','ivory',8,6.54,8,1.75,.50,1.68)
 box('Dark coil former','induction housing','iron',8,8.12,8,1.82,2.56,1.64)
 for i,y in enumerate((7.18,7.64,8.10,8.57,9.03)):
  box(f'Copper induction winding {i}','induction housing','copper',8,y,8,2.03,.23,1.91)
 box('Ceramic coil cap','induction housing','ivory',8,9.52,8,2.13,.45,1.98)
 box('Broad machined yoke','fork','steel',8,10.20,8,3.46,.83,1.67,h=True)
 # Twin symmetric crescent pole carriers: flare, rise, curl inward slightly.
 # The negative space between tips is real and deliberately broad.
 for s,col in ((-1,'blue'),(1,'red')):
  g=col+' pole'; segs=[(45,2.24,1.48,1.36),(22.5,2.50,1.38,1.27),(-22.5,2.55,1.51,1.48),(-45,1.60,1.66,1.64)]
  x,y=8+s*1.43,10.22
  for i,(theta,length,w,d) in enumerate(segs):
   th=math.radians(theta);dx=s*math.sin(th)*length;dy=math.cos(th)*length;cx,cy=x+dx/2,y+dy/2;angle=-s*theta;horizontal=abs(angle)>45
   if horizontal:
    angle+=90 if angle<0 else -90
   box(f'{col} curved pole core {i}',g,'steel' if i<2 else col,cx,cy,8,length+.16 if horizontal else w,w if horizontal else length+.16,d,angle,horizontal)
   # Material accents on the outside front/rear pole faces; each projects from core.
   if i<2:
    for side in (-1,1):box(f'{col} front/rear laminated rail {i} {side}',g,'iron',cx,cy,8+side*(d/2-.025),length*.76 if horizontal else w*.65,w*.65 if horizontal else length*.76,.24,angle,horizontal)
   if i==2:
    box(f'{col} porcelain separator band',g,'ivory',x+dx*.14,y+dy*.14,8,w*1.1,.47,d+.14,angle)
   if i==3:
    box(f'{col} contrasting terminal shoe',g,col,x+dx*.85,y+dy*.85,8,w*1.04,.61,d+.10,angle)
   x+=dx;y+=dy
 # Bearing screw heads, deliberately broad and visible, no duplicated plane.
 for z in (7.04,8.96):
  box('Yoke central copper bearing '+str(z),'fork','copper',8,10.22,z,1.12,.70,.38)
  box('Yoke inset dark screw '+str(z),'fork','iron',8,10.22,z+(-.20 if z<8 else .20),.41,.40,.15)
 return a
def display(a):
 return {'gui':m.centered(a,(8,15,-23),.69),'fixed':m.centered(a,(0,180,0),.74),'ground':dict(rotation=[0,0,75],translation=[0,2,0],scale=[.56]*3),
 'thirdperson_righthand':m.pose(GRIP,(0,-90,50),.84,(0,0,0)),'thirdperson_lefthand':m.pose(GRIP,(0,-90,50),.84,(0,0,0),True),
 'firstperson_righthand':m.pose(GRIP,(0,-90,25),.75,(1.13,3.2,1.13)),'firstperson_lefthand':m.pose(GRIP,(0,-90,25),.75,(-1.13,3.2,1.13),True)}
def build(out):
 out.mkdir(parents=True,exist_ok=False);tex=out/'atlas.png';atlas().save(tex);a=authored();poses=display(a);native=[];editable=[];groups={}
 for p in a:
  n=p['name'];mat=p['material'];g=p['group'];u=uid(n);groups.setdefault(g,[]).append(u);ang=p['angle'];o=p['origin']
  j={'from':p['from'],'to':p['to'],'faces':{s:{'texture':'#atlas','uv':[q(v/4) for v in uv(mat,s,p['horizontal'])]}for s in SIDES}}
  if ang:j['rotation']=dict(origin=o,axis='z',angle=ang,rescale=False)
  native.append(j);editable.append({'name':n,'type':'cube','uuid':u,'from':p['from'],'to':p['to'],'origin':o,'rotation':[0,0,ang],'box_uv':False,'faces':{s:{'uv':uv(mat,s,p['horizontal']),'texture':0}for s in SIDES}})
 model={'credit':'F047 Bipolar Fork canonical identity, independent visual candidate','textures':{'atlas':NS+':item/bipolar_fork_atlas'},'elements':native,'display':poses}
 bb={'name':'Bipolar Fork — V3 review OFF','meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'display':poses,'elements':editable,'outliner':[{'name':g,'uuid':uid('group/'+g),'origin':[8,8,8],'children':u,'export':True,'visibility':True}for g,u in groups.items()],'textures':[{'id':'0','uuid':uid('atlas'),'name':'atlas.png','width':64,'height':64,'uv_width':64,'uv_height':64,'namespace':NS,'folder':'item','internal':True,'mode':'bitmap','source':'data:image/png;base64,'+b64encode(tex.read_bytes()).decode()}]}
 (out/'model.json').write_text(json.dumps(model,separators=(',',':'))+'\n');(out/'Bipolar-Fork-V3-OFF.bbmodel').write_text(json.dumps(bb,separators=(',',':'))+'\n');(out/'geometry.json').write_text(json.dumps(dict(grip=GRIP,parts=a,mounted=False,selectorAssigned=False),indent=2)+'\n');print(len(a),'authored cubes')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();build(a.out)
