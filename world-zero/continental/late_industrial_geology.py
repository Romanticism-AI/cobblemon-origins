"""Hand-banded exposed industrial district backcloths; material-only OFF review."""
from main_route_rock_relief import *
BASE='e85695635b42cbfcbb39cc98ebeaa51be62e9d12761d763e482fe9e4f0f87996'
SITES={'Iceglass Glacial Fracture':('articuno',(-1480,132,-1939),1812),'Fulgar Rainward Ridge':('zapdos',(2315,96,251),979),'Blackglass Furnace Escarpment':('moltres',(-1153,122,2128),1192)}
NATURAL={'minecraft:'+k for k in 'andesite stone tuff calcite basalt smooth_basalt moss_block blackstone'.split()}
def plan(base,g):
 from offline_anvil import LATE_COLD_SHORE_POOLS,macro_pool_columns
 g=g|{(X+i,Z+j) for spec in LATE_COLD_SHORE_POOLS for X,Z in macro_pool_columns(spec) for i in (-1,0,1) for j in (-1,0,1)}
 edits={};sites={}
 with ZipFile(base) as a:
  for name,(realm,(x,_,z),expected) in SITES.items():
   r=local(a,x,z);surface={};e={}
   for X,Y,Z in r:surface[X,Z]=max(Y,surface.get((X,Z),-999))
   for (X,Y,Z),s in r.items():
    dx,dz=X-x,Z-z
    if (X,Z) in g or set(s)!={'Name'} or s['Name'] not in NATURAL:continue
    if realm=='articuno':zone=((dx+12)/14)**2+((dz-15)/12)**2<=1 or ((dx-16)/11)**2+((dz-19)/8)**2<=1
    elif realm=='zapdos':zone=((dx-17)/10)**2+((dz+2)/22)**2<=1
    else:zone=((dx-16)/11)**2+((dz+1)/23)**2<=1
    if not zone:continue
    above=(X,Y+1,Z) not in r;face=any((X+ux,Y,Z+uz) not in r for ux,uz in ((1,0),(-1,0),(0,1),(0,-1)))
    if not(above or face) or Y<surface[X,Z]-8:continue
    if realm=='articuno':
     level=Y+dx//5-dz//7
     if above and (Y>=135 or (dz>17 and (dx+dz)%11>=4)):m='snow_block'
     elif level%13 in (1,2,3):m='calcite'
     elif level%13 in (4,5):m='tuff'
     else:m='andesite' if level%13>8 else 'stone'
    elif realm=='zapdos':
     lv=Y-dz//6+dx//7
     if above and Y>=101 and lv%9 in (1,2,3,4):m='moss_block'
     elif lv%11 in (1,2):m='tuff'
     elif lv%11 in (3,4,5):m='stone'
     else:m='andesite'
    else:
     lv=Y+dx//5+dz//7
     if lv%12 in (1,2,3):m='smooth_basalt'
     elif lv%12 in (4,5,6,7):m='basalt'
     else:m='blackstone'
    ss={'Name':'minecraft:'+m}
    if ss!=s:e[X,Y,Z]=ss
   u=r|e;before=native_dry_graph(solids(r));after=native_dry_graph(solids(u));need(len(e)==expected and before==after,'native exposed stratum census/topology differs');need(r.keys()==u.keys() and not any(p[::2] in g for p in e),'native occupancy/guard differs');sites[name]={'realm':realm,'centerXZ':[x,z],'recoloredNativeFullBlocks':len(e),'affectedNativeColumns':len({p[::2] for p in e}),'priorDryAdjacencyStancesExact':len(before),'sourceMaterials':dict(Counter(r[p]['Name'] for p in e)),'targetMaterials':dict(Counter(s['Name'] for s in e.values()))};edits.update(e)
 need(len(edits)==3983,'stratigraphy census differs');return edits,sites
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
          before=parse_chunk(payload(p[i]),cx,cz,**opts);need(j.keys()<=before.keys(),'native geology source absent');after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
          pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native industrial codec roundtrip differs')
          u,v=raw_states(p[i]),raw_states(pack[i]);need(u.keys()==v.keys() and {k for k in u if u[k]!=v[k]}==j.keys() and all(v[k]==s for k,s in j.items()),'native geology raw changes differ');count+=len(j)
        raw=rebuild(original,pack);need(records(raw)==pack and raw[4096:8192]==original[4096:8192],'native industrial region/header differs');need(all(pack[i]==p[i] for i in p if i not in by[n]),'unrelated industrial packet changed')
        rows[n]['sha256']=h(raw);zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(raw),'nativeRecoloredBlocks':count}
      rec={'schema':'origins/late-industrial-geology/1','base':BASE,'protectedColumns':GUARDS,'priorTopology':TOPO,'sites':sites,'regions':proof,'actualNativeRecoloredBlocks':len(edits),'paidMaterialAuthority':False,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['lateIndustrialGeology']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF industrial exposed material stratigraphy, no quests, resource or runtime authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
      for name,(realm,(x,_,z),expected) in SITES.items():
        before,after=local(a,x,z),local(b,x,z);chosen={p:s for p,s in edits.items() if abs(p[0]-x)<=27 and abs(p[2]-z)<=27}
        need(after==before|chosen and native_dry_graph(solids(before))==native_dry_graph(solids(after)),'actual native geology postwrite differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalNativeProof':True}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
