"""F004 canonical Windfeather Bow, independent art only: warm aerodynamic recurve
with two hand-shaped braced/drawn geometry studies; no selected carrier or action."""
from argparse import ArgumentParser
from base64 import b64encode
from pathlib import Path
from PIL import Image
from uuid import uuid5,NAMESPACE_URL
import math,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'nightwatch-longbow-identity-v3'))
from build import matrix,q,vec,SIDES
NS='origins_windfeather_v3_review';GRIP=(5.15,8.,8.)
PALS={
 'wood':('49382d','765035','a57648','c69c65','e3bf87'),
 'side':('49392e','664a36','836044','a78258','c09d6c'),
 'feather':('665038','98764c','c8a66d','ebd3a0','fff1cb'),
 'vane':('594638','806044','a98354','d6b984','f1dfb3'),
 'horn':('354a4a','4e6b68','72938b','a0b4a6','cbd4b1'),
 'bronze':('5c4532','8d693d','b79153','d8bb78','f2dca2'),
 'hide':('3d3030','61473b','84604b','aa7e5a','d2a779'),
 'string':('435453','667e78','a0b6a8','cedccd','eaf0e3'),
}
# Original 8x16 panels, one per meaningful face/material. Long-side grain and
# layered feather edges are explicitly drawn, not sampled from external assets.
TILES=[
('wood',['23333210','23332210','22332210','23332210','23323210','23332210','22332210','23332210','23323210','23332210','22332210','23332210','23323210','23332210','23332210','22221110']),
('wood',['12333320','12333220','12323320','12333320','12323320','12333320','12323320','12333320','12333220','12333320','12323320','12333320','12323320','12333320','12333220','11122210']),
('side',['12223310','12223310','12232310','12223310','12223310','12232310','12223310','12223310','12232310','12223310','12223310','12232310','12223310','12223310','12223310','11122210']),
('side',['12333321','12322221','12323321','12322321','12322221','12333321','12322221','12222210','12333321','12322221','12323321','12322321','12322221','12333321','12322221','12222210']),
('feather',['44433210','34443210','34443210','33443210','33433210','23443210','23433210','22343210','23443210','33443210','33433210','23443210','23433210','22343210','23333210','22222110']),
('feather',['12334440','12334440','12344340','12344330','12334330','12344320','12334320','12334220','12344320','12344330','12334330','12344320','12334320','12334220','12334320','11222210']),
('vane',['22333210','33444321','34444321','34443321','33443321','23444321','23433321','23443321','33443321','33433321','23443321','23433321','23333321','22332221','22222211','11111000']),
('vane',['12334431','12344431','12344331','12334331','12344321','12334321','12344321','12334321','12344331','12334331','12344321','12334321','12344321','12333321','11222211','11111000']),
('horn',['23333210','23332210','23432210','23332210','23333210','23332210','23432210','23332210','23333210','23332210','23432210','23332210','23333210','23332210','23332210','11122210']),
('horn',['12223310','12223310','12222310','12223310','12222310','12223310','12222310','12223310','12222310','12223310','12222310','12223310','12222310','12223310','12223310','11122210']),
('bronze',['34444321','34433321','34333321','33333221','33222221','33222221','34333221','33333221','33222221','33222221','34333221','33333221','33222221','32222211','32222110','21111000']),
('bronze',['23333210','23332210','23332210','23322210','23322210','23332210','23322210','23322210','23332210','23322210','23322210','23332210','23322210','23322210','22221110','11110000']),
('hide',['33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221']),
('hide',['22222321','22222221','11111110','22222321','22222321','22222221','11111110','22222321','22222321','22222221','11111110','22222321','22222321','22222221','11111110','11111110']),
('string',['22333221']*16),
('wood',['23333210','23443210','23343210','23333210','23323210','23333210','23323210','23333210','23443210','23343210','23333210','23323210','23333210','23323210','23333210','22221110']),
]
MAT={'wood':(0,1,2,3),'feather':(4,5,6,6),'vane':(6,7,7,6),'horn':(8,8,9,9),'bronze':(10,10,11,11),'hide':(12,12,13,13),'string':(14,14,14,14),'tip':(15,15,2,3)}
def atlas():
 im=Image.new('RGB',(64,64),'#49382d')
 for i,(pal,rows)in enumerate(TILES):
  x=i%4*16;y=i//4*16
  for j,row in enumerate(rows):
   assert len(row)==8
   row=row[0]*4+row+row[-1]*4
   for k,val in enumerate(row):im.putpixel((x+k,y+j),tuple(bytes.fromhex(PALS[pal][int(val)])))
 return im
