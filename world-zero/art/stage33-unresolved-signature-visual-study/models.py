"""Recovered editable unallocated model studies; no issued item, selector or slot binding."""
from pathlib import Path
from PIL import Image
from hashlib import sha256
from uuid import uuid5,NAMESPACE_URL
import json,base64
OUT=Path(__file__).parent
SIDES=('north','east','south','west','up','down')
MATS={
 'coral':('74342f b64435 e37437 f6ab50 ffe0a1','23333221 34433322 33323221 33222211 33322221 33223221 32222111 22111100'),
 'edge':('a45e37 e4a14e f5c974 ffe6a3 fff3d0','33344332 34333332 33333222 33322222 33232322 33322222 32222211 22211111'),
 'brass':('54352b 8d5b35 b98942 e4bd69 f8e3aa','33343332 34433322 33333222 33222221 33223221 33222221 32222211 21111100'),
 'leather':('3c2929 654331 8c6044 b98759 deb184','32222221 33233321 22111110 32222221 33233321 22111110 32222221 33233321'),
 'pink':('6a3855 9b567c c97496 e7a3b4 fbd8d3','33444332 34433332 33333322 33333222 33232221 33222221 32222211 21111100'),
 'seam':('64384f 975673 c27593 e9abb7 f9ded1','22222221 23333321 23333321 22222221 22222221 23232221 22222221 21111110'),
 'ribbon':('532f42 803a4e b2505e e48483 f3bcaa','34433332 33333222 33322221 33222221 33322221 33222221 32222211 21111100'),
 'shell':('413127 785530 b17b3a db9e49 f4cf74','34444332 34433332 33333322 33333222 33232221 33222221 32222211 21111100'),
 'inner':('302527 4e362c 7e5533 a8763c d09e60','22222221 22223221 22222221 22122211 22222221 22212211 22111111 11111100'),
 'silk':('263a52 365973 477d99 73adbe b4e2d7','34433221 33443221 23343221 23334321 22334321 22334421 22234421 22233421'),
 'fold':('203549 2e4964 3b6682 518ca6 86b8c6','33322211 33332211 23332211 23333211 22333211 22333311 22233311 22233321'),
 'hem':('493d5c 775979 a080a0 c7a5ba e3c7cf','32222221 23233321 32222221 32323221 32222221 23333321 32222221 21111100'),
 'pearl':('6c6759 a2a18a d1d5bc e8efcf fcf8dd','33444332 34433332 33333322 33333222 33232221 33222221 32222211 21111100')
}
def box(parts,name,a,b,mat,group,rotation=None):
 assert len(a)==len(b)==3 and all(-16<=x<y<=32 for x,y in zip(a,b)),name;parts.append((name,a,b,mat,group,rotation))
def crown():
 p=[];b=lambda n,a,z,m,g:box(p,n,a,z,m,g)
 b('leather wrapped grip',[7.2,0.6,7.2],[8.8,5.1,8.8],'leather','hilt')
 for y in (1.0,2.2,3.4,4.6):b('raised grip knot '+str(y),[7.05,y,7.05],[8.95,y+.22,8.95],'leather','hilt')
 b('gold pommel core',[6.8,0,6.8],[9.2,1.1,9.2],'brass','hilt');b('pommel cap',[7.25,-.35,7.25],[8.75,.25,8.75],'edge','hilt')
 b('fin crown crossguard',[5.1,5.0,6.75],[10.9,5.85,9.25],'brass','crown')
 for j in (-1,1):
  x=8+j*2.9;lo=x-.55;hi=x+.55
  b('outer crown tooth '+str(j),[lo,5.65,7],[hi,7.05,9],'brass','crown')
  x=8+j*1.95;b('inner crown tooth '+str(j),[x-.36,5.75,7.15],[x+.36,6.7,8.85],'edge','crown')
 b('central guard gem',[7.3,5.55,6.35],[8.7,6.6,9.65],'coral','crown')
 for y,Y,w in [(6.4,10.0,1.8),(10,13.8,1.65),(13.8,16.8,1.4),(16.8,19.0,1.1),(19,20.4,.7),(20.4,21.1,.34)]:
  b('forged coral spine '+str(y),[8-w,y,7.55],[8+w,Y,8.45],'coral','blade')
  b('silver gold left edge '+str(y),[8-w-.34,y,7.7],[8-w,Y,8.3],'edge','edge')
  b('silver gold right edge '+str(y),[8+w,y,7.7],[8+w+.34,Y,8.3],'edge','edge')
 for j,(y,w) in enumerate([(9.5,1.8),(12.5,1.65),(15.5,1.4)]):
  b('fin tooth root '+str(j),[8+w-.1,y,7.5],[8+w+.45,y+1.35,8.5],'coral','fin')
  b('fin tooth mid '+str(j),[8+w+.45,y+.45,7.58],[8+w+.83,y+1.35,8.42],'coral','fin')
  b('fin tooth tip '+str(j),[8+w+.83,y+.95,7.68],[8+w+1.12,y+1.35,8.32],'edge','fin')
 b('blade raised ridge front',[7.72,6.6,7.25],[8.28,19,7.57],'edge','blade');b('blade raised ridge reverse',[7.72,6.6,8.43],[8.28,19,8.75],'coral','blade')
 return p
