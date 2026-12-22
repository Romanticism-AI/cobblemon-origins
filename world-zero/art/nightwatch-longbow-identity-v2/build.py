"""Original alternate F013 archival visual study; no title/selector/issuance change."""
from pathlib import Path
from PIL import Image,ImageDraw
from hashlib import sha256
from uuid import uuid5,NAMESPACE_URL
import json,base64,math
P=Path(__file__).parent
PAL={'o':'#25243d','s':'#37364f','b':'#514c70','m':'#706488','h':'#a494b2','w':'#d9cad4','g':'#b27c44','G':'#f4c96c','c':'#877b98','k':'#5d443c'}
SMALL={
 1:'11-14o',2:'9-10o 11m 12h 13w 14o',3:'7-8o 9m 10h 11b 12o 13c',
 4:'5-6o 7m 8w 9b 10o 12c',5:'4o 5m 6h 7b 8o 11c',6:'3o 4m 5h 6b 7o 10c',
 7:'2o 3h 4G 5g 6o 9c',8:'2o 3m 4g 5G 6o 8c',9:'2o 3m 4b 5o 7c',
 10:'2o 3h 4b 5o 6c',11:'2o 3m 4b 5c',12:'2o 3m 4b 5o',13:'2o 3h 4o',14:'2-3o'
}
DETAIL={
 2:'25-29o',3:'22-24o 25m 26h 27w 28h 29o',4:'19-21o 22m 23h 24w 25m 26b 27G 28g 29o',
 5:'16-18o 19m 20h 21w 22h 23b 24m 25s 26o 27c 28o',
 6:'13-15o 16m 17h 18w 19h 20m 21b 22m 23s 24o 26c 27c',
 7:'11-12o 13m 14h 15w 16h 17m 18b 19m 20s 21-22o 25c',
 8:'9-10o 11m 12h 13w 14h 15m 16b 17m 18s 19-20o 24c',
 9:'8o 9m 10h 11w 12h 13m 14b 15m 16s 17-18o 23c',
 10:'7o 8m 9h 10w 11m 12b 13m 14s 15o 22c',11:'6o 7m 8h 9w 10h 11m 12b 13s 14o 21c',
 12:'5o 6m 7h 8w 9h 10m 11b 12s 13o 20c',
 13:'4o 5m 6h 7w 8h 9m 10b 11s 12o 19c',
 14:'4o 5m 6h 7G 8w 9G 10g 11s 12o 18c',
 15:'4o 5m 6G 7g 8o 9G 10h 11s 12o 17c',
 16:'4o 5h 6G 7w 8o 9g 10G 11s 12o 16c',
 17:'4o 5m 6h 7G 8g 9G 10m 11s 12o 15c',
 18:'4o 5m 6h 7w 8h 9m 10b 11s 12o 14c',
 19:'3o 4m 5h 6w 7h 8m 9b 10s 11o 13c',
 20:'3o 4m 5h 6w 7m 8b 9m 10s 11o 12c',
 21:'3o 4m 5h 6w 7m 8b 9s 10o 11c',
 22:'3o 4m 5h 6w 7h 8b 9s 10o 11c',
 23:'3o 4m 5h 6w 7m 8b 9s 10c',
 24:'3o 4m 5h 6w 7m 8b 9c',
 25:'3o 4m 5h 6w 7m 8c',
 26:'3o 4h 5m 6w 7c',
 27:'3o 4G 5m 6c',
 28:'3o 4g 5c',29:'3-4o'
}
def sprite(size,rows):
 im=Image.new('RGBA',(size,size));d=ImageDraw.Draw(im)
 for y,line in rows.items():
  for run in line.split():
   span,code=run[:-1],run[-1];a,*b=span.split('-');a=int(a);z=int(b[0])if b else a;assert 0<=a<=z<size and 0<=y<size
   d.line((a,y,z,y),fill=PAL[code])
 return im
