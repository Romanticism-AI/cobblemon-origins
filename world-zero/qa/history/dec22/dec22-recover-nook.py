from pathlib import Path
import os
from zipfile import ZipFile
from hashlib import sha256
import json
import regional_cook_expansion as e
from stormfern_usable_repair_reserve import js
O=Path(os.environ['ORIGINS_RECOVERED']);L=Path(os.environ['ORIGINS_TERRAIN_LINEAGE'])
with ZipFile(O/'cook-expansion.zip') as z:orig=json.loads(z.read('origins-regional-cook-expansion.json'))['sourceEvidence']
for p in [L/'ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip',L/'terrace.zip',L/'ORIGINS-Continental-Geometry.zip',L/'wet72-early-landmarks.zip']:
    try:
        x=json.loads(json.dumps(orig));r=x['realms']['3'];old=e.SITES[-1];new=e.RELOCATED_SITES[-1];s=(e.ORIGINALS[3],*(x for x in e.RELOCATED_SITES if x.realm==3))
        n,_=e.native_area(p.read_bytes(),e.AREAS[3]);a={k:v for t in s for k,v in e.footprint(t).items()};before=n;after=n|a
        points=[tuple(new.stand) if tuple(t)==old.stand else tuple(t) for t in r['allMeasuredPoints']]
        oldpairs=e.dry_pairs(3,before,points);newpairs=e.dry_pairs(3,after,points)
        r['newDryStanceDetours']=[[a,b,d,f] for (a,b,d),(c,dd,f) in zip(oldpairs,newpairs) if d!=f]
        r['dryDistancePairs']=newpairs;r['allMeasuredPoints']=points
        host=new.host
        r['sites'][-1]={'key':new.key,'label':new.label,'host':host,'stand':new.stand,'expected':list(e.expected(new).items()),'footprint':list(e.footprint(new).items()),'ecologicalIndicator':sum(1 for dx in range(-2,3) for dz in range(-2,3) if 0<abs(dx)+abs(dz)<=3 and n.get((host[0]+dx,host[1]+1,host[2]+dz)) in {'basalt','blackstone','smooth_basalt','tuff','cobbled_deepslate'})}
        x['relocation']=e.RELOCATION
        raw=e.compile_expansion(x,relocated=True);h=sha256(raw).hexdigest();print(p.name,h,flush=True)
        if h=='70ac330b5d5fd4388191be525df99697c6a62169d9d1de1b7735187ad1e95c84':(O/'nook-expansion.zip').write_bytes(raw);break
    except Exception as err:print(p.name,err,flush=True)
