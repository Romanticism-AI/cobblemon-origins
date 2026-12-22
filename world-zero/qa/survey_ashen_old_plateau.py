"""Direct original native old Ashen Crown plateau survey; actual no protected columns."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
import numpy as np,json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need,region
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
GUARDS='d48c70b2ae1f1e77ba83bdb2457aa14fbd7552fee0ce7b37119da23d117fc460'
def survey(old,guards,out):
    need((h(old.read_bytes()),h(guards.read_bytes()))==(OLD,GUARDS),'wrong exact old Ashen survey source');X,Z=-30,1975;W,H=340,320;T=np.full((H,W),-999,np.int16);B=np.full((H,W),999,np.int16);C=np.zeros((H,W),np.int16)
    with ZipFile(old) as a:
        cache={}
        for x0 in range(X//16,(X+W-1)//16+1):
            for z0 in range(Z//16,(Z+H-1)//16+1):
                n=region(x0,z0)
                if n not in a.namelist():continue
                if n not in cache:cache[n]=records(a.read(n))
                p=cache[n].get(x0%32+32*(z0%32))
                if not p:continue
                for (x,y,z),s in raw_states(p).items():
                    x+=x0*16-X;z+=z0*16-Z
                    if 0<=x<W and 0<=z<H and s['Name']!='minecraft:water':T[z,x]=max(T[z,x],y);B[z,x]=min(B[z,x],y);C[z,x]+=1
    F=(T!=-999)&(C>=7)
    for x,z in json.loads(guards.read_bytes())['columns']:
        if 0<=x-X<W and 0<=z-Z<H:F[z-Z,x-X]=False
    np.savez_compressed(out,height=T,bottom=B,solidCount=C,eligible=F,offset=np.array([X,Z]))
    return {'actualOldSolidColumns':int((T!=-999).sum()),'actualEligibleColumns':int(F.sum()),'surveySha256':h(out.read_bytes()),'runtimeActivated':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','guards','out'):p.add_argument(k,type=Path)
    print(json.dumps(survey(**vars(p.parse_args())),sort_keys=True,indent=2))