MATS={
 'wood':('272333 413852 625477 9081a0 bdafc4','33322221 33332221 32322221 33322221 33332221 32322221 33322221 21111110'),
 'feather':('39354e 685b7b 9b8ca7 c3b6cb e5dce2','33444321 33433221 33343221 23343221 23334321 22334321 22334421 22233421'),
 'metal':('493b39 835d42 b17d49 e0b55d f8e0a2','34433332 34333322 33333222 33222221 33223221 33222221 32222211 21111100'),
 'grip':('302a33 58433e 795a49 a47a60 d3a789','32222221 33333321 22111110 32222221 33333321 22111110 32222221 33333321'),
 'string':('44414d 766c80 a69aaa cbbfcf e6e0e4','33333333 33333333 33333333 33333333 33333333 33333333 33333333 33333333'),
 'amber':('6c4834 a56c3c d09848 f1c76a fce7a5','33444332 34433332 33333322 33333222 33232221 33222221 32222211 21111100')
}
SIDES=('north','east','south','west','up','down')
def atlas():
 im=Image.new('RGB',(64,64),'#262431');uv={}
 for j,(name,(colors,rows)) in enumerate(MATS.items()):
  colors=colors.split();rows=rows.split()
  for k,(side,shift) in enumerate(zip(SIDES,(0,-1,-1,-1,1,-1))):
   x=k*8;y=j*8
   for yy,row in enumerate(rows):
    for xx,v in enumerate(row):im.putpixel((x+xx,y+yy),tuple(bytes.fromhex(colors[max(0,min(4,int(v)+shift))])))
   uv[name,side]=[x+.125,y+.125,x+7.875,y+7.875]
 return im,uv
def uid(s):return str(uuid5(NAMESPACE_URL,'origins-nightwatch-v2/'+s))
def model():
 p=[]
 def piece(n,g,m,x,y,z,w,l,d,ang=0):
  a=[x-w/2,y-l/2,z-d/2];b=[x+w/2,y+l/2,z+d/2];p.append((n,g,m,a,b,[x,y,z],ang))
 piece('leather wrapped central grip','grip','grip',5.4,11,8,1.25,3.8,1.4)
 for i,y in enumerate((9.35,10.1,10.85,11.6,12.35)):piece('raised grip binding '+str(i),'grip','grip',5.4,y,8,1.48,.18,1.55)
 for sign in (-1,1):
  def add(n,g,m,x,y,z,w,l,d,a):piece(n+str(sign),g,m,x,11+sign*y,z,w,l,d,a*sign)
  for j,(x,y,w,l,a) in enumerate([(5.7,2.85,1.25,2.6,-22.5),(6.65,4.8,1.12,2.8,-22.5),(7.7,6.8,.95,3.0,-22.5),(9.0,8.75,.82,2.8,-45),(10.55,10.25,.68,2.4,-45),(11.3,11.3,.58,1.5,22.5)]):
   add('laminated bow limb '+str(j),'bow limb','wood',x,y,8,w,l,1.0,a)
   if j<5:
    add('inlaid pale feather spine front '+str(j),'feather inlay','feather',x+.13,y,7.43,w*.56,l*.83,.27,a)
    add('inlaid pale feather spine reverse '+str(j),'feather inlay','feather',x-.12,y,8.57,w*.56,l*.83,.27,a)
   if j in (1,2,3):
    add('feather barbed tip '+str(j),'feather inlay','feather',x-.4,y+.25,7.45,.38,l*.38,.32,a+22.5)
  add('amber tip nock','nock','metal',11.15,11.7,8,.75,.7,1.05,0)
  add('neck under grip ferrule','grip','metal',5.4,1.95,8,1.5,.55,1.45,0)
 piece('amber eye outer bezel','eye crest','metal',5.45,11,7.12,1.9,1.48,.35)
 piece('amber eye inner stone','eye crest','amber',5.45,11,6.85,1.33,.83,.28)
 piece('dark inset iris','eye crest','wood',5.45,11,6.67,.36,.65,.15)
 piece('eye reverse bezel','eye crest','metal',5.45,11,8.88,1.9,1.48,.35)
 piece('eye reverse amber','eye crest','amber',5.45,11,9.15,1.33,.83,.28)
 piece('continuous taut bowstring','string','string',11.16,11,8,.13,23.1,.14)
 return p