def balloon():
 p=[];b=lambda n,a,z,m,g:box(p,n,a,z,m,g)
 for j,(y,Y,w,d) in enumerate([(9.0,9.8,1.25,1.25),(9.8,10.8,2.2,2.0),(10.8,11.9,3.0,2.7),(11.9,13.0,3.65,3.2),(13,14.2,4.15,3.7),(14.2,15.5,4.5,4.1),(15.5,17.2,4.5,4.1),(17.2,18.6,4.1,3.8),(18.6,19.7,3.55,3.25),(19.7,20.5,2.75,2.5),(20.5,21.1,1.65,1.5)]):
  b('air silk chamber central '+str(j),[8-w,y,8-d*.67],[8+w,Y,8+d*.67],'pink','silk globe')
  for sign in (-1,1):
   z0=8+sign*d*.67;z1=8+sign*d;lo,hi=sorted((z0,z1));b('rounded silk face '+str(j)+str(sign),[8-w*.67,y,lo],[8+w*.67,Y,hi],'pink','silk globe')
   for corner in (-1,1):
    x0,x1=sorted((8+corner*w*.67,8+corner*w*.84));za,zb=sorted((8+sign*d*.67,8+sign*d*.84));b('beveled silk seam '+str(j)+str(sign)+str(corner),[x0,y,za],[x1,Y,zb],'pink','silk globe')
  if j in (4,5,6,7):
   b('left diagonal hem stitch '+str(j),[7.7-j*.2,y+.1,8-d-.12],[8.05-j*.2,Y-.1,8-d+.08],'seam','panel seams')
   b('right panel stitch '+str(j),[9.3+j*.08,y+.2,8+d-.08],[9.58+j*.08,Y-.15,8+d+.12],'seam','panel seams')
 b('silk knot',[7.25,8.1,7.35],[8.75,9.15,8.65],'ribbon','tie')
 b('gold collar',[7.33,7.75,7.3],[8.67,8.25,8.7],'brass','tie')
 b('left loop',[5.8,7.45,7.55],[7.45,8.4,8.45],'ribbon','tie');b('right loop',[8.55,7.45,7.55],[10.2,8.4,8.45],'ribbon','tie')
 for j,(x,y,z) in enumerate([(8,6.8,8),(8.45,5.7,8),(8.85,4.6,8.2),(8.5,3.5,8.2),(7.95,2.4,8),(7.5,1.3,8)]):
  b('braided tether '+str(j),[x-.19,y,z-.18],[x+.19,y+1.15,z+.18],'brass','tether')
 b('tether small dull weight',[6.95,.25,7.5],[8.0,1.5,8.5],'leather','tether')
 return p
