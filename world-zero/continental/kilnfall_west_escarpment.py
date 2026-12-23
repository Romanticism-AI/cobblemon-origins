"""Rooted broad western Kilnfall basalt escarpment, OFF."""
from kilnfall_ash_basin import *
from kilnfall_ash_erosion import sculpt as erosion,C as EC,R as ER
from kilnfall_broad_lobe import sculpt as lobe,C as LC,R as LR,ECO
V4='a55ba20164135a1e794c397fe14fb7e04952eaf36d3801b6ba6b07837938b360'
V5='41f5593a4fe146e934207d73844ddb5525378b156f54a610406b430e64547e8d'
V6='fb1915b3988cb5299528cadbf901aaf0f63f650ae11e851bc526bcd981eefcd5'
C=(-1441,1818);R=50;START=(-1434,101,1832)
def sculpt(r,H,T6,X,Z,protected):
    n=dict(r);shape={};D0=distance_transform_edt(H)
    rows=[(1808,-1447,-1442),(1809,-1450,-1440),(1810,-1451,-1438),(1811,-1451,-1436),(1812,-1451,-1435),(1813,-1451,-1433),(1814,-1451,-1432),(1815,-1450,-1431),(1816,-1450,-1430),(1817,-1449,-1429),(1818,-1448,-1429),(1819,-1447,-1429),(1820,-1446,-1430),(1821,-1445,-1431),(1822,-1444,-1432),(1823,-1442,-1434),(1824,-1441,-1435)]
    for z,a,b in rows:
     for x in range(a,b+1):
      i,j=x-X,z-Z
      if not(0<=i<H.shape[1]and 0<=j<H.shape[0]and H[j,i])or D0[j,i]<6 or (x,z)in protected:continue
      Y=int(T6[j,i]);d=min(x-a,b-x,z-1807,1825-z)
      h=7+min(5,max(0,d)) + (1 if x<-1445 and z<1818 else 0)
      if any((x,q,z)in r for q in range(Y+1,Y+h+1)):continue
      shape[x,z]=(Y,h)
    seen=set();cs=[]
    for p in shape:
     if p in seen:continue
     a={p};q=deque([p]);seen.add(p)
     while q:
      x,z=q.popleft()
      for i,j in D4:
       v=x+i,z+j
       if v in shape and v not in seen:seen.add(v);a.add(v);q.append(v)
     cs.append(a)
    need(sorted(map(len,cs),reverse=True)==[265],'actual broad cliff not one coherent mass')
    # if protection truncates a few isolated cells, exclude them, leave one
    # coherent landform rather than disjoint poles.
    big=max(cs,key=len);shape={p:v for p,v in shape.items()if p in big}
    for(x,z),(Y,h) in shape.items():
     for y in range(Y+1,Y+h+1):
      # Strata follow a tilted geological plane, coherent across columns.
      if y<=Y+2:m='tuff'
      elif y<=107+(z-1810)//6-(x+1442)//12:m='blackstone'
      elif y<=111+(z-1810)//6-(x+1442)//12:m='basalt'
      elif y<Y+h-1:m='smooth_basalt'
      else:m='basalt'
      n[x,y,z]={'Name':'minecraft:'+m}
    # A short overhang aligned to the eastern face; exactly one block
    # protrudes at high altitude, rooted through side to the massive core.
    shelves={}
    for z in range(1812,1819):
     xs=[x for x,k in shape if k==z]
     if not xs:continue
     x=max(xs);Y,h=shape[x,z];xx=x+1
     if(xx,z)in shape or(xx,z)in protected or not H[z-Z,xx-X]or D0[z-Z,xx-X]<6:continue
     if Y+h-2-int(T6[z-Z,xx-X])<5:continue
     for y in range(Y+h-2,Y+h):
      if(xx,y,z)not in n and(x,y,z)in n:shelves[xx,y,z]={'Name':'minecraft:'+('smooth_basalt'if y==Y+h-2 else'basalt')}
    n.update(shelves)
    return n,shape,shelves
