"""Three unequal natural early hunt clusters, twelve separate dry beds. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from math import exp,sin,cos,dist,hypot
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres','wildlife','articuno')]
from offline_anvil import chunk_nbt,parse_chunk
from galespine_lee_spall import records,payload,first_hit
from stormlee_rainweir import rebuild,encode,zip_item
from dove_gully_native_join import stance_graph,walk,reconstruct
from sparse_world import parse_masks
PARENT='4f14249ad37f16290b6871271f674c1b8540bbedb966e59f3a50ce34d43c18b8'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'})
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
D8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
# Deliberately independent contour families and local old route ties,
# surveyed in the exact V2 native packet geometry. Names are English.
SITES={
'articuno':dict(name='Frostwillow Run',region='region/r.-3.-1.mca',sha='8fbd5c4b253b9ae56755c81a5a98575bbad17d8ee9b1417c59fad51343ff256c',
 bounds=(-1260,-1100,-475,-390),old=(-1237,106,-448),tie=(-1213,109,-434),
 profile=((-456,-1198,-1178),(-451,-1204,-1164),(-445,-1210,-1153),(-438,-1214,-1149),(-430,-1214,-1147),(-422,-1210,-1150),(-414,-1203,-1159),(-408,-1196,-1170)),
 beds=(('F001','Geodude',1,-1195,-443,'andesite'),('F002','Igglybuff',1,-1187,-420,'snow_block'),('F004','Pidgey',2,-1163,-444,'snow_block'),('F006','Rattata',2,-1167,-419,'tuff')),
 trees=((-1191,-451,1),(-1180,-448,2),(-1178,-412,3),(-1154,-432,1),(-1187,-432,2))),
'zapdos':dict(name='Reedwind Meadows',region='region/r.1.0.mca',sha='f43f5189734c744c8545f1eae47e5af72bb18d156a4493b02450b29fc1cef8db',
 bounds=(710,855,365,455),old=(755,72,405),tie=(783,74,405),
 profile=((390,795,813),(394,789,830),(399,784,839),(404,783,843),(410,784,845),(416,785,842),(422,789,836),(428,794,828),(434,800,817)),
 beds=(('F001','Geodude',1,801,397,'tuff'),('F002','Igglybuff',1,809,420,'moss_block'),('F004','Pidgey',2,832,404,'andesite'),('F006','Rattata',2,827,423,'clay')),
 trees=((799,393,2),(811,395,1),(839,414,3),(813,431,2),(824,394,1))),
'moltres':dict(name='Emberthorn Wash',region='region/r.-2.1.mca',sha='0c8bd3f70c038a7abc5ff2ad03f4078c4b604742a59d915dfce576616aa543cf',
 bounds=(-890,-750,645,725),old=(-837,91,687),tie=(-829,90,685),
 profile=((660,-816,-799),(665,-823,-785),(672,-829,-774),(678,-829,-769),(684,-830,-766),(690,-830,-770),(697,-824,-777),(704,-814,-786),(710,-803,-794)),
 beds=(('F001','Geodude',1,-813,676,'blackstone'),('F002','Igglybuff',1,-805,698,'tuff'),('F004','Pidgey',2,-780,678,'andesite'),('F006','Rattata',2,-786,697,'terracotta')),
 trees=((-818,668,4),(-791,667,4),(-772,686,5),(-797,705,4),(-809,690,5))),
}
def need(v,m):
 if not v:raise ValueError(m)
def dig(v):return sha256(v).hexdigest()
def region_coords(n):return tuple(map(int,n[9:-4].split('.')))
def coords(n,i):
 rx,rz=region_coords(n);return rx*32+i%32,rz*32+i//32
def decode(n,i,p):return parse_chunk(payload(p),*coords(n,i),**OPTS)
def read(n,raw,bounds):
 xa,xb,za,zb=bounds;w={}
 for i,p in records(raw).items():
  cx,cz=coords(n,i)
  if cx*16+15<xa or cx*16>xb or cz*16+15<za or cz*16>zb:continue
  for (x,y,z),k in decode(n,i,p).items():
   X,Z=cx*16+x,cz*16+z
   if xa<=X<=xb and za<=Z<=zb:w[X,y,Z]=k.removeprefix('minecraft:')
 return w
def collision(w):
 return {p:('tuff' if k in ('moss_block','podzol') else k) for p,k in w.items() if k not in ('fern','short_grass','brown_mushroom')}
def profile(rows,z):
 for (a,l,r),(b,L,R) in zip(rows,rows[1:]):
  if a<=z<=b:
   f=(z-a)/(b-a);return round(l+(L-l)*f),round(r+(R-r)*f)
 raise ValueError(z)
def topmap(w):
 T={}
 for x,y,z in w:T[x,z]=max(y,T.get((x,z),-255))
 return T
def natural_height(realm,x,z,tie):
 u=x-tie[0];v=z-tie[2];base=tie[1]-1
 if realm=='articuno':
  return round(base+2.6*exp(-((u-45)/16)**2-((v+14)/11)**2)+1.8*exp(-((u-20)/10)**2-((v-12)/12)**2)-1.4*exp(-((v-(.15*u-5))/5)**2)+.6*sin(u/11))
 if realm=='zapdos':
  return round(base+2.0*exp(-((u-43)/14)**2-((v+9)/13)**2)-1.6*exp(-((v-(.34*u-8))/5)**2)+1.4*exp(-((u-14)/10)**2-((v-11)/9)**2))
 return round(base+2.5*exp(-((u-44)/13)**2-((v+5)/12)**2)-1.4*exp(-((v-(.18*u-6))/5)**2)+2.0*exp(-((u-18)/9)**2-((v+13)/10)**2))
def soil(realm,x,z,y,H,outer,site):
 u=x-site['tie'][0];v=z-site['tie'][2]
 if realm=='articuno':
  if y<H-4:return 'stone'
  if y==H-2:return 'packed_ice' if abs(v-.15*u+5)<3 else 'andesite'
  if y<H:return 'tuff' if y==H-1 else 'stone'
  if outer:return 'snow_block' if v<0 else 'andesite'
  if abs(v-.15*u+5)<2:return 'packed_ice'
  return 'snow_block' if cos(u/12)+sin(v/9)>.0 else 'andesite'
 if realm=='zapdos':
  if y<H-4:return 'basalt'
  if y==H-2:return 'clay' if abs(v-.34*u+8)<6 else 'tuff'
  if y<H:return 'tuff'
  if abs(v-.34*u+8)<3:return 'clay'
  return 'moss_block' if sin(u/13-v/11)>-.65 else 'andesite'
 if y<H-4:return 'basalt'
 if y==H-2:return 'smooth_basalt' if abs(v-.18*u+6)<5 else 'terracotta'
 if y<H:return 'tuff' if y==H-1 else 'basalt'
 return 'terracotta' if abs(v-.18*u+6)<3 or cos(u/9)+sin(v/8)>.65 else 'blackstone' if outer else 'andesite'
def design(realm,site,old,mask,registry):
 T=topmap(collision(old));oldcols={p[::2] for p in old}
 origin=site['old'];tie=site['tie'];ox,oy,oz=tie
 rows=site['profile'];foot=set()
 for z in range(rows[0][0],rows[-1][0]+1):
  lo,hi=profile(rows,z)
  for x in range(lo,hi+1):
   if (x,z) in oldcols:continue
   need(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside signed reserve '+realm+str((x,z)))
   foot.add((x,z))
 # Three real straight old edge lanes are the only accessible new
 # contacts. Closed native edges become contiguous natural high berm.
 gates={(x,z) for x in range(ox+1,ox+5) for z in (oz-1,oz,oz+1)}
 need(gates<=foot,'profile omits actual broad native contact '+realm+str(gates-foot))
 need(all(T.get((ox,z))==oy-1 for z in (oz-1,oz,oz+1)),'old gate levels drift')
 outer={p for p in foot if any((p[0]+dx,p[1]+dz) not in foot and (p[0]+dx,p[1]+dz) not in T for dx,dz in D8)}
 closed={p for p in foot if any((p[0]+dx,p[1]+dz) in T for dx,dz in D8)}
 outer=(outer|closed)-gates;inner=foot-outer
 H={p:natural_height(realm,*p,tie) for p in foot}
 # Dry graded entrance and coherent shaped bed clearings.
 flat={p:oy-1 for p in gates};beds=[]
 for id,name,lv,x,z,k in site['beds']:
  c=registry[id];need(c['species']==name and realm.title() in c['realms'],'canonical eligible species changed')
  y=H[x,z];bed=(x,y+1,z);obs=(x-7,y+1,z)
  clear={(X,Z) for X in range(x-2,x+3) for Z in range(z-2,z+3)}|{(X,Z) for X in range(x-8,x+1) for Z in range(z-1,z+2)}
  need(clear<=inner,'bed/observer clear corridor outside inner land '+realm+name+str(sorted(clear-inner)[:8]))
  need(not flat.keys()&clear,'flat hunt corridors overlap')
  flat.update({p:y for p in clear})
  beds.append((id,name,lv,bed,obs,k,clear))
 # Smooth ordinary dry steps near designed bed/entrance corridors.
 for p in inner:
  for q,Y in flat.items():
   d=abs(p[0]-q[0])+abs(p[1]-q[1])
   if d<=4:H[p]=max(Y-d,min(Y+d,H[p]))
 H.update(flat)
 for x,z in outer:
  near=[H[p] for p in inner if max(abs(p[0]-x),abs(p[1]-z))<=1]
  near += [T.get((x+dx,z+dz),-255) for dx,dz in D8]
  H[x,z]=max([H[x,z]+2]+[v+2 for v in near])
 add={};tags={}
 for x,z in sorted(foot):
  h=H[x,z]
  for y in range(h-13,h+1):
   k=soil(realm,x,z,y,h,(x,z) in outer,site)
   if y==h:
    for id,n,lv,bed,obs,m,clear in beds:
     if abs(x-bed[0])<=2 and abs(z-bed[2])<=2:k=m
   add[x,y,z]=k;tags[x,y,z]='closed natural erosion rim' if (x,z) in outer else 'continuous ecological hunt terrace'
 allclear=set().union(*(b[-1] for b in beds))
 def put(p,k,t):
  if t.startswith(('rooted mineral face','weathered den root','low sheltered glade stones','wind-exposed perch shoulder')) and any((p[0]+dx,p[2]+dz) in outer for dx,dz in D8):return
  need(p not in old and p[::2] in foot and p[::2] not in allclear,'feature outside its authored terrain or intersects bed/observer '+realm+str(p))
  add[p]=k;tags[p]=t
 # Purposeful ecology: four different terrain features are backed by
 # whole contiguous natural terrain, not four unrelated micro islands.
 for j,(id,n,lv,bed,obs,m,clear) in enumerate(beds):
  x,y,z=bed
  # Asymmetric rooted stone outwash behind Geodude and Rattata.
  if id in ('F001','F006'):
   for dx,dz,height in ((3,-2,1),(4,-2,2),(5,-2,3),(5,-1,3),(6,-1,2),(5,0,2),(4,1,1),(5,1,2),(6,1,2),(6,2,1)):
    X,Z=x+dx,z+dz
    if (X,Z) not in inner or (X,Z) in allclear:continue
    height=min(height,min(H.get((X+dx0,Z+dz0),H[X,Z]-3) for dx0,dz0 in D8)+3-H[X,Z])
    if height<1:continue
    for yy in range(H[X,Z]+1,H[X,Z]+height+1):
     k='andesite' if realm=='articuno' else 'tuff' if realm=='zapdos' else 'blackstone'
     if yy==H[X,Z]+height:k='calcite' if realm=='articuno' else 'moss_block' if realm=='zapdos' else 'terracotta'
     put((X,yy,Z),k,'rooted mineral face for '+n)
  if id=='F006':
   # An exposed bent root/trunk behind the Rattata bank, dry,
   # no enclosed tunnel or forced narrow retreat.
   for dx,dz,dy in ((3,2,1),(4,2,1),(5,2,1),(5,2,2),(6,2,2)):
    X,Z=x+dx,z+dz
    if (X,Z) in inner and (X,Z) not in allclear:
     for yy in range(H[X,Z]+1,H[X,Z]+dy+1):put((X,yy,Z),'spruce_log','weathered den root')
  if id=='F002':
   for dx,dz in ((3,-3),(2,4),(4,3)):
    X,Z=x+dx,z+dz
    if (X,Z) in inner and (X,Z) not in allclear:
     put((X,H[X,Z]+1,Z),'calcite' if realm=='articuno' else 'moss_block' if realm=='zapdos' else 'tuff','low sheltered glade stones')
  if id=='F004':
   for dx,dz,dh in ((3,-3,1),(4,-3,2),(5,-3,2),(6,-3,1)):
    X,Z=x+dx,z+dz
    if (X,Z) in inner and (X,Z) not in allclear:
     for yy in range(H[X,Z]+1,H[X,Z]+dh+1):put((X,yy,Z),'packed_ice' if realm=='articuno' else 'tuff' if realm=='zapdos' else 'andesite','wind-exposed perch shoulder')
 # Hand-sited asymmetrical conifer groups / volcanic scrub. Distinct
 # sizes and lean; no random vertical pole forest.
 for x,z,variant in site['trees']:
  if (x,z) not in foot or (x,z) in allclear:continue
  h=H[x,z]
  if variant<=3:
   height={1:6,2:5,3:7}[variant]
   for i in range(1,height+1):
    xx=x+(1 if i>=4 else 0)
    if (xx,z) in foot and (xx,z) not in allclear:
     put((xx,h+i,z),'spruce_log','hand-sited bent trunk')
     if i==4 and (x,z) in foot:put((x,h+i,z),'spruce_log','hand-sited bent trunk joint')
   for i,(dx,dz) in enumerate(((-1,0),(1,-1),(2,0))):
    X,Z=x+dx,z+dz
    if (X,Z) in foot and (X,Z) not in allclear:put((X,h+height-2+i//2,Z),'spruce_log','wind-swept branch')
   for yy,rx,rz,cx,cz in ((h+height-2,2,2,x+1,z),(h+height-1,2,1,x+1,z),(h+height,1,2,x+1,z),(h+height+1,1,1,x+1,z)):
    for dx in range(-rx,rx+1):
     for dz in range(-rz,rz+1):
      X,Z=cx+dx,cz+dz
      if abs(dx)+abs(dz)>rx+rz-1 or (X,Z) not in foot or (X,Z) in allclear:continue
      p=X,yy,Z
      if add.get(p)!='spruce_log':put(p,'spruce_leaves','asymmetric rooted wind crown')
  else:
   for i in range(1,4 if variant==4 else 3):
    put((x,h+i,z),'spruce_log','dry emberthorn scrub trunk')
   for dx,dz in ((1,0),(0,1)):
    X,Z=x+dx,z+dz
    if (X,Z) in foot and (X,Z) not in allclear:
     put((X,h+2,Z),'spruce_log','crooked dry branch')
     if variant==5:put((X,h+3,Z),'spruce_leaves','sparse ash-sheltered leaf')
 oldc=collision(old);new=old|add;newc=collision(new)
 # Every emitted block must face-connect to old actual terrain.
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 seen=set(roots);q=deque(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add.keys() and roots,'ungrounded hunt cluster '+realm+str(sorted(add.keys()-seen)[:30]))
 g0,g1=stance_graph(oldc),stance_graph(newc)
 # Equal actual old topology from old survey bed and all three old
 # gate lanes. No earlier disconnected terrain becomes connected.
 before={}
 for f in (origin,(ox,oy,oz-1),tie,(ox,oy,oz+1)):
  _,a=walk(oldc,g0,f);_,b=walk(newc,g1,f)
  need(f in a and all(b.get(p)==v for p,v in a.items()),'old route shortened/blocked '+realm+str(f)+str([(p,v,b.get(p)) for p,v in a.items() if b.get(p)!=v][:10]))
  need(all(p[::2] in foot for p in b.keys()-a.keys()),'new cluster connects unrelated old terrain '+realm)
  before[f]=a
 prev,d=walk(newc,g1,tie)
 bad=sorted([(d[x,H[x,z]+1,z],(x,H[x,z]+1,z)) for x,z in outer if (x,H[x,z]+1,z) in d]);need(not bad,'outer erosion rim standable '+realm+str(bad[:5])+' path '+str(reconstruct(prev,bad[0][1])[-12:] if bad else []))
 # Exact free-edge safety on every new reachable stance, including
 # diagonal probes. Ordinary walking cannot enter unsupported fall.
 hazards=[];checked=0
 for x,y,z in d:
  if (x,z) not in foot:continue
  for dx,dz in D8:
   X,Z=x+dx,z+dz;checked+=1
   if any((X,y+i,Z) in newc for i in (0,1)):continue
   if not any((X,h-1,Z) in newc for h in range(y-3,y+1)):hazards.append(((x,y,z),(X,Z)))
 need(not hazards,'new unsupported fall '+realm+str(hazards[:16]))
 review=[]
 for id,n,lv,bed,obs,k,clear in beds:
  x,y,z=bed
  need(bed in d and obs in d,'bed/observer unreachable '+realm+n)
  for X in range(x-1,x+2):
   for Z in range(z-1,z+2):
    need(new.get((X,y-1,Z))==k and all((X,y+i,Z) not in new for i in range(3)),'bed support/clearance changed '+realm+n)
  eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);tar=(x+.5,y+.4,z+.5)
  need(first_hit(new,eye,tar) is None,'bed sightline blocked '+realm+n)
  # Find two independent safe outward routes from the observer.
  excluded={b[3] for b in beds}|{(X,y,Z) for X in range(x-1,x+2) for Z in range(z-1,z+2)}
  p,a=walk(newc,g1,obs,exclude=excluded)
  choices=sorted((p0 for p0,v in a.items() if 9<=v<=23 and p0[::2] in inner and p0[2]<=z-4 and hypot(p0[0]-x,p0[2]-z)>=10),key=lambda p0:(a[p0],p0))
  need(bool(choices),'no first dry retreat '+realm+n);aa=reconstruct(p,choices[0])
  p,b=walk(newc,g1,obs,exclude=excluded|set(aa[1:]))
  choices=sorted((p0 for p0,v in b.items() if 9<=v<=23 and p0[::2] in inner and p0[2]>=z+4 and hypot(p0[0]-x,p0[2]-z)>=10),key=lambda p0:(b[p0],p0))
  need(bool(choices),'no second independent dry retreat '+realm+n);bb=reconstruct(p,choices[0])
  need(set(aa[1:]).isdisjoint(bb[1:]),'retreat paths alias')
  review.append({'family':id,'species':n,'level':lv,'bed':bed,'observer':obs,'bedSupport':k,'bedClearance':3,'rayDistance':round(dist(eye,tar),3),'tieToBed':d[bed],'tieToObserver':d[obs],'retreatA':aa,'retreatB':bb})
 need(all(dist(a['bed'],b['bed'])>=17 for i,a in enumerate(review) for b in review[i+1:]),'species beds too close')
 return add,{'name':site['name'],'oldAnchor':origin,'oldTie':tie,'oldOriginToTie':before[origin][tie],'oldLocalStances':len(before[origin]),'oldDistancesFromFourOriginsExact':True,'newNativeColumns':len(foot),'newReachableColumns':len({p[::2] for p in d if p[::2] in foot}),'newNativeBlocks':len(add),'rootContacts':len(roots),'outerBermColumns':len(outer),'actualFreeEdgeChecks':checked,'unsupportedDropsOverThree':0,'beds':review,'authoredFamilies':dict(Counter(tags.values())),'installed':False,'nativeClient':False,'visualApproval':False}
def export(parent,mask,catalog,out,codec):
 need(dig(parent.read_bytes())==PARENT and dig(mask.read_bytes())==MASK and dig(catalog.read_bytes())==CAT,'wrong exact parent/mask/catalog')
 masks=parse_masks(json.loads(decompress(mask.read_bytes())));reg={r['id']:r for r in json.loads(catalog.read_text())['registry']}
 results={};regions={};codec_regions={};codec_meta={}
 with ZipFile(parent) as base:
  receipt=json.loads(base.read('geometry-receipt.json'))
  for realm,site in SITES.items():
   n=site['region'];raw=base.read(n);need(dig(raw)==site['sha'],'wrong regional input '+realm)
   old=read(n,raw,site['bounds']);add,review=design(realm,site,old,masks[realm],reg)
   prior=records(raw);cand=dict(prior);bins={}
   for (x,y,z),k in add.items():bins.setdefault((x//16)%32+32*((z//16)%32),{})[x%16,y,z%16]='minecraft:'+k
   for i,delta in sorted(bins.items()):
    p=decode(n,i,prior[i]) if i in prior else {};need(not p.keys()&delta.keys(),'old native voxel overwritten')
    data=chunk_nbt(*coords(n,i),p|delta,persistent_spruce=True,wetland_plants=True,cook_plants=True)
    need(parse_chunk(data,*coords(n,i),**OPTS)==p|delta,'native codec drift');cand[i]=encode(data)
   native=rebuild(raw,cand);need(records(native)==cand,'native packet replay drift')
   new=read(n,native,site['bounds']);need(new==old|add,'full local native replay drift')
   row=receipt['regions'][n];net=len(cand)-len(prior);row['dry_blocks']+=len(add);row['chunks']+=net;row['sha256']=dig(native);receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=net
   review.update({'source':PARENT,'region':n,'changedPackets':sorted(bins),'newPackets':net})
   results[realm]=review;regions[n]=native
   packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);num=sum(len(decode(n,i,p)) for i,p in packets.items())
   codec_regions[n]=blob;codec_meta[n]={'chunks':len(bins),'dry_blocks':num,'sha256':dig(blob)}
   print(realm,review['newNativeColumns'],review['newReachableColumns'],file=sys.stderr,flush=True)
  receipt['composition']['threeRealmStarterHuntAcreage']=results
  with ZipFile(out,'x') as z:
   for n in sorted(receipt['regions']):zip_item(z,n,regions[n] if n in regions else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF three realm starter hunt acreage and separated dry beds.\n')
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':sum(v['chunks'] for v in codec_meta.values()),'dry_blocks':sum(v['dry_blocks'] for v in codec_meta.values()),'regions':codec_meta}
  with ZipFile(codec,'x') as z:
   for n in sorted(codec_regions):zip_item(z,n,codec_regions[n])
   zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),'source':PARENT,'realms':results,'newBeds':12,'installed':False,'visualApproval':False,'nativeClient':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