def face_uv(mat,side):
 a,b,c,d=MAT[mat];n=a if side=='north'else b if side=='south'else c if side in ('west','east')else d
 x=n%4*16;y=n//4*16
 return [x+4.25,y+4.25,x+11.75,y+11.75]if side in ('up','down')else[x+4.25,y+.25,x+11.75,y+15.75]
def uid(label):return str(uuid5(NAMESPACE_URL,NS+'/'+label))
IDLE=((0,1.30,1.84,1.45),(-22.5,2.65,1.65,1.32),(-45,3.30,1.36,1.20),(-45,2.25,1.05,1.02),(-22.5,1.25,.79,.86),(22.5,1.15,.60,.74))
DRAW=((0,1.30,1.84,1.45),(-45,2.65,1.65,1.32),(-45,3.30,1.36,1.20),(-45,2.25,1.05,1.02),(-22.5,1.25,.79,.86),(22.5,1.15,.60,.74))
def authored(state):
 parts=[]
 def cube(n,g,m,center,w,l,d,ang=0):
  x,y,z=center;parts.append(dict(name=n,group=g,material=m,**{'from':vec(x-w/2,y-l/2,z-d/2),'to':vec(x+w/2,y+l/2,z+d/2)},origin=vec(x,y,z),angle=ang))
 cube('Seasoned walnut central riser','riser','wood',GRIP,1.76,4.12,1.62)
 cube('Saddle leather quiet grip','riser','hide',GRIP,1.94,2.72,1.84)
 for i,y in enumerate((6.88,7.61,8.39,9.12)):cube('Thin woven grip ridge '+str(i),'riser','hide',(5.15,y,8),2.01,.15,1.92)
 for sign,label in ((1,'upper'),(-1,'lower')):
  cube(label+' brass cuff','riser','bronze',(5.15,8+sign*1.65,8),2.04,.34,1.94)
  x,y=5.15,8+sign*1.91
  chain=IDLE if state=='idle'else DRAW
  for j,(angle,length,w,d) in enumerate(chain):
   a=angle*sign;dx=-math.sin(math.radians(a))*length*sign;dy=math.cos(math.radians(a))*length*sign
   cx,cy=x+dx/2,y+dy/2
   cube(f'{label} tapered walnut core {j+1}','bow cores','wood',(cx,cy,8),w,length+.20,d,a)
   # Blue-green horn reinforcement along convex belly; thin visible edge, not
   # arbitrary particle decoration.
   if j in (1,2,3,4):
    cube(f'{label} inner horn edge {j}','horn reinforcement','horn',(cx+w*.34,cy,8),w*.41,length*.89,d+.080,a)
   if j in (1,2,3):
    for side,zsign in (('front',-1),('rear',1)):
     # Main feather laminate flush with the beam plus swept overlapping
     # outer vanes. Every vane follows a hand-chosen angle and occupies
     # the outside of the braced shooting plane.
     z=8+zsign*(d/2-.057)
     cube(f'{label} {side} primary feather {j}','feather laminates','feather',(cx-w*.16,cy,z),w*.86,length*.94,.25,a)
     wider=(j<=2 and sign==1)or j==2
     if wider:
      swept=max(-45,min(45,a-22.5*sign))
      cube(f'{label} {side} swept primary vane {j}','feather wings','vane',(cx-w*.37,cy+.09*sign,z+zsign*.065),w*.52,length*.87,.22,swept)
      # Tapered tip follows the beam's distal tangent, rather than building a
      # blunt geometric block on the side of the limb.
      vx=-math.sin(math.radians(swept))*length*.24*sign;vy=math.cos(math.radians(swept))*length*.24*sign
      cube(f'{label} {side} tapered feather tip {j}','feather wings','feather',(cx-w*.65+vx,cy+vy,z+zsign*.071),w*.31,length*.51,.18,swept)
      if sign==1 and j==2:
       # Second slender flight-feather strip extends along the convex edge;
       # broad root overlaps the laminated panel, fine distal tip creates a
       # distinctive swept split rather than a bulky external cube.
       cube(f'{label} {side} trailing split vane','feather wings','vane',(cx-w*.75,cy+.20*sign,z+zsign*.11),w*.30,length*.58,.19,a+22.5*sign)
      # A narrow darker feather-root bar avoids a featureless white slab.
      cube(f'{label} {side} barred vane root {j}','feather wings','tip',(cx-w*.31,cy-.18*sign,z+zsign*.16),w*.35,.17,.14,swept)
   if j==0:
    cube(f'{label} riser neck support','riser','bronze',(cx,cy,8),w+.12,.29,d+.18,a)
   x+=dx;y+=dy
  cube(label+' cream bone recurved tip','nocks','feather',(x,y,8),.82,.64,.95,0)
  cube(label+' small brass nock edge','nocks','bronze',(x,y,8),.40,.66,.98,0)
  if sign==1:upper=(x,y)
  else:lower=(x,y)
 assert abs(upper[0]-lower[0])<1e-8 and abs(upper[1]+lower[1]-16)<1e-8
 if state=='idle':
  cube('Continuous braced linen cord','string','string',(upper[0],8,8),.13,upper[1]-lower[1]+.10,.13);pull=None
 else:
  dy=upper[1]-8;x=upper[0]+dy*math.tan(math.radians(22.5));pull=(x,8.,8.)
  length=dy/math.cos(math.radians(22.5))
  for sign,label,nock in ((1,'upper',upper),(-1,'lower',lower)):
   cube(label+' taut full draw cord','string','string',((nock[0]+x)/2,(nock[1]+8)/2,8),.13,length+.12,.13 if sign==1 else .15,22.5*sign)
  cube('Exact drawn nocking point','string','hide',pull,.20,.24,.20)
 return parts,upper,lower,pull