def topology(r,n,shape,shelves):
    a=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d,e=distances(a,START),distances(b,START);B={p for p in d if abs(p[0]-C[0])==R or abs(p[2]-C[1])==R}
    need((len(d),len(e),len(B),len(shape),len(shelves))==(7142,6877,236,265,14)and B<=e.keys()and e.keys()<=d.keys(),'actual escarpment local boundaries/new accessible high surface differ')
    s=solids(n);changed=set(shape)|{p[::2]for p in shelves};affected={(x+i,z+j)for x,z in changed for i in(-1,0,1)for j in(-1,0,1)};probes=0
    for x,y,z in e:
        if(x,z)not in affected:continue
        for i,j in D8:
            probes+=1;xx,zz=x+i,z+j
            if(xx,y,zz)in s or(xx,y+1,zz)in s:continue
            need(any((xx,q,zz)in s and s[xx,q,zz]!='minecraft:water'for q in range(y-4,y)),'actual newly accessible escarpment unsafe drop')
    return {'actualPriorLocalReachableStances':len(d),'actualNewLocalReachableStances':len(e),'actualAllPriorLocalBoundaryReachable':len(B),'actualNewlyReachableHighStances':0,'actualCoherentBasaltCliffColumns':len(shape),'actualHighSideRootedOverhangVoxels':len(shelves),'actualAffectedNativeD8Probes':probes,'actualUnsafeFalls':0}
def build(old,parent,prior_v4,prior_v5,prior,surface,guards,topo,ecology,out):
    need(tuple(h(p.read_bytes())for p in(old,parent,prior_v4,prior_v5,prior,surface,ecology))==(OLD,PARENT,V4,V5,V6,SURFACE,ECO),'wrong exact escarpment ancestry or prospect')
    guard=guard_data(guards,topo);H,T,O,ramp,X,Z,*_=kilnplan(old,surface,guard)
    with ZipFile(prior_v4)as a:r4=wide(a,*EC,ER)
    _,ed,_,_=erosion(r4,H,T,X,Z);T5=T.copy()
    for(x,z),v in ed.items():T5[z-Z,x-X]+=v
    with ZipFile(prior_v5)as a:r5=wide(a,*LC,LR)
    _,ld,_,_,protected=lobe(r5,H,T5,X,Z,json.loads(ecology.read_bytes()));T6=T5.copy()
    for(x,z),v in ld.items():T6[z-Z,x-X]+=v
    with ZipFile(parent)as a,ZipFile(prior)as b:hist=wide(a,*C,R);r=wide(b,*C,R)
    n,shape,shelves=sculpt(r,H,T6,X,Z,protected);added=n.keys()-r.keys()
    need(len(added)==2698 and all(n[q]==v for q,v in r.items())and not added&hist.keys()and all(p[::2]not in guard|protected and H[p[2]-Z,p[0]-X]for p in added),'historical/protected/physical prospect footprint touched')
    D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1));seen={p for p in added if any((p[0]+i,p[1]+j,p[2]+k)in r for i,j,k in D6)};queue=deque(seen)
    while queue:
        x,y,z=queue.popleft()
        for i,j,k in D6:
            p=x+i,y+j,z+k
            if p in added and p not in seen:seen.add(p);queue.append(p)
    need(seen==added,'actual escarpment or high overhang detached')
    proof=topology(r,n,shape,shelves);by=defaultdict(lambda:defaultdict(dict))
    for x,y,z in added:cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=n[x,y,z]
    regions={}
    with ZipFile(prior)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for name in sorted(rows):
            orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong actual prior region')
            if name not in by:zip_item(dst,name,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=0
            for idx,ed in by[name].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                src=raw_states(op[idx]);need(all(set(v)=={'Name'}for v in src.values())and not ed.keys()&src.keys(),'unexpected actual new-only palette collision');after={q:v['Name']for q,v in src.items()};after.update({q:v['Name']for q,v in ed.items()})
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need(all(bb.get(q)==v for q,v in src.items())and bb.keys()-src.keys()==ed.keys()and all(bb[q]==v for q,v in ed.items()),'actual native escarpment delta differs');count+=len(ed)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[name]),'unrelated packet/header changed');rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count;zip_item(dst,name,rr);regions[name]={'changedPackets':sorted(by[name]),'sourceRegion':h(orig),'targetRegion':h(rr),'actualAdded':count}
        need(sum(v['actualAdded']for v in regions.values())==2698,'actual addition census differs')
        meta['dry_blocks']+=len(added);record={'schema':'origins/kilnfall-native-west-escarpment/1','base':V6,'actualAddedSixFaceRootedBlocks':len(seen),'actualHistoricalAndProspectStatesUntouched':True,'regions':regions,**proof,'nativeActivation':False,'visualApproval':False}
        meta['composition']['kilnfallWesternEscarpment']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native coherent basalt escarpment and inaccessible rooted side overhang.\n')
    with ZipFile(out)as a:after=wide(a,*C,R)
    need(after==n and topology(r,after,shape,shelves)==proof,'actual post-encoded escarpment geometry/topology differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','prior_v4','prior_v5','prior','surface','guards','topo','ecology','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