def main():
 small,big=sprite(16,SMALL),sprite(32,DETAIL);small.save(P/'nightwatch-16.png');big.save(P/'nightwatch-32.png')
 board=Image.new('RGB',(650,235),'#d0c6b7');d=ImageDraw.Draw(board);d.text((12,8),'F013 / NIGHTWATCH LONGBOW / ARCHIVAL HOLD',fill='#302b27')
 for j,src in enumerate((small,big.resize((16,16),Image.Resampling.NEAREST),big)):
  x=14+j*50;d.rectangle((x,34,x+33,67),fill='#a8a8a8');board.paste(src,(x+1,35),src);d.rectangle((x,80,x+33,113),fill='#282d35');board.paste(src,(x+1,81),src)
 for j,src in enumerate((small,big)):
  z=src.resize((144,144),Image.Resampling.NEAREST);x=178+j*166;d.rectangle((x,40,x+143,183),fill='#857d71');board.paste(z,(x,40),z)
 mask=big.getchannel('A');sil=Image.new('RGBA',big.size,'#292724');sil.putalpha(mask);sil=sil.resize((120,120),Image.Resampling.NEAREST);board.paste(sil,(515,55),sil)
 board.save(P/'inventory-board.png')
 tex,uv=atlas();texpath=P/'nightwatch-atlas.png';tex.save(texpath);parts=model();groups={};native=[];editable=[]
 for n,g,m,a,b,o,ang in parts:
  u=uid(n);groups.setdefault(g,[]).append(u);j={'from':a,'to':b,'faces':{s:{'uv':[v/4 for v in uv[m,s]],'texture':'#atlas'}for s in SIDES}}
  if ang:j['rotation']={'origin':o,'axis':'z','angle':ang,'rescale':False}
  native.append(j);editable.append({'name':n,'type':'cube','uuid':u,'from':a,'to':b,'origin':o,'rotation':[0,0,ang],'box_uv':False,'faces':{s:{'uv':uv[m,s],'texture':0}for s in SIDES}})
 display={'gui':{'rotation':[0,0,-45],'translation':[0,0,0],'scale':[.65]*3},'thirdperson_righthand':{'rotation':[0,90,0],'translation':[0,1,1],'scale':[.73]*3},'thirdperson_lefthand':{'rotation':[0,-90,0],'translation':[0,1,1],'scale':[.73]*3},'firstperson_righthand':{'rotation':[0,90,0],'translation':[1,1,1],'scale':[.7]*3},'firstperson_lefthand':{'rotation':[0,-90,0],'translation':[1,1,1],'scale':[.7]*3}}
 j={'credit':'F013 unbound archival visual study','textures':{'atlas':'origins_nightwatch_v2_review:item/nightwatch_atlas'},'elements':native,'display':display}
 bb={'name':'Nightwatch Longbow — archival HOLD','meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'display':display,'elements':editable,'outliner':[{'name':g,'uuid':uid('group/'+g),'origin':[8,8,8],'children':u,'export':True,'visibility':True}for g,u in groups.items()],'textures':[{'id':'0','uuid':uid('atlas'),'name':texpath.name,'width':64,'height':64,'uv_width':64,'uv_height':64,'namespace':'origins_nightwatch_v2_review','folder':'item','internal':True,'mode':'bitmap','source':'data:image/png;base64,'+base64.b64encode(texpath.read_bytes()).decode()}]}
 for fname,obj in [('nightwatch.json',j),('nightwatch.bbmodel',bb)]: (P/fname).write_text(json.dumps(obj,separators=(',',':'))+'\n')
 print(len(parts),'editable authored elements; all selectors absent')
if __name__=='__main__':main()
