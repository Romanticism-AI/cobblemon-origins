"""Abandoned Fulgar hydraulic wheel and Blackglass furnace; OFF native architecture."""
from main_route_rock_relief import *
from wayside_utility_ruins import rooted
BASE='7fa68850894d07093bd275c4842ba9dd2e83a494d2a0055b8649b759c1ea846a'
SITES={'Fulgar Storm Wheel':('zapdos',(2315,96,251),None,1,None,'Abandoned elevated copper hydraulic storm relay with timber gantry and projecting axle'), 'Blackglass Furnace Stack':('moltres',(-1153,122,2128),None,1,None,'Abandoned deep slate smelter with open furnace throat, exposed heat shield and irregular fractured chimney')}
def plan(base,g):
 edits={};sites={}
 with ZipFile(base) as arc:
  for name,(realm,(x,F,z),_,turn,__,lore) in SITES.items():
   raw=local(arc,x,z);top={}
   for X,Y,Z in raw:top[X,Z]=max(Y,top.get((X,Z),-999))
   rot=lambda i,j:(x+j,z+i) if turn else (x+i,z+j)
   side=6 if realm=='zapdos' else 4;roots={rot(i,j) for i in (-side,side) for j in (0,1)};floor=max(top[p] for p in roots);need(floor==F,'native industrial foundation differs');ed={}
   def put(i,y,j,m):
    X,Z=rot(i,j);q=X,y,Z;need(q not in raw and q[::2] not in g,'native industrial source overlap');ed[q]={'Name':'minecraft:'+m}
   if realm=='zapdos':
    for i in (-6,6):
     for j in (0,1):
      for y in range(top[rot(i,j)]+1,floor+14):put(i,y,j,'tuff_bricks' if y%4 else 'polished_tuff')
    profiles={-5:(-2,2),-4:(-3,3),-3:(-4,4),-2:(-5,5),-1:(-5,5),0:(-5,5),1:(-5,5),2:(-5,5),3:(-4,4),4:(-3,3),5:(-2,2)}
    for dy,(a,b) in profiles.items():
     for i in (range(a,b+1) if abs(dy)>=4 else (a,a+1,b-1,b)):
      for j in (0,1):put(i,floor+8+dy,j,'copper_block')
    for dy in range(-4,5):
     for j in (0,1):put(0,floor+8+dy,j,'dark_oak_planks')
    for i in range(-4,5):
     for j in (0,1):put(i,floor+8,j,'dark_oak_planks')
    for i in range(-6,7):
     for j in (-1,0,1,2):put(i,floor+14,j,'dark_oak_planks' if j in (0,1) else 'spruce_planks')
    for j in (-2,-1,2,3):put(0,floor+8,j,'polished_tuff')
    need(len(ed)==240,'Fulgar wheel census differs')
   else:
    for i in (-4,4):
     for j in (0,1):
      for y in range(top[rot(i,j)]+1,floor+10):put(i,y,j,'blackstone' if y<=floor+2 else 'deepslate_bricks' if y%4 else 'smooth_basalt')
    for i in range(-4,5):
     for j in (0,1):
      for y in range(floor+6+(2 if abs(i)<=1 else 1 if abs(i)<=2 else 0),floor+10):put(i,y,j,'deepslate_bricks' if y!=floor+9 else 'smooth_basalt')
    for i in range(-3,4):
     for j in (0,1):put(i,floor+10,j,'blackstone')
    for i in range(-2,3):
     for j in (0,1):
      for y in range(floor+11,floor+17):put(i,y,j,'basalt' if (i+y)%4 else 'smooth_basalt')
    for i in range(-2,2):
     for j in (0,1):put(i,floor+17,j,'blackstone')
    for i in range(-3,4):
     for j in (-1,2):put(i,floor+9,j,'smooth_basalt')
    need(len(ed)==172,'Blackglass furnace census differs')
   count=rooted(raw,ed);r=route_proof(raw,raw|ed,x,z,roots,g);need(r['orderedPriorPairsExact']==(110889 if realm=='zapdos' else 60516),'industrial local proof census differs');sites[name]={'realm':realm,'narrativePurpose':lore,'centerXZ':[x,z],'floorY':floor,'rootColumns':sorted(roots),'actualFaceRootedBlocks':count,'nativeAddedBlocks':len(ed),'materials':dict(Counter(s['Name'] for s in ed.values())),'localTopology':r};edits.update(ed)
 need(len(edits)==412,'industrial block census differs');return edits,sites
def build(base,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact shaped-roof parent');g=guard_data(guard,topo);edits,sites=plan(base,g);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
      cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={}
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
      meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
      for n in sorted(rows):
        original=a.read(n);need(h(original)==rows[n]['sha256'],'native parent region digest mismatch')
        if n not in by:zip_item(dst,n,original);continue
        p=records(original);pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));count=0
        for i,j in by[n].items():
          cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True)
          before=parse_chunk(payload(p[i]),cx,cz,**opts);need(not(j.keys()&before.keys()),'native planned industrial edit not empty');after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
          pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native industrial codec roundtrip differs')
          u,v=raw_states(p[i]),raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'native industrial raw state additions differ');count+=len(j)
        raw=rebuild(original,pack);need(records(raw)==pack and raw[4096:8192]==original[4096:8192],'native industrial region/header differs');need(all(pack[i]==p[i] for i in p if i not in by[n]),'unrelated industrial packet changed')
        rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=count;zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(raw),'nativeAddedBlocks':count}
      meta['dry_blocks']+=len(edits);rec={'schema':'origins/late-industrial-relics/1','base':BASE,'protectedColumns':GUARDS,'priorTopology':TOPO,'sites':sites,'regions':proof,'actualNativeAddedBlocks':len(edits),'paidMaterialAuthority':False,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['lateIndustrialRelics']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF industrial utility ruins, no quests, resource or runtime authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
      for name,(realm,interior,observer,turn,mask,lore) in SITES.items():
        x,y,z=interior;before,after=local(a,x,z),local(b,x,z);roots={tuple(v) for v in sites[name]['rootColumns']};chosen={p:s for p,s in edits.items() if abs(p[0]-x)<=27 and abs(p[2]-z)<=27}
        need(after==before|chosen,'actual native industrial post-write local cells differ');need(route_proof(before,after,x,z,roots,g)==sites[name]['localTopology'] and rooted(before,chosen)==sites[name]['actualFaceRootedBlocks'],'actual native industrial readback topology differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalNativeProof':True}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