def bell():
 p=[];b=lambda n,a,z,m,g:box(p,n,a,z,m,g)
 for j,(y,Y,w,t) in enumerate([(3,4.15,5.4,.95),(4.15,5.5,4.55,.8),(5.5,7.4,3.85,.72),(7.4,10.0,3.5,.7),(10,12.3,3.2,.68),(12.3,13.8,2.45,.6)]):
  a=8-w;z=8+w;t0=a+t;t1=z-t;c=w*.68
  b('front hollow shell '+str(j),[8-c,y,a],[8+c,Y,t0],'shell','bell body')
  b('back hollow shell '+str(j),[8-c,y,t1],[8+c,Y,z],'shell','bell body')
  b('left hollow shell '+str(j),[a,y,8-c],[t0,Y,8+c],'brass','bell body')
  b('right hollow shell '+str(j),[t1,y,8-c],[z,Y,8+c],'shell','bell body')
  for sx in (-1,1):
   for sz in (-1,1):
    mx=8+sx*(w+c)/2;mz=8+sz*(w+c)/2;my=(y+Y)/2
    length=(2**.5)*(w-c)+.36;angle=45 if sx==sz else -45
    box(p,'rotated hollow corner '+str(j)+str(sx)+str(sz),[mx-length/2,y,mz-t/2],[mx+length/2,Y,mz+t/2],'shell','bell corners',{'origin':[mx,my,mz],'axis':'y','angle':angle,'rescale':False})
 b('sealed crown',[5.55,13.8,5.55],[10.45,14.5,10.45],'brass','crown')
 b('top ring left',[6.75,14.5,7.3],[7.3,17,8.7],'brass','handle');b('top ring right',[8.7,14.5,7.3],[9.25,17,8.7],'brass','handle');b('ring top',[7.3,16.3,7.3],[8.7,17,8.7],'edge','handle')
 b('clapper post',[7.7,4.0,7.7],[8.3,13.85,8.3],'inner','clapper');b('clapper bronze body',[7,2.35,7],[9,5.05,9],'brass','clapper');b('clapper lower tip',[7.35,1.8,7.35],[8.65,2.35,8.65],'shell','clapper')
 b('red collar left',[5.2,14.0,6.5],[7.2,14.6,9.5],'ribbon','ribbon');b('red collar right',[8.9,14,6.5],[10.9,14.6,9.5],'ribbon','ribbon')
 b('red ribbon hanging short',[4.7,12.4,6.9],[5.3,14.2,8.0],'ribbon','ribbon');b('red ribbon hanging long',[4.0,10.7,7.2],[4.7,13.2,8.0],'ribbon','ribbon')
 return p
def mantle():
 p=[];b=lambda n,a,z,m,g:box(p,n,a,z,m,g)
 b('left broad shoulder cloth',[2.2,12.7,4.9],[6.7,14.0,10.5],'silk','collar')
 b('right short shoulder cloth',[9.4,12.7,4.9],[13.4,14.0,10.5],'silk','collar')
 b('rear curved collar bridge',[6.7,12.9,9.4],[9.4,14.05,10.55],'silk','collar')
 b('outer left collar fold',[1.25,11.5,5.1],[2.7,13.0,10.3],'fold','collar')
 b('outer right folded shoulder',[13.15,11.9,5.15],[14.4,13.25,10.1],'fold','collar')
 for j,(x,X,y,z) in enumerate([(1.45,4.1,1.2,4.15),(3.9,6.6,3.25,4.35),(6.4,9.05,5.6,4.52),(8.85,11.5,7.85,4.7),(11.3,13.8,10.05,4.86)]):
  b('continuous long front fold '+str(j),[x,y,z],[X,12.8,z+.65],'silk' if j%2==0 else 'fold','closed cloth sweep')
  b('rear long cape fold '+str(j),[x+.15,y+.15,10.1],[X-.1,12.85,10.8],'fold','rear drape')
  mx=(x+X)/2;my=y+.1
  box(p,'diagonal bound front hem '+str(j),[x-.1,y-.06,z-.06],[X+.1,y+.35,z+.71],'hem','edge binding',{'origin':[mx,my,z+.32],'axis':'z','angle':22.5,'rescale':False})
  box(p,'diagonal bound rear hem '+str(j),[x+.1,y+.05,10.05],[X, y+.45,10.87],'hem','edge binding',{'origin':[mx,my,10.45],'axis':'z','angle':22.5,'rescale':False})
  b('lifted diagonal cloth ridge '+str(j),[x+.52,y+.55,z-.12],[x+.78,12.56,z+.12],'silk','folds')
 b('offset mantle fastening',[9.65,11.95,4.3],[11.25,13.05,5.0],'brass','pearl closure')
 b('offset pearl clasp',[10.0,12.05,3.85],[10.95,13.05,4.35],'pearl','pearl closure')
 return p
