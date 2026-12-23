"""Exact actual native gate and settling works D8 body safety, OFF."""
from verify_kilnfall_native_boundary import CAND
from kilnfall_ash_basin import *
def proof(candidate,old,surface,guards,topo):
    need(h(candidate.read_bytes())==CAND and h(old.read_bytes())==OLD,'exact candidate or original differs')
    H,T,O,ramp,X,Z,extra,links=kilnplan(old,surface,guard_data(guards,topo));start=(-1370,108,1918)
    results={}
    with ZipFile(candidate)as a:
        for key,center,R0,areas in [('Gate',CENTER,R,[]),('SettlingWorks',(-1390,1860),120,[(-1400,1840,18),(-1412,1879,5),(-1389,1867,5),(-1433,1829,5),(-1415,1812,5),(-1380,1832,5),(-1440,1803,5),(-1425,1781,5)])]:
            raw=wide(a,*center,R0);s=solids(raw);ng=native_dry_graph(s);d=distances(ng,start);probes=0;high=[];affected={(x+i,z+j)for x,y,z in extra for i in(-1,0,1)for j in(-1,0,1)}
            for x,y,z in d:
                if abs(x-center[0])>=R0 or abs(z-center[1])>=R0:continue
                if key=='Gate':
                    i,j=x-X,z-Z
                    if (x,z)not in affected and not(0<=i<H.shape[1]and 0<=j<H.shape[0]and H[j,i]):continue
                elif not any(abs(x-cx)<=r0 and abs(z-cz)<=r0 for cx,cz,r0 in areas):continue
                i,j=x-X,z-Z
                if key=='SettlingWorks' and H[j,i]and y>int(T[j,i])+1:high.append((x,y,z))
                for i,j in D8:
                    probes+=1;xx,zz=x+i,z+j
                    if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
                    need(any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)),'actual accessible body unsafe '+str((key,x,y,z,i,j)))
            results[key]={'actualReachableStances':len(d),'actualAffectedD8Probes':probes,'actualUnsafeFalls':0,'actualReachableAboveFloorStances':sorted(high)}
    return {'schema':'origins/kilnfall-actual-local-gate-settling-safety/1','archive':CAND,'groups':results,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('candidate','old','surface','guards','topo'):p.add_argument(k,type=Path)
    print(json.dumps(proof(**vars(p.parse_args())),sort_keys=True,indent=2))