def pose(rotation,scale,target,left=False):
 R=matrix((rotation[0],-rotation[1],-rotation[2])if left else rotation);a=[(v-8)*scale for v in GRIP];b=[target[i]-sum(R[i][j]*a[j]for j in range(3))for i in range(3)]
 if left:b[0]=-b[0]
 return dict(rotation=list(rotation),translation=vec(*b),scale=[scale]*3)
def corners(p):
 x,X=p['from'][0],p['to'][0];y,Y=p['from'][1],p['to'][1];z,Z=p['from'][2],p['to'][2];ox,oy,_=p['origin'];a=math.radians(p['angle']);c,s=math.cos(a),math.sin(a)
 return [(ox+(u-ox)*c-(v-oy)*s,oy+(u-ox)*s+(v-oy)*c,k)for u,v,k in ((u,v,k)for u in (x,X)for v in (y,Y)for k in (z,Z))]
def center_pose(parts,rotation,scale):
 R=matrix(rotation);pts=[]
 for p in parts:
  for pt in corners(p):
   v=[(x-8)*scale for x in pt];pts.append([sum(R[i][j]*v[j]for j in range(3))for i in range(3)])
 target=[-(min(x[i]for x in pts)+max(x[i]for x in pts))/2 for i in range(3)]
 return dict(rotation=list(rotation),translation=vec(*target),scale=[scale]*3)
def display(parts,state):
 return {'gui':center_pose(parts,(0,0,-38),.58 if state=='idle'else .52),'fixed':center_pose(parts,(0,180,0),.60 if state=='idle'else .54),'ground':dict(rotation=[0,0,90],translation=[0,2,0],scale=[.47]*3),
 'thirdperson_righthand':pose((-80,260,-9),.78,(0,0,0)),'thirdperson_lefthand':pose((-80,260,-9),.78,(0,0,0),True),
 'firstperson_righthand':pose((0,-90,10),.74,(1.13,3.2,1.13)),'firstperson_lefthand':pose((0,-90,10),.74,(-1.13,3.2,1.13),True)}
PIX={'d':'#4b392d','s':'#765337','m':'#a67748','h':'#d6b67b','w':'#ffeec1','g':'#987247','G':'#e0bb6d','l':'#765140','b':'#74958b','c':'#bccfc3'}
# Manually authored compact feather bow icon, original 16 and independent 32px study.
def icon_grid(size,limb,string):
 im=Image.new('RGBA',(size,size))
 for y,x,pattern in limb:
  for i,k in enumerate(pattern):im.putpixel((x+i,y),(*bytes.fromhex(PIX[k][1:]),255))
 for y,x,count in string:
  for i in range(count):
   if not im.getpixel((x+i,y))[3]:im.putpixel((x+i,y),(*bytes.fromhex(PIX['c'][1:]),255))
 return im
