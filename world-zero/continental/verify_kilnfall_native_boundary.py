"""Independent full native floor, support and inherited-perimeter audit."""
from kilnfall_ash_basin import *
from collections import defaultdict,deque
CAND='09aadb011aa5f92e9399a75eaa9b65c75854cf90f9297440cc3ad6becd940add'
V2='ead20485acc42ab74ee467123eb22c55a017fa9b34b40df823f90a2dc1f11ef6'
V3='c5eb2d54c5b88a6439b952f18555d540c541a3d32a437d883ec0e3f434f5e3da'
V4='a55ba20164135a1e794c397fe14fb7e04952eaf36d3801b6ba6b07837938b360'
V5='41f5593a4fe146e934207d73844ddb5525378b156f54a610406b430e64547e8d'
V6='fb1915b3988cb5299528cadbf901aaf0f63f650ae11e851bc526bcd981eefcd5'
V7='171ded9458a7d158fc3e749c95d86c459b7057a22a46f9ee2567a5444affe109'
def audit(old,parent,after,surface,guards,topo,prior=None,prior_ribs=None,prior_erosion=None,prior_lobe=None,ecology=None,prior_escarpment=None):
    scope=h(after.read_bytes());need(tuple(h(p.read_bytes())for p in(old,parent,surface))==(OLD,PARENT,SURFACE)and scope in(CAND,V2,V3,V4,V5,V6,V7),'wrong exact Kilnfall archive scope')
    g=guard_data(guards,topo);H,T,O,ramp,X,Z,extra,links=kilnplan(old,surface,g);witnesses,gaps=foundations(parent,H,T,O,X,Z,extra,g)
    need(not witnesses and gaps==0,'unexpected old native foundation diagnostic')
    if scope in(V2,V3,V4,V5,V6,V7):
        from kilnfall_settling_works import sculpt,C,R
        need(prior is not None and h(prior.read_bytes())==CAND,'exact V1 source required for V2 full audit')
        with ZipFile(prior)as a:r=wide(a,*C,R)
        _,oldart,art=sculpt(r,H,T,X,Z)
        need(oldart<=extra.keys(),'V1 architecture outside exact extra corpus')
        for q in oldart:del extra[q]
        extra.update({q:v['Name']for q,v in art.items()})
    if scope in(V3,V4,V5,V6,V7):
        from kilnfall_gate_shoulders import POSTS
        for x,z,k in POSTS:
            Y=int(O[z-Z,x-X]);need(ramp[z-Z,x-X]==Y,'unexpected shoulder ramp base')
            for y in range(Y+1,Y+k+1):extra[x,y,z]='minecraft:polished_blackstone_bricks'if y<Y+k else'minecraft:cracked_polished_blackstone_bricks'
    ground_overrides={}
    if scope in(V4,V5,V6,V7):
        from kilnfall_fracture_ribs import sculpt,C,R
        need(prior_ribs is not None and h(prior_ribs.read_bytes())==V3,'exact V3 ribs parent required')
        with ZipFile(prior_ribs)as a:r=wide(a,*C,R)
        new,changed,rock=sculpt(r,H,T,X,Z)
        for q,v in new.items():
            if r.get(q)==v:continue
            if q in r:ground_overrides[q]=v['Name']
            else:extra[q]=v['Name']
    T0=T.copy();rr_local={}
    if scope in(V5,V6,V7):
        from kilnfall_ash_erosion import sculpt,C,R
        need(prior_erosion is not None and h(prior_erosion.read_bytes())==V4,'exact V4 erosion parent required')
        with ZipFile(prior_erosion)as a:r=wide(a,*C,R)
        new,delta,paint,changed=sculpt(r,H,T,X,Z)
        for (x,z),v in delta.items():T[z-Z,x-X]+=v
        for q,v in new.items():
            if r.get(q)!=v:ground_overrides[q]=v['Name']
        with ZipFile(after)as a:rr_local=solids(wide(a,*C,R))
    if scope in(V6,V7):
        from kilnfall_broad_lobe import sculpt,C,R,ECO
        need(prior_lobe is not None and ecology is not None and h(prior_lobe.read_bytes())==V5 and h(ecology.read_bytes())==ECO,'exact V5 native lobe parent/ecology required')
        with ZipFile(prior_lobe)as a:r=wide(a,*C,R)
        new,delta,paint,changed,protected=sculpt(r,H,T,X,Z,json.loads(ecology.read_bytes()))
        for(x,z),v in delta.items():T[z-Z,x-X]+=v
        for q,v in new.items():
            if r.get(q)!=v:ground_overrides[q]=v['Name']
        with ZipFile(after)as a:rr_local=solids(wide(a,*C,R))
    if scope==V7:
        from kilnfall_west_escarpment import sculpt,C,R
        need(prior_escarpment is not None and h(prior_escarpment.read_bytes())==V6,'exact V6 escarpment parent required')
        with ZipFile(prior_escarpment)as a:r=wide(a,*C,R)
        new,shape,shelves=sculpt(r,H,T,X,Z,protected)
        extra.update({q:v['Name']for q,v in new.items()if q not in r})
    jobs=defaultdict(set);boundary=set()
    for j,i in np.argwhere(H):
        x,z=int(i+X),int(j+Z);jobs[region(x//16,z//16)].add(x//16%32+32*(z//16%32))
        for a,b in D8:
            if not H[j+b,i+a]and O[j+b,i+a]!=-999:boundary.add((x+a,z+b))
    for x,z in boundary:jobs[region(x//16,z//16)].add(x//16%32+32*(z//16%32))
    actualExtra=set();cols={};admitted=np.zeros(H.shape,bool);above=np.zeros(H.shape,bool);ground=0;hist=0
    with ZipFile(after)as c,ZipFile(parent)as p:
        for n,indices in sorted(jobs.items()):
            rr=records(c.read(n));oldr=records(p.read(n));rx,rz=map(int,n[9:-4].split('.'))
            for idx in sorted(indices):
                a=raw_states(rr[idx]);prior=raw_states(oldr[idx])if idx in oldr else {}
                need(all(a.get(q)==v for q,v in prior.items()),'historical raw changed');hist+=len(prior)
                cx,cz=rx*32+idx%32,rz*32+idx//32;local=defaultdict(dict)
                for(x,y,z),s in a.items():local[x+cx*16,z+cz*16][y]=s['Name']
                for(x,z),ys in local.items():
                    i,j=x-X,z-Z
                    if 0<=i<H.shape[1]and 0<=j<H.shape[0]and H[j,i]:
                        Y=int(T[j,i]);Y0=int(T0[j,i]);need(all(ys.get(q)==ground_overrides.get((x,q,z),material(x,q,z,Y0))for q in range(Y0-19,Y+1))and not any(q<Y0-19 for q in ys),'actual new native column not exact');ground+=20+Y-Y0
                        admitted[j,i]=all(ys.get(q,'minecraft:air')in AIR for q in(Y+1,Y+2));above[j,i]=ys.get(Y+3,'minecraft:air')in AIR
                        for q in ys:
                            if q>Y:actualExtra.add((x,q,z));need(extra.get((x,q,z))==ys[q],'actual unknown architecture state')
                        if any((x+a,z+b)in boundary for a,b in D8):cols[x,z]=ys
                    elif (x,z)in boundary or any((x,q,z)in extra for q in ys):
                        cols[x,z]=ys
                        for q in ys:
                            if(x,q,z)in extra:actualExtra.add((x,q,z));need(extra[x,q,z]==ys[q],'actual old rim state incorrect')
    need(ground==100843*20+(231 if scope==V5 else 1336 if scope in(V6,V7)else 0) and actualExtra==set(extra),'actual native new ground/extra census differs')
    def stands(ys):
        s={q:v for q,v in ys.items()if v not in AIR};return {q+1 for q,v in s.items()if v!='minecraft:water'and q+1 not in s and q+2 not in s}
    edges=set();diag=set()
    for(x,z),ys in cols.items():
        if (x,z)in boundary or not H[z-Z,x-X]:continue
        for a,b in D8:
            if(x+a,z+b)not in boundary:continue
            for y in stands(ys):
                for q in stands(cols[x+a,z+b]):
                    if abs(y-q)<=1:(edges if(a,b)in D4 else diag).add(((x,y,z),(x+a,q,z+b)))
    need(edges=={tuple(map(tuple,v))for v in links},'actual native cardinal perimeter contact differs')
    need(all(-1383<=p[0]<=-1369 and 1904<=p[2]<=1911 and 1904<=q[2]<=1911 for p,q in diag),'actual diagonal perimeter contact outside gate')
    seeds={(p[0]-X,p[2]-Z)for p,q in edges if admitted[p[2]-Z,p[0]-X]};seen=set(seeds);queue=deque(seeds)
    while queue:
        i,j=queue.popleft();Y=int(T[j,i])
        for a,b in D4:
            ii,jj=i+a,j+b;Q=int(T[jj,ii])
            if(ii,jj)in seen or not admitted[jj,ii]or abs(Q-Y)>1:continue
            if (Q==Y+1 and not above[j,i])or(Q==Y-1 and not above[jj,ii]):continue
            seen.add((ii,jj));queue.append((ii,jj))
    probes=0;unsafe=[]
    for i,j in seen:
        Y=int(T[j,i])
        for a,b in D8:
            ii,jj=i+a,j+b;probes+=1
            if H[jj,ii]:
                if int(T[jj,ii])<Y-3:need(scope in(V5,V6,V7)and any(rr_local.get((ii+X,q,jj+Z),'minecraft:air')not in AIR|{'minecraft:water'}for q in range(Y-3,Y+3)),'actual new terrain D8 interval unsafe')
            elif not any(v not in AIR|{'minecraft:water'}and Y-3<=q<=Y+2 for q,v in cols[ii+X,jj+Z].items()):unsafe.append((i+X,Y,j+Z,a,b))
    need(not unsafe,'strict actual physical old rim support failure '+str(unsafe[:20]))
    roots=set()
    for x,y,z in actualExtra:
        for a,b,c in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            xx,yy,zz=x+a,y+b,z+c;ii,jj=xx-X,zz-Z
            if 0<=ii<H.shape[1]and 0<=jj<H.shape[0]:
                if H[jj,ii]and int(T0[jj,ii])-19<=yy<=int(T[jj,ii]):roots.add((x,y,z))
                elif not H[jj,ii]and O[jj,ii]!=-999 and yy==int(O[jj,ii]):roots.add((x,y,z))
    reached=set(roots);queue=deque(roots)
    while queue:
        x,y,z=queue.popleft()
        for a,b,c in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            p=x+a,y+b,z+c
            if p in actualExtra and p not in reached:reached.add(p);queue.append(p)
    need(reached==actualExtra,'detached actual structure')
    return {'schema':'origins/kilnfall-actual-native-whole-basin/1','archive':scope,'actualNativeGroundBlocks':ground,'actualIndependentHistoricalRawStates':hist,'actualAllNativeExtraBlocksRooted':len(reached),'actualAllNativeD4BoundaryContacts':sorted(edges),'actualAllNativeDiagonalBoundaryContacts':sorted(diag),'actualFullNativeFloorStances':int(admitted.sum()),'actualFullNativeFloorConnectedStances':len(seen),'actualNativeFloorDisconnectedStances':int(admitted.sum())-len(seen),'actualStrictD8Probes':probes,'actualStrictD8Unsafe':0,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','after','surface','guards','topo'):p.add_argument(k,type=Path)
    p.add_argument('--prior',type=Path);p.add_argument('--prior-ribs',type=Path);p.add_argument('--prior-erosion',type=Path);p.add_argument('--prior-lobe',type=Path);p.add_argument('--ecology',type=Path);p.add_argument('--prior-escarpment',type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
