"""Rear axle gantry and hollow furnace stack depth, exact additive OFF successor."""
from main_route_rock_relief import *
import main_route_rock_relief as routes
from main_route_native_side_banks import rooted
from late_industrial_relics import SITES

BASE='1b8020bc88f8ba2a5a82f25c1caea15b1664a233809c815b016f09dc220223b3'
ANCHORS={
 'Fulgar Storm Wheel':((2381,113,227),(2295,95,251),110,69,3016,110889),
 'Blackglass Furnace Stack':((-1208,101,2053),(-1165,121,2112),102,168,3044,60516),
}

def wide(arc,x,z):
    old=routes.R;routes.R=100
    try:return routes.local(arc,x,z)
    finally:routes.R=old

def district(before,after,anchor,observer,steps):
    a=native_dry_graph(solids(before));b=native_dry_graph(solids(after))
    old,new=distances(a,anchor),distances(b,anchor)
    need(old==new and old[observer]==steps and distances(b,observer)[anchor]==steps,'industrial district anchor distances differ')
    return {'anchorFeet':anchor,'observerFeet':observer,'actualBeforeAfterReciprocalDrySteps':steps,
            'actualAllPriorDistrictStancesAndDistancesExact':len(old)}

def plan(base,g):
    edits={};sites={}
    with ZipFile(base) as a:
     for name,(realm,(x,F,z),_,turn,__,lore) in SITES.items():
      raw=local(a,x,z);raw_wide=wide(a,x,z);top={}
      for X,Y,Z in raw:top[X,Z]=max(Y,top.get((X,Z),-999))
      e={};retained={}
      def put(i,y,j,m):
       p=x+j,y,z+i
       need(p[::2] not in g,'industrial depth crosses protected column')
       if p in raw:
        retained[p]=raw[p];return
       s={'Name':'minecraft:'+m};need(p not in e or e[p]==s,'conflicting industrial rear material')
       e[p]=s
      if realm=='zapdos':
       # The old wheel has an exposed axle with no rear bearing. Add
       # cantilever side braces, a rear crossbeam, hanging bearing
       # cradle and copper hub collars rather than a second giant wall.
       for i in (-6,6):
        for j in range(3,7):put(i,F+14,j,'dark_oak_planks')
        for j in range(2,7):
         y0=F+9+j//2
         for y in range(y0,y0+2):put(i,y,j,'spruce_planks')
       for i in range(-5,6):put(i,F+14,6,'dark_oak_planks')
       for i in (-1,1):
        for y in range(F+7,F+14):put(i,y,6,'dark_oak_planks')
       for y in range(F+9,F+14):put(0,y,6,'polished_tuff' if y==F+9 else 'dark_oak_planks')
       for j in range(4,7):put(0,F+8,j,'polished_tuff')
       for j in (2,3):
        for i,y in ((-1,F+8),(1,F+8),(0,F+7),(0,F+9)):put(i,y,j,'copper_block')
       purpose='Exposed timber cantilever and rear suspended bearing cradle support the visible copper axle.'
      else:
       # Extend the heat shield and chimney back as a hollow duct. The
       # lower side bays remain open above dry headroom: no old player
       # floor is blocked by new rear ground piers.
       for i in (-4,4):
        for j in (2,3,4):
         for y in range(max(top[x+j,z+i]+1,F+4),F+10):put(i,y,j,'deepslate_bricks' if (y-F)%4!=1 else 'smooth_basalt')
       for j in (2,3,4):
        for i in range(-3,4):
         for y in range(F+6+(2 if abs(i)<=1 else 1 if abs(i)<=2 else 0),F+10):put(i,y,j,'deepslate_bricks' if y!=F+9 else 'smooth_basalt')
       for j in (2,3,4):
        for i in range(-3,4):put(i,F+10,j,'blackstone')
       for j in (2,3,4):
        for i in range(-2,3):
         if i in (-2,2) or j==4:
          H=F+16-int(i>0 and j==4)
          for y in range(F+11,H+1):put(i,y,j,'basalt' if (i+y+j)%4 else 'smooth_basalt')
          if i<=1:put(i,H+1,j,'blackstone')
       purpose='Deepened roof and fractured rear hollow chimney, retaining open lower service bays.'
      anchor,observer,steps,count,reachable,pairs=ANCHORS[name]
      need(len(e)==count and not raw.keys()&e.keys() and not edits.keys()&e.keys(),'unexpected exact industrial rear voxel census')
      roots={p[::2] for p in e};r=route_proof(raw,raw|e,x,z,roots,g)
      need(r['oldReachableStances']==r['newReachableStances']==reachable and r['newlyReachableStances']==0 and r['orderedPriorPairsExact']==pairs,'old industrial local reach or route changed')
      d=district(raw_wide,raw_wide|e,anchor,observer,steps);rt=rooted(raw,e)
      if realm=='moltres':
       need(all((x+j,y,z+i) not in raw|e for j in (2,3) for i in (-1,0,1) for y in range(F+12,F+16)),'rear chimney no longer hollow')
      sites[name]={'realm':realm,'centerXZ':[x,z],'narrativePurpose':purpose,'nativeColumns':sorted(roots),
                   'nativeAddedBlocks':len(e),'actualRetainedOverlaps':len(retained),'actualRooting':rt,
                   'materials':dict(Counter(s['Name'] for s in e.values())),'localTopology':r,'actualDistrict':d}
      edits.update(e)
    need(len(edits)==237,'industrial rear total differs')
    return edits,sites

