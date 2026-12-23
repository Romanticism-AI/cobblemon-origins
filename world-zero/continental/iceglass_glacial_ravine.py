"""Rooted native Iceglass ravine backcloth; no new reachable terrain or authority."""
from main_route_rock_relief import *
from main_route_native_side_banks import X0,Z0,rooted,geology,SURFACE
from math import sin,cos
import numpy as np
BASE='e2c7b1f2c7a56ba54519541747c7ceca792c2deccade43251b57167df6c59f3f'
RECEIPT='0db285a2e682df36e47ab8337aa80b9f0acc620de086d36d890c507a2f1e8a66'
TARGET='64b18905cccac9a17e479372e8fde7e43f7ac05a6aaa6e30d336af4fe02fb20e'
X,Z=-1480,-1939
NAME='Iceglass Glacial Ravine'
def plan(base,surface,g):
 need(h(surface.read_bytes())==SURFACE,'wrong native reserve source');owner=np.load(surface)['owner']
 with ZipFile(base) as a:
  r=local(a,X,Z);T={};cache={}
  for x,y,z in r:T[x,z]=max(y,T.get((x,z),-999))
  f=set()
  for j in range(-25,-3):
   left=-16+max(0,-j-20)//2+max(0,j+10);right=12-max(0,-j-20)//2-max(0,j+10)//2
   for i in range(left,right+1):
    x,z=X+i,Z+j
    if (x,z) in T or (x,z) in g or int(owner[z-Z0,x-X0])!=1:continue
    cx,cz=x//16,z//16;n=region(cx,cz)
    if n not in cache:cache[n]=records(a.read(n)) if n in a.namelist() else {}
    if cx%32+32*(cz%32) in cache[n]:f.add((x,z))
  e={};tops={}
  for x,z in sorted(f):
   i,j=x-X,z-Z;Y=107-round((i+7)*.42)+round(1.5*cos(j*.25)+sin(i*.3));tops[x,z]=Y
   for y in range(Y-19,Y+1):e[x,y,z]=geology('articuno',x,y,z,Y,False)
  need(len(f)==305 and len(e)==6100 and not r.keys()&e.keys(),'native ravine census/occupancy differs');rr=rooted(r,e);p=route_proof(r,r|e,X,Z,f,g);need(rr=={'actualNativeFaceContactVoxels':23,'actualRootedVolume':6100} and p['orderedPriorPairsExact']==46225 and p['oldReachableStances']==p['newReachableStances']==1998 and p['newlyReachableStances']==0,'native ravine rooting/topology differs');site={'realm':'articuno','boundsCenterXZ':[X,Z],'nativeNewColumns':[[x,z,tops[x,z]-19,tops[x,z]] for x,z in sorted(f)],'nativeNewBlocks':len(e),'materials':dict(Counter(s['Name'] for s in e.values())),'actualRooting':rr,'localTopology':p,'newGameplaySites':0,'visualApproval':False};return e,{NAME:site}
def emit(base,g,edits,sites,out):
    by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
      cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={}
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
      meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
      for n in sorted(rows):
        original=a.read(n);need(h(original)==rows[n]['sha256'],'prior region digest mismatch')
        if n not in by:zip_item(dst,n,original);continue
        p=records(original);pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));count=0
        for i,j in by[n].items():
          need(i in p,'new bank unexpectedly adds chunk authority');cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True)
          before=parse_chunk(payload(p[i]),cx,cz,**opts);need(not({k[::2] for k in j}&{k[::2] for k in before}),'native ravine writes old occupied column');after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
          pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native ravine codec roundtrip differs')
          u,v=raw_states(p[i]),raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'native ravine raw state additions differ');count+=len(j)
        raw=rebuild(original,pack);need(records(raw)==pack and raw[4096:8192]==original[4096:8192],'native ravine region/header differs');need(all(pack[i]==p[i] for i in p if i not in by[n]),'unrelated native packet changed')
        rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=count;zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(raw),'nativeAddedBlocks':count}
      meta['dry_blocks']+=len(edits);rec={'schema':'origins/iceglass-glacial-ravine/1','base':BASE,'signedReserveFootprint':SURFACE,'protectedColumns':GUARDS,'priorTopology':TOPO,'sites':sites,'regions':proof,'actualNativeNewColumns':305,'actualNativeAddedBlocks':len(edits),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['iceglassGlacialRavine']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF rooted glacial ravine backcloth, no new reachable terrain, no runtime or authority transfer.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
      for name,site in sites.items():
        before,after=local(a,X,Z),local(b,X,Z);f={tuple(v[:2]) for v in site['nativeNewColumns']};chosen={p:v for p,v in edits.items() if p[::2] in f}
        need(after==before|chosen and route_proof(before,after,X,Z,f,g)==site['localTopology'] and rooted(before,chosen)==site['actualRooting'],'actual ravine native readback differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalNativeProof':True}
def build(base,surface,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact industrial geology parent')
    g=guard_data(guard,topo);edits,sites=plan(base,surface,g)
    return emit(base,g,edits,sites,out)
def recover(base,receipt,guard,topo,out):
    """Reproduce an already evidenced exact archive without recovering the full
    reserve raster. Not a means of authoring new reserve-owned terrain."""
    need(h(base.read_bytes())==BASE and h(receipt.read_bytes())==RECEIPT,'wrong exact parent or retained authoring receipt')
    expected=json.loads(receipt.read_bytes());g=guard_data(guard,topo)
    site=expected['sites'][NAME];f=set();e={}
    with ZipFile(base) as a:
      r=local(a,X,Z);occupied={p[::2] for p in r}
      for x,z,lo,hi in site['nativeNewColumns']:
        need((x,z) not in occupied and (x,z) not in g and (x,z) not in f and hi-lo==19,'invalid retained ravine column')
        f.add((x,z))
        for y in range(lo,hi+1):e[x,y,z]=geology('articuno',x,y,z,hi,False)
      need(len(f)==305 and len(e)==6100,'wrong retained ravine census')
      need(dict(Counter(s['Name'] for s in e.values()))==site['materials'] and rooted(r,e)==site['actualRooting'] and route_proof(r,r|e,X,Z,f,g)==site['localTopology'],'retained ravine native source proof differs')
    result=emit(base,g,e,expected['sites'],out)
    if result!=expected or result['archive']!=TARGET:
      out.unlink()
      raise ValueError('retained ravine recovery did not match exact archive and receipt')
    return result
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','surface','guard','topo','out'):p.add_argument(k,type=Path)
    p.add_argument('--recover-exact-receipt',action='store_true',help='treat surface argument as the exact retained authoring receipt; no new authoring')
    args=vars(p.parse_args());replay=args.pop('recover_exact_receipt')
    if replay:args['receipt']=args.pop('surface')
    print(json.dumps((recover if replay else build)(**args),sort_keys=True,indent=2))
