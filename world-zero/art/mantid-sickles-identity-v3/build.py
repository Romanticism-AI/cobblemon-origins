"""Canonical F054 Mantid Sickles independent visual study. Two mirrored single
hand models and one inventory-only pair; no actual dual-hand selector."""
from argparse import ArgumentParser
from base64 import b64encode
from pathlib import Path
from PIL import Image
from uuid import uuid5,NAMESPACE_URL
import math,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'nightwatch-longbow-identity-v3'))
from build import matrix,q,vec,SIDES
NS='origins_mantid_v3_review';GRIP=(8.,4.8,8.)
PALS={
 'blade':('35473f','69877a','a8c3af','d1dcc1','eff3d4'),
 'edge':('526a5e','96afa0','cdddc9','e9f1d7','fcfbe4'),
 'shell':('344738','54734b','749350','9fb36b','c5d298'),
 'ridge':('293f34','466443','769257','a6b877','d3dcb1'),
 'bronze':('534735','856d48','af965e','d2c18a','ecdfb1'),
 'hide':('332d2f','554237','78573f','9c7951','c6a775'),
}
# Independently hand-keyed oriented panels; cold pale bevel, sage blade body,
# segmented carapace ribs and dark saddle wrap.
TILES=[
('blade',['33443321','33443321','33433321','33433321','33443321','33433321','33443321','33433321','33443321','33433321','33443321','33433321','33443321','33433321','33333321','22222211']),
('blade',['12334430','12334430','12334330','12334330','12334430','12334330','12334430','12334330','12334430','12334330','12334430','12334330','12334430','12334330','12333320','11222210']),
('blade',['12233321','12233321','12223321','12233321','12223321','12233321','12223321','12233321','12233321','12223321','12233321','12223321','12233321','12223321','12233321','11122210']),
('blade',['12333321','12322221','12323321','12322321','12322221','12333321','12322221','12222210','12333321','12322221','12323321','12322321','12322221','12333321','12322221','12222210']),
('edge',['34444321','34444321','34444321','34444321','34444321','34444321','34444321','34444321','34444321','34444321','34444321','34444321','34444321','34444321','34444321','22222210']),
('edge',['12344430','12344430','12344430','12344430','12344430','12344430','12344430','12344430','12344430','12344430','12344430','12344430','12344430','12344430','12344430','11122210']),
('shell',['33444321','33443321','33433221','33333221','23333221','23333221','23333221','33444321','33443321','33433221','33333221','23333221','23333221','23333221','22222211','11111000']),
('shell',['12344430','12344330','12334330','12334330','12334320','12334320','12334320','12344430','12344330','12334330','12334330','12334320','12334320','12334320','11222210','11111000']),
('ridge',['23333210','23443210','23333210','23333210','23323210','23333210','23333210','23443210','23333210','23333210','23323210','23333210','23333210','23443210','23333210','22221110']),
('ridge',['12233310','12333321','12323321','12333321','12323321','12333321','12323321','12333321','12323321','12333321','12323321','12333321','12323321','12333321','12323321','11122210']),
('bronze',['34444321','34433321','34333321','33333221','33222221','33222221','34333221','33333221','33222221','33222221','34333221','33333221','33222221','32222211','32222110','21111000']),
('bronze',['23333210','23332210','23332210','23322210','23322210','23332210','23322210','23322210','23332210','23322210','23322210','23332210','23322210','23322210','22221110','11110000']),
('hide',['33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221','33333321','32222221','22111110','33333221']),
('hide',['22222321','22222221','11111110','22222321','22222321','22222221','11111110','22222321','22222321','22222221','11111110','22222321','22222321','22222221','11111110','11111110']),
('edge',['23333210','23443210','23343210','23333210','23323210','23333210','23323210','23333210','23443210','23343210','23333210','23323210','23333210','23323210','23333210','22221110']),
('shell',['12222210']*16),
]
MATS={'blade':(0,1,2,3),'edge':(4,5,14,14),'shell':(6,7,8,15),'ridge':(8,8,9,15),'bronze':(10,10,11,11),'hide':(12,12,13,13)}
def atlas():
 im=Image.new('RGB',(64,64),'#35473f')
 for i,(pal,rows)in enumerate(TILES):
  x=i%4*16;y=i//4*16
  for j,row in enumerate(rows):
   assert len(row)==8
   for k,val in enumerate(row[0]*4+row+row[-1]*4):im.putpixel((x+k,y+j),tuple(bytes.fromhex(PALS[pal][int(val)])))
 return im