def atlas(materials):
 im=Image.new('RGB',(64,64),'#28232b');tiles={}
 for j,mat in enumerate(materials):
  colors,rows=MATS[mat];colors=colors.split();rows=rows.split();assert len(rows)==8
  for side,shift in zip(SIDES,(0,-1,-1,-1,1,-1)):
   k=j*6+SIDES.index(side);x=(k%8)*8;y=(k//8)*8
   for yy,line in enumerate(rows):
    for xx,c in enumerate(line):
     idx=max(0,min(4,int(c)+(0 if mat=="pink" and shift==-1 else shift)));im.putpixel((x+xx,y+yy),tuple(bytes.fromhex(colors[idx])))
   tiles[mat,side]=[x+.125,y+.125,x+7.875,y+7.875]
 return im,tiles
def uuid(*parts):return str(uuid5(NAMESPACE_URL,'origins-unresolved-study/'+'/'.join(parts)))
def main():
 manifest={}
 for name,fn in [('crownfin',crown),('balloon',balloon),('bell',bell),('mantle',mantle)]:
  p=fn();mats=list(dict.fromkeys(x[3] for x in p));atlas_im,tiles=atlas(mats)
  out=OUT/'models'/name;out.mkdir(parents=True,exist_ok=True);tex=out/(name+'-atlas.png');atlas_im.save(tex)
  java=[];bb=[];groups={}
  for key,a,z,mat,group,rotation in p:
   u=uuid(name,key);groups.setdefault(group,[]).append(u);f={side:{'uv':[v/4 for v in tiles[mat,side]],'texture':'#all'} for side in SIDES}
   j={'from':a,'to':z,'faces':f};origin=[(x+y)/2 for x,y in zip(a,z)];angles=[0,0,0]
   if rotation:j['rotation']=rotation;origin=rotation['origin'];angles['xyz'.index(rotation['axis'])]=rotation['angle']
   java.append(j);bb.append({'name':key,'type':'cube','uuid':u,'from':a,'to':z,'origin':origin,'rotation':angles,'box_uv':False,'faces':{side:{'uv':tiles[mat,side],'texture':0} for side in SIDES}})
  scale=.78 if name in ('crownfin','balloon') else .85
  display={'thirdperson_righthand':{'rotation':[0,-90,55],'translation':[0,3,1],'scale':[scale]*3},'thirdperson_lefthand':{'rotation':[0,90,-55],'translation':[0,3,1],'scale':[scale]*3},'firstperson_righthand':{'rotation':[0,-90,20],'translation':[1,2,1],'scale':[scale]*3},'firstperson_lefthand':{'rotation':[0,90,-20],'translation':[1,2,1],'scale':[scale]*3},'gui':{'rotation':[25,135,0],'translation':[0,0,0],'scale':[.75]*3}}
  native={'credit':'Unallocated original visual study; not runtime','textures':{'all':'origins_unallocated_review:item/'+name+'_atlas'},'elements':java,'display':display}
  model={'name':name+' concept only','meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'elements':bb,'display':display,'textures':[{'id':'0','uuid':uuid(name,'atlas'),'name':tex.name,'width':64,'height':64,'uv_width':64,'uv_height':64,'namespace':'origins_unallocated_review','folder':'item','mode':'bitmap','internal':True,'source':'data:image/png;base64,'+base64.b64encode(tex.read_bytes()).decode()}],'outliner':[{'name':g,'uuid':uuid(name,'group',g),'origin':[8,8,8],'children':ids,'export':True,'visibility':True}for g,ids in groups.items()]}
  for file,obj in ((out/(name+'.json'),native),(out/(name+'.bbmodel'),model)):file.write_text(json.dumps(obj,separators=(',',':'))+'\n')
  manifest[name]={'namedCuboids':len(p),'faces':len(p)*6,'files':{file.name:sha256(file.read_bytes()).hexdigest()for file in out.iterdir()}}
 (OUT/'models'/'manifest.json').write_text(json.dumps(dict(mounted=False,namesRatified=False,models=manifest),indent=2)+'\n')
if __name__=='__main__':main()