def build(base,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact survey terrace parent')
    g=guard_data(guard,topo);edits,sites=plan(base,g);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
     cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={}
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
     meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
     for n in sorted(rows):
      original=a.read(n);need(h(original)==rows[n]['sha256'],'prior region digest mismatch')
      if n not in by:zip_item(dst,n,original);continue
      packets=records(original);pack=dict(packets);rx,rz=map(int,n[9:-4].split('.'));count=0
      for i,j in by[n].items():
       need(i in packets,'unapproved new native chunk');cx,cz=rx*32+i%32,rz*32+i//32
       opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True)
       before=parse_chunk(payload(packets[i]),cx,cz,**opts);need(not j.keys()&before.keys(),'old native state overwritten')
       after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
       pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'industrial rear codec differs')
       u,v=raw_states(packets[i]),raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'rear raw state additions differ');count+=len(j)
      rr=rebuild(original,pack);need(records(rr)==pack and rr[4096:8192]==original[4096:8192],'native rear region/header differs')
      need(all(pack[i]==packets[i] for i in packets if i not in by[n]),'unrelated rear packet changed')
      rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;zip_item(dst,n,rr)
      proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(rr),'nativeAddedBlocks':count}
     meta['dry_blocks']+=len(edits);rec={'schema':'origins/late-industrial-depth/1','base':BASE,'protectedColumns':GUARDS,'priorTopology':TOPO,'sites':sites,'regions':proof,'actualNativeAddedBlocks':len(edits),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['lateIndustrialDepth']=rec
     zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF rear industrial supports and hollow furnace architecture; no resource, interaction or runtime authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
     for name,s in sites.items():
      x,z=s['centerXZ'];old,new=local(a,x,z),local(b,x,z);ow,nw=wide(a,x,z),wide(b,x,z)
      e={p:k for p,k in edits.items() if abs(p[0]-x)<=27 and abs(p[2]-z)<=27}
      roots={tuple(p) for p in s['nativeColumns']};anchor,observer,steps,*_=ANCHORS[name]
      need(new==old|e and nw==ow|e and rooted(old,e)==s['actualRooting'],'rear native voxel readback differs')
      need(route_proof(old,new,x,z,roots,g)==s['localTopology'] and district(ow,nw,anchor,observer,steps)==s['actualDistrict'],'rear native local or district routes differ')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalAndDistrictNativeProof':True}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