def uv(mat,side,horizontal=False):
 a,b,c,d=MATS[mat];n=a if side=='north'else b if side=='south'else c if side in ('east','west')else d;x=n%4*16;y=n//4*16
 # Horizontal segments use full-width narrow stripe, longitudinal grain on
 # vertical elements maps to an 8x16 panel. UV still exact native 0..16.
 if side=='up'or side=='down':return[x+4.25,y+4.25,x+11.75,y+11.75]
 return [x+.25,y+4.25,x+15.75,y+11.75]if horizontal and side in ('north','south')else[x+4.25,y+.25,x+11.75,y+15.75]
def uid(label):return str(uuid5(NAMESPACE_URL,NS+'/'+label))
# Hand-shaped crescent centreline: sweeping blade with real taper and hooked
# inward edge. Beyond -45 degrees change the cuboid's local major axis rather
# than illegal native element rotations.
SEGMENTS=((0,1.80,2.40,.90),(-22.5,2.50,2.20,.80),(-45,2.90,1.85,.71),(-67.5,2.50,1.42,.61),(-90,2.05,1.05,.51),(-112.5,1.65,.77,.42),(-135,1.25,.52,.33),(-157.5,.85,.31,.26))
def authored(sign,shift=0):
 parts=[]
 def box(n,g,m,x,y,z,w,l,d,angle=0,horizontal=False):
  # Mirror visual geometry without assigning a held left/right slot.
  xx=8+sign*(x-8)+shift
  parts.append(dict(name=n,group=g,material=m,**{'from':vec(xx-w/2,y-l/2,z-d/2),'to':vec(xx+w/2,y+l/2,z+d/2)},origin=vec(xx,y,z),angle=angle*sign,horizontal=horizontal))
 def segment(n,g,m,x,y,z,width,length,depth,a):
  # Orientation encodes the same hand-drawn path with legal native rotations.
  if a>=-45:box(n,g,m,x,y,z,width,length,depth,a)
  elif a>=-135:box(n,g,m,x,y,z,length,width,depth,90+a,True)
  else:box(n,g,m,x,y,z,width,length,depth,180+a)
 box('Core grip','handle','bronze',8,4.8,8,1.35,4.80,1.30)
 box('Dark wrapped grip','handle','hide',8,4.70,8,1.62,3.75,1.58)
 for i,y in enumerate((3.17,3.91,4.65,5.39,6.13)):box('Quiet leather ridge '+str(i),'handle','hide',8,y,8,1.71,.17,1.68)
 box('Faceted pommel lower collar','handle','bronze',8,2.40,8,1.63,.48,1.68)
 box('Dark green pommel cap','handle','shell',8,2.02,8,1.48,.52,1.51)
 box('Green blade socket','socket guard','shell',8,7.06,8,2.32,1.02,1.70)
 box('Brass saddle neck','socket guard','bronze',8,6.64,8,2.18,.38,1.84)
 box('Outer hooked carapace guard','socket guard','shell',6.98,6.90,8,1.24,.83,1.35,-22.5)
 box('Inner carapace finger guard','socket guard','shell',9.02,7.02,8,1.17,.85,1.29,22.5)
 for z,label in ((7.16,'front'),(8.84,'rear')):
  box(label+' socket ridge','socket guard','ridge',8,7.25,z,1.80,.70,.24)
  box(label+' tiny bronze pin','socket guard','bronze',8,7.25,z+(-.15 if label=='front'else .15),.41,.40,.19)
 x,y=8,7.38
 for j,(ang,length,w,d)in enumerate(SEGMENTS):
  th=math.radians(ang);dx=-math.sin(th)*length;dy=math.cos(th)*length
  cx,cy=x+dx/2,y+dy/2
  segment(f'Curved blade core {j+1}','blade core','blade',cx,cy,8,w,length+.14,d,ang)
  # Concave bevel on the inside curve. Continuous narrow highlight and
  # dark central steel-green body make the cutting profile legible.
  nx,ny=math.cos(th),math.sin(th);offset=w*.38
  segment(f'Ivory concave bevel {j+1}','cutting bevel','edge',cx+nx*offset,cy+ny*offset,8,w*.28,length+.10,d*.70,ang)
  if j<5:
   offset=-w*.33
   segment(f'Green carapace spine {j+1}','carapace spine','shell',cx+nx*offset,cy+ny*offset,8,w*.40,length*.86,d+.10,ang)
  if j in (0,1,2,3):
   # Overlapping shallow shell ribs on both faces, with protruding ridge at
   # base only. Primarily outside convex edge, not secondary blade teeth.
   for side,zsign in (('front',-1),('rear',1)):
    zz=8+zsign*(d/2-.04)
    segment(f'{side} articulated chitin rib {j+1}','carapace ribs','ridge',cx-nx*w*.28,cy-ny*w*.28,zz,w*.52,length*.72,.22,ang)
    if j in (1,2):
     segment(f'{side} distal chitin fleck {j+1}','carapace ribs','shell',cx-nx*w*.31+dx*.19,cy-ny*w*.31+dy*.19,zz+zsign*.09,w*.31,length*.36,.17,ang)
  x+=dx;y+=dy
 # Fine final tapered chitin point continues the same curved tangent.
 th=math.radians(-157.5);tx=x-math.sin(th)*.25;ty=y+math.cos(th)*.25
 segment('Fine pale curved tip','cutting bevel','edge',tx,ty,8,.17,.64,.18,-157.5)
 x-=math.sin(th)*.51;y+=math.cos(th)*.51
 return parts,(8+shift,4.8,8),(8+sign*(x-8)+shift,y,8)