ICON16=([(2, 12, 'dGd'), (3, 10, 'dwhhd'), (4, 8, 'dwwhbd'), (5, 6, 'dwwhhbd'), (6, 5, 'dwhhbd'), (7, 4, 'dGhld'), (8, 4, 'dlld'), (9, 3, 'dlld'), (10, 3, 'dwhbd'), (11, 3, 'dwhd'), (12, 4, 'dwhd'), (13, 4, 'dGhd'), (14, 5, 'dGd')], [(2, 13, 1), (3, 12, 1), (4, 12, 1), (5, 11, 1), (6, 10, 1), (7, 10, 1), (8, 9, 1), (9, 8, 1), (10, 8, 1), (11, 7, 1), (12, 6, 1), (13, 6, 1), (14, 6, 1)])
ICON32=([(2,25,'ddd'),(3,23,'ddGwhd'),(4,21,'ddwwwhhd'),(5,19,'ddwwwhhmd'),(6,17,'ddwwwhhmd'),(7,15,'ddwwwhhmd'),(8,13,'ddwwwhhmd'),(9,11,'ddwwwhhmbd'),(10,10,'dwwhhmbbd'),(11,9,'dwhhhmbbd'),(12,8,'dwhhmbbd'),(13,7,'dGgGmbd'),(14,6,'dGgGlld'),(15,6,'dlllld'),(16,5,'dlllld'),(17,5,'dlllld'),(18,5,'dGgldd'),(19,4,'dGgld'),(20,4,'dwhmbd'),(21,4,'dwwhmbd'),(22,4,'dwwhhmd'),(23,4,'dwwhhmd'),(24,5,'dwwhmd'),(25,5,'dwwhmd'),(26,6,'dwhGd'),(27,6,'dGgdd'),(28,7,'dGd'),(29,8,'dd')],[(3,26,1),(4,25,1),(5,25,2),(6,24,1),(7,23,2),(8,23,1),(9,22,2),(10,21,2),(11,20,2),(12,20,1),(13,19,2),(14,18,2),(15,17,2),(16,17,1),(17,16,2),(18,15,2),(19,14,2),(20,14,1),(21,13,2),(22,12,2),(23,11,2),(24,11,1),(25,10,2),(26,9,2),(27,9,1),(28,8,1),(29,8,1)])
def build(out):
 out.mkdir(parents=True,exist_ok=False);tex=out/'atlas.png';atlas().save(tex)
 for state in ('idle','draw'):
  parts,top,bottom,pull=authored(state);poses=display(parts,state);native=[];editable=[];groups={}
  for p in parts:
   n=p['name'];g=p['group'];m=p['material'];u=uid(state+'/'+n);groups.setdefault(g,[]).append(u)
   a,b,o,angle=p['from'],p['to'],p['origin'],p['angle']
   j={'from':a,'to':b,'faces':{s:{'texture':'#atlas','uv':[q(v/4)for v in face_uv(m,s)]}for s in SIDES}}
   if angle:j['rotation']={'origin':o,'axis':'z','angle':angle,'rescale':False}
   native.append(j);editable.append({'name':n,'type':'cube','uuid':u,'from':a,'to':b,'origin':o,'rotation':[0,0,angle],'box_uv':False,'faces':{s:{'uv':face_uv(m,s),'texture':0}for s in SIDES}})
  model={'credit':'Canonical F004 Windfeather Bow art candidate only','textures':{'atlas':NS+':item/windfeather_atlas'},'elements':native,'display':poses}
  bb={'name':'Windfeather Bow — '+state+' candidate OFF','meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'display':poses,'elements':editable,'outliner':[{'name':g,'uuid':uid(state+'/group/'+g),'origin':[8,8,8],'children':u,'export':True,'visibility':True}for g,u in groups.items()],'textures':[{'id':'0','uuid':uid(state+'/atlas'),'name':'atlas.png','width':64,'height':64,'uv_width':64,'uv_height':64,'namespace':NS,'folder':'item','internal':True,'mode':'bitmap','source':'data:image/png;base64,'+b64encode(tex.read_bytes()).decode()}]}
  (out/f'{state}.json').write_text(json.dumps(model,separators=(',',':'))+'\n');(out/f'Windfeather-{state}-OFF.bbmodel').write_text(json.dumps(bb,separators=(',',':'))+'\n')
  (out/f'{state}-geometry.json').write_text(json.dumps(dict(state=state,parts=parts,grip=GRIP,nockUpper=top,nockLower=bottom,nockingPoint=pull,mounted=False,selectors=False),sort_keys=True,indent=2)+'\n')
  print(state,len(parts),'original cuboids')
 for size,rows in ((16,ICON16),(32,ICON32)):icon_grid(size,*rows).save(out/f'inventory-{size}.png')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();build(a.out)
