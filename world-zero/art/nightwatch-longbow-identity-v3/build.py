"""Original F013 archival Nightwatch Longbow presentation study. No carrier, approved
name, draw mechanics, selector or resource mounting. Hand-selected limb geometry and pixels."""
from pathlib import Path
from PIL import Image,ImageDraw
from hashlib import sha256
from uuid import uuid5,NAMESPACE_URL
from argparse import ArgumentParser
import math,json,base64
SIDES=('north','east','south','west','up','down')
NAMESPACE='origins_nightwatch_v3_review';TITLE='Nightwatch Longbow — archival HOLD'
PALETTES={
 'wood':('25243b','3b3751','5c526e','8b7c95','b3a4ad'),
 'side':('252635','343646','464954','636775','8d9296'),
 'feather':('373743','6c687b','a4a5b0','c9c5bb','e5ddc8'),
 'brass':('513a32','8a613b','b9894e','dbb96b','f4de9b'),
 'grip':('342a34','523d42','76554d','a3735a','c29978'),
 'string':('4a5361','737c86','aab5b7','d4dcd6','ebf1e7'),
 'amber':('583f36','956b42','d6a54e','f0ce78','fff0ac'),
}
# The atlas uses individually hand-keyed 8x16 source panels. Pixel clusters in the
# long direction preserve grain, stepped feather laminations and wrap spacing.
PANELS=[
('wood', ['23332210','23332210','23323210','23322210','23223210','23322210','23332210','23232210','23332210','23322210','23323210','23332210','23232210','23322210','23332210','22221110']),
('wood', ['12233320','12233320','12232320','12233320','12223320','12232320','12233320','12223320','12233320','12232320','12233320','12223320','12232320','12233320','12233320','11122210']),
('side', ['12223310','12223310','12222310','12223310','12222310','12223310','12222310','12223310','12223310','12222310','12223310','12222310','12223310','12222310','12223310','11122210']),
('side', ['12222210','12333321','12322221','12323321','12322321','12322221','12333321','12222210','12222210','12333321','12322221','12323321','12322321','12322221','12333321','12222210']),
('feather', ['34433210','34443210','33443210','33433210','23443210','23433210','22343210','23443210','33443210','33433210','23443210','23433210','22343210','23443210','33433210','22322110']),
('feather', ['12334430','12344430','12344330','12334320','12344320','12334320','12334220','12344320','12344330','12334330','12344320','12334320','12334220','12344320','12334320','11223210']),
('feather', ['11233310','12333321','12323321','12333321','12323321','12333321','12323321','12333321','12323321','12333321','12323321','12333321','12323321','12333321','12323321','11122210']),
('brass', ['34444321','34433321','34333321','33333221','33222221','33222221','34333221','33333221','33222221','33222221','34333221','33333221','33222221','32222211','32222110','21111000']),
('brass', ['23333210','23332210','23332210','23322210','23322210','23332210','23322210','23322210','23332210','23322210','23322210','23332210','23322210','23322210','22221110','11110000']),
('grip', ['33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221']),
('grip', ['22222321','22222221','11111110','22222321','22222321','22222221','11111110','22222321','22222321','22222221','11111110','22222321','22222321','22222221','11111110','11111110']),
('grip', ['22222221','23333221','23322221','23222221','23233321','23222221','23333221','22222221','22222221','23333221','23322221','23222221','23233321','23222221','23333221','22222221']),
('string', ['22333221']*16),
('amber', ['12333210','23444321','23444321','23433321','23333321','23333221','23222221','23222221','23433321','23333321','23333221','23222221','23222221','23333221','22222210','11111100']),
('wood', ['12222210','12222210','12222210','12222210','12222210','12222210','12222210','12222210','12222210','12222210','12222210','12222210','12222210','12222210','12222210','11111100']),
('side', ['12222210']*16),
]
def atlas():
 im=Image.new('RGB',(64,64),'#252635')
 for i,(palette,rows) in enumerate(PANELS):
  x=(i%4)*16;y=(i//4)*16;colors=PALETTES[palette]
  for j,line in enumerate(rows):
   assert len(line)==8
   # Fill each 16px tile with narrow edge margins extending endpoint colors.
   physical=line[0]*4+line+line[-1]*4
   for k,p in enumerate(physical):im.putpixel((x+k,y+j),tuple(bytes.fromhex(colors[int(p)])))
 return im
MAT={'wood':(0,1,2,3),'feather':(4,5,6,6),'brass':(7,7,8,8),'grip':(9,9,10,11),'string':(12,12,12,12),'amber':(13,13,13,13),'iris':(14,14,14,14)}
def uv(material,side):
 a,b,c,d=MAT[material];tile=a if side=='north' else b if side=='south' else c if side in ('east','west') else d
 x=16*(tile%4);y=16*(tile//4)
 if side in ('up','down'):return [x+4.25,y+4.25,x+11.75,y+11.75]
 return [x+4.25,y+.25,x+11.75,y+15.75]
def q(x):return round(x,6)
def vec(*p):return [q(x) for x in p]
def uid(s):return str(uuid5(NAMESPACE_URL,'origins-nightwatch-v3/'+s))
# Upper and lower limb centreline segments. Hand-chosen lengths/angles/thicknesses
# model a slender, tapered reflex tip rather than v2's thick generic crescent.
LIMBS=((0,1.60,1.92,1.52),(-22.5,3.10,1.70,1.36),(-22.5,3.15,1.42,1.24),(-45,2.85,1.16,1.06),(-45,2.15,.94,.91),(-22.5,1.60,.74,.80),(22.5,1.35,.60,.76))
GRIP=(4.75,8.,8.)
def authored():
 parts=[]
 def cube(name,group,mat,center,width,length,depth,angle=0):
  x,y,z=center;a=vec(x-width/2,y-length/2,z-depth/2);b=vec(x+width/2,y+length/2,z+depth/2)
  parts.append(dict(name=name,group=group,material=mat,**{'from':a,'to':b},origin=vec(x,y,z),angle=angle))
 cube('dark laminated riser','riser','wood',GRIP,1.72,4.92,1.66)
 cube('oval leather hand wrap','grip','grip',GRIP,1.90,3.20,1.88)
 for i,y in enumerate((6.72,7.56,8.40,9.24)):cube('raised quiet-wrapped binding '+str(i),'grip','grip',(4.75,y,8),1.96,.17,1.97)
 for sign,label in ((1,'upper'),(-1,'lower')):
  cube(label+' brass ferrule','riser','brass',(4.75,8+sign*2.08,8),2.02,.40,2.00)
  x,y=4.75,8+sign*2.27
  for j,(angle,length,width,depth) in enumerate(LIMBS):
   effective=angle*sign
   dx=-math.sin(math.radians(effective))*length*sign;dy=math.cos(math.radians(effective))*length*sign
   cx,cy=x+dx/2,y+dy/2
   cube(f'{label} core {j+1}','laminated limbs','wood',(cx,cy,8),width,length+.22,depth,effective)
   # Discrete layered feather bars in the root/middle only; tip remains natural wood.
   if j in (1,2,3,4):
    l=length*(.78 if j<4 else .63);w=width*(.55 if j<4 else .44)
    for front,zsign in (('face',-1),('reverse',1)):
     z=8+zsign*(depth/2-.035)
     cube(f'{label} {front} pale quill lamina {j}','feather laminations','feather',(cx+.08,cy,z),w,l,.20,effective)
    if j in (1,2):
     # Outside chamfered feather vane, layered into the face; inner shot channel remains open.
     for zsign,side in ((-1,'front'),(1,'rear')):
      cube(f'{label} {side} swept feather vane {j}','feather laminations','feather',(cx-width*.40,cy+.04*sign,8+zsign*(depth/2-.025)),width*.37,l*.66,.20,effective+22.5*sign)
     # One narrow dark feather-vane groove beside the pale lamina, not a giant add-on.
     cube(f'{label} feather-side ridge {j}','feather laminations','wood',(cx-width*.26,cy+.15*sign,8-depth/2),width*.20,l*.59,.16,effective)
   if j in (0,5):
    cube(f'{label} neck binding {j}','riser','brass',(cx,cy,8),width+.14,.32,depth+.20,effective)
   x+=dx;y+=dy
  cube(label+' capped recurved tip','nocks','brass',(x,y,8),.69,.72,.88,0)
  cube(label+' centered string groove','nocks','iris',(x,y,8),.20,.58,.92,0)
  if sign==1:upper=(x,y)
  else:lower=(x,y)
 # Symmetric slender string through the two actual nock centres; one continuous cord.
 assert abs(upper[0]-lower[0])<1e-8
 cube('single braced quiet-sinew string','string','string',(upper[0],(upper[1]+lower[1])/2,8),.115,upper[1]-lower[1]+.10,.115)
 # Small owl-brow clasp above the grip; warm amber eyes are recessed against a dark
 # centre, not a huge ornamental face or shot-blocking appendage.
 for z,face in ((7.11,'front'),(8.89,'reverse')):
  side=-1 if face=='front' else 1
  cube(face+' upper owl-brow base','nightwatch clasp','iris',(4.75,11.22,z),1.95,.99,.28)
  cube(face+' lower gilt rim','nightwatch clasp','brass',(4.75,10.83,z+side*.13),1.88,.20,.17)
  for x,label,tilt in ((4.30,'left',-22.5),(5.20,'right',22.5)):
   cube(face+' '+label+' amber bezel','nightwatch clasp','brass',(x,11.18,z+side*.14),.76,.65,.21)
   cube(face+' '+label+' amber lens','nightwatch clasp','amber',(x,11.18,z+side*.255),.56,.45,.15)
   cube(face+' '+label+' dark inset iris','nightwatch clasp','iris',(x,11.18,z+side*.337),.16,.29,.095)
   cube(face+' '+label+' sloping brow','nightwatch clasp','brass',(x,11.57,z+side*.13),.24,.80,.20,tilt)
  cube(face+' recessed central brow split','nightwatch clasp','wood',(4.75,11.25,z+side*.16),.14,.67,.17)
 return parts,upper,lower

def matrix(rotation):
 x,y,z=map(math.radians,rotation);cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
 X=((1,0,0),(0,cx,-sx),(0,sx,cx));Y=((cy,0,sy),(0,1,0),(-sy,0,cy));Z=((cz,-sz,0),(sz,cz,0),(0,0,1))
 def mul(A,B):return tuple(tuple(sum(A[i][k]*B[k][j]for k in range(3))for j in range(3))for i in range(3))
 return mul(mul(X,Y),Z)
def pose(rotation,scale,target,left=False):
 # Real client mirrors left Y/Z angles and the X translation. Compensate to keep
 # the authored grip point aligned at the same intended hand reference.
 effective=(rotation[0],-rotation[1],-rotation[2])if left else rotation;R=matrix(effective)
 a=[(v-8)*scale for v in GRIP];b=[target[i]-sum(R[i][j]*a[j]for j in range(3))for i in range(3)]
 if left:b[0]=-b[0]
 return dict(rotation=list(rotation),translation=vec(*b),scale=[scale]*3)
DISPLAY={
 'gui':dict(rotation=[0,0,-32],translation=[-.9965,.6466,0],scale=[.44]*3),
 'thirdperson_righthand':pose((-80,260,-10),.72,(0,0,0)),
 'thirdperson_lefthand':pose((-80,260,-10),.72,(0,0,0),True),
 'firstperson_righthand':pose((0,-90,12),.66,(1.13,3.2,1.13)),
 'firstperson_lefthand':pose((0,-90,12),.66,(-1.13,3.2,1.13),True),
 'ground':dict(rotation=[0,0,90],translation=[0,2,0],scale=[.42]*3),
 'fixed':dict(rotation=[0,180,0],translation=[-.13,0,0],scale=[.43]*3),
}
# Independent hand-placed native inventory thumbnails aligned with the braced model.
# The 32px grid adds discrete pale laminae, brass end clips and tiny amber root pins.
PIX={'d':'#292d43','s':'#44485d','m':'#676e84','h':'#a9b2ba','w':'#dbdfd8','g':'#9e7548','G':'#e4bb68','l':'#6c4b46','c':'#a2acae'}
ICON16=[(2, '............dGd.'), (3, '..........ddmhd.'), (4, '........ddmhwsd.'), (5, '......ddmhwsd...'), (6, '.....dmhwssd....'), (7, '....dGgGd.c.....'), (8, '...dllld.c......'), (9, '...dlld.c.......'), (10, '..dmhsd.c.......'), (11, '..dmhsdc........'), (12, '...dmhds........'), (13, '...dmGcd........'), (14, '....dGd.........')]
ICON32=[(2, '..........................ddd...'), (3, '........................ddGgdd..'), (4, '......................ddmhhgdd..'), (5, '....................ddmhhwssd...'), (6, '..................ddmhhwssd.....'), (7, '................ddmhhwssdc......'), (8, '..............ddmhhwssdcc.......'), (9, '.............dmhhwssmdcc........'), (10, '............dmhhwsmd..c.........'), (11, '...........dmhhwsmd..cc.........'), (12, '..........dmhhwsmd..cc..........'), (13, '.........dGgGmsd...cc...........'), (14, '........dGgGlld....c............'), (15, '.......dlllld.....cc............'), (16, '.......dlllld....cc.............'), (17, '......dlllld....cc..............'), (18, '......dllld.....c...............'), (19, '.....dmllsd....cc...............'), (20, '.....dmhwsd...cc................'), (21, '....dmhwsd...cc.................'), (22, '....dmhwsd...c..................'), (23, '....dmhwsd..cc..................'), (24, '....dmmssd.cc...................'), (25, '....dmmssdcc....................'), (26, '.....dmmGdc.....................'), (27, '.....dGgddc.....................'), (28, '......dGdd......................'), (29, '.......dGd......................')]
def icon(size,rows):
 im=Image.new('RGBA',(size,size))
 for y,row in rows:
  assert len(row)==size,(size,y,len(row))
  for x,k in enumerate(row):
   if k!='.':im.putpixel((x,y),(*bytes.fromhex(PIX[k][1:]),255))
 return im
def build(out):
 out.mkdir(parents=True,exist_ok=False);parts,top,bottom=authored();texture=out/'atlas.png';atlas().save(texture)
 native=[];editable=[];groups={}
 for p in parts:
  n=p['name'];g=p['group'];m=p['material'];u=uid(n);groups.setdefault(g,[]).append(u)
  a,b,o,angle=p['from'],p['to'],p['origin'],p['angle']
  native_part={'from':a,'to':b,'faces':{s:{'texture':'#atlas','uv':[q(v/4)for v in uv(m,s)]}for s in SIDES}}
  if angle:native_part['rotation']={'origin':o,'axis':'z','angle':angle,'rescale':False}
  native.append(native_part);editable.append({'name':n,'type':'cube','uuid':u,'from':a,'to':b,'origin':o,'rotation':[0,0,angle],'box_uv':False,'faces':{s:{'uv':uv(m,s),'texture':0}for s in SIDES}})
 j={'credit':'F013 archival alternate, no title/selector authority','textures':{'atlas':NAMESPACE+':item/nightwatch_atlas'},'elements':native,'display':DISPLAY}
 bb={'name':TITLE,'meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'display':DISPLAY,'elements':editable,'outliner':[{'name':g,'uuid':uid('group/'+g),'origin':[8,8,8],'children':u,'export':True,'visibility':True}for g,u in groups.items()],'textures':[{'id':'0','uuid':uid('atlas'),'name':'atlas.png','width':64,'height':64,'uv_width':64,'uv_height':64,'namespace':NAMESPACE,'folder':'item','internal':True,'mode':'bitmap','source':'data:image/png;base64,'+base64.b64encode(texture.read_bytes()).decode()}]}
 (out/'model.json').write_text(json.dumps(j,separators=(',',':'))+'\n');(out/'Nightwatch-Longbow-OFF.bbmodel').write_text(json.dumps(bb,separators=(',',':'))+'\n')
 for size,rows in ((16,ICON16),(32,ICON32)):icon(size,rows).save(out/f'inventory-{size}.png')
 (out/'Geometry.json').write_text(json.dumps(dict(schema='origins/nightwatch-v3-authored-geometry/1',parts=parts,grip=GRIP,nockUpper=top,nockLower=bottom,archivalTitleRatified=False,selectors=False,mounted=False),sort_keys=True,indent=2)+'\n')
 print(len(parts),'connected authored model candidate cubes')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();build(a.out)