def corners(p):
 x,X=p['from'][0],p['to'][0];y,Y=p['from'][1],p['to'][1];z,Z=p['from'][2],p['to'][2];ox,oy,_=p['origin'];a=math.radians(p['angle']);c,s=math.cos(a),math.sin(a)
 return [(ox+(u-ox)*c-(v-oy)*s,oy+(u-ox)*s+(v-oy)*c,k)for u in (x,X)for v in (y,Y)for k in (z,Z)]
def centered(parts,rotation,scale):
 R=matrix(rotation);pts=[]
 for p in parts:
  for pt in corners(p):
   v=[(x-8)*scale for x in pt];pts.append([sum(R[i][j]*v[j]for j in range(3))for i in range(3)])
 target=[-(min(x[i]for x in pts)+max(x[i]for x in pts))/2 for i in range(3)]
 return dict(rotation=list(rotation),translation=vec(*target),scale=[scale]*3)
def pose(grip,rotation,scale,target,left=False):
 R=matrix((rotation[0],-rotation[1],-rotation[2])if left else rotation);a=[(v-8)*scale for v in grip];b=[target[i]-sum(R[i][j]*a[j]for j in range(3))for i in range(3)]
 if left:b[0]=-b[0]
 return dict(rotation=list(rotation),translation=vec(*b),scale=[scale]*3)
def display(parts,state,grip):
 if state=='pair':return {'gui':centered(parts,(0,0,0),.58),'fixed':centered(parts,(0,180,0),.56),'ground':dict(rotation=[0,0,0],translation=[0,2,0],scale=[.45]*3)}
 # Stock sword-like use orientation, isolated exact grip alignment; no paired
 # runtime hold assumed.
 return {'gui':centered(parts,(0,0,-28 if state=='right'else 28),.82),'fixed':centered(parts,(0,180,0),.82),'ground':dict(rotation=[0,0,90],translation=[0,2,0],scale=[.58]*3),
 'thirdperson_righthand':pose(grip,(0,-90,50),.84,(0,0,0)),'thirdperson_lefthand':pose(grip,(0,-90,50),.84,(0,0,0),True),
 'firstperson_righthand':pose(grip,(0,-90,25),.75,(1.13,3.2,1.13)),'firstperson_lefthand':pose(grip,(0,-90,25),.75,(-1.13,3.2,1.13),True)}
# Pair icons are independent hand-keyed two mirrored crescent silhouettes. No
# single-hand runtime selection is inferred from this inventory presentation.
PIX={'d':'#344738','s':'#54734b','m':'#749350','h':'#a7bdb0','w':'#e6f0cb','g':'#a78b59','l':'#77563c'}
def pair_icon(size,rows):
 im=Image.new('RGBA',(size,size))
 for y,x,pattern in rows:
  for i,k in enumerate(pattern):
   if k!='.':
    rgba=(*bytes.fromhex(PIX[k][1:]),255);im.putpixel((x+i,y),rgba);im.putpixel((size-1-x-i,y),rgba)
 return im
ICON16=[(2, 2, 'ddd'), (3, 1, 'dwwmd'), (4, 1, 'dwwhmd'), (5, 1, 'dh.dwd'), (6, 1, 'd..dwd'), (7, 4, 'dmd'), (8, 4, 'dgd'), (9, 4, 'dld'), (10, 4, 'dld'), (11, 4, 'dgd'), (12, 4, 'ddd')]
ICON32=[(3, 5, 'ddddd'), (4, 3, 'ddwwwmddd'), (5, 2, 'dwwwwhhmsd'), (6, 2, 'dwwhddwhhmd'), (7, 2, 'dwhd..dwwhmd'), (8, 2, 'dhd...dwwhmd'), (9, 3, 'dd....dwwhmd'), (10, 8, 'dwwhmd'), (11, 9, 'dwwhmd'), (12, 10, 'dwhmd'), (13, 10, 'dmggd'), (14, 10, 'dllld'), (15, 11, 'dlld'), (16, 11, 'dlld'), (17, 12, 'dld'), (18, 12, 'dgd'), (19, 12, 'ddd')]
def build(out):
 out.mkdir(parents=True,exist_ok=False);tex=out/'atlas.png';atlas().save(tex)
 for state in ('left','right','pair'):
  if state=='pair':
   l,lg,lt=authored(-1,-2.15);r,rg,rt=authored(1,2.15)
   # Pair art only, no hand pose or title selector. Names disjoint.
   for label,parts in (('left',l),('right',r)):
    for p in parts:p['name']=label+' '+p['name'];p['group']=label+' '+p['group']
   parts=l+r;grip=(8,4.8,8);tips=[lt,rt]
  else:
   parts,grip,tip=authored(-1 if state=='left'else 1);tips=[tip]
  poses=display(parts,state,grip);native=[];editable=[];groups={}
  for p in parts:
   n=p['name'];m=p['material'];g=p['group'];u=uid(state+'/'+n);groups.setdefault(g,[]).append(u)
   a,b,o,ang=p['from'],p['to'],p['origin'],p['angle'];j={'from':a,'to':b,'faces':{s:{'texture':'#atlas','uv':[q(v/4)for v in uv(m,s,p['horizontal'])]}for s in SIDES}}
   if ang:j['rotation']={'origin':o,'axis':'z','angle':ang,'rescale':False}
   native.append(j);editable.append({'name':n,'type':'cube','uuid':u,'from':a,'to':b,'origin':o,'rotation':[0,0,ang],'box_uv':False,'faces':{s:{'uv':uv(m,s,p['horizontal']),'texture':0}for s in SIDES}})
  model={'credit':'Canonical F054 Mantid Sickles visual candidate, not paired gameplay','textures':{'atlas':NS+':item/mantid_atlas'},'elements':native,'display':poses}
  bb={'name':'Mantid Sickles — '+state+' review OFF','meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'display':poses,'elements':editable,'outliner':[{'name':g,'uuid':uid(state+'/group/'+g),'origin':[8,8,8],'children':u,'export':True,'visibility':True}for g,u in groups.items()],'textures':[{'id':'0','uuid':uid(state+'/atlas'),'name':'atlas.png','width':64,'height':64,'uv_width':64,'uv_height':64,'namespace':NS,'folder':'item','internal':True,'mode':'bitmap','source':'data:image/png;base64,'+b64encode(tex.read_bytes()).decode()}]}
  (out/f'{state}.json').write_text(json.dumps(model,separators=(',',':'))+'\n');(out/f'Mantid-{state}-OFF.bbmodel').write_text(json.dumps(bb,separators=(',',':'))+'\n')
  (out/f'{state}-geometry.json').write_text(json.dumps(dict(state=state,grip=grip,tips=tips,parts=parts,mounted=False,selectorAssigned=False),sort_keys=True,indent=2)+'\n')
  print(state,len(parts),'hand-authored cubes')
 for size,rows in ((16,ICON16),(32,ICON32)):pair_icon(size,rows).save(out/f'inventory-{size}.png')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();build(a.out)
