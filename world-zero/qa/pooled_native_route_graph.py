"""Bounded-memory, exact native dry graph using interned block-column masks."""
from array import array
from collections import deque
from hashlib import sha256
from zipfile import ZipFile

from compact_realm_access_routes import REGION,ADJ,OFF,PASSABLE,require
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk

class PooledNativeRouteGraph:
    """Save exact native occupancy, but reuse common masks across millions of columns."""
    def __init__(self,archive,expected):
        require(sha256(archive.read_bytes()).hexdigest()==expected,'Unreviewed graph archive')
        self.masks=[0];self.feet=[0];self.chunks={}
        unique={0:0}
        with ZipFile(archive) as z:
            for name in z.namelist():
                match=REGION.fullmatch(name)
                if not match:continue
                rx,rz=map(int,match.groups())
                for i,packet in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,
                                    extra_dry={'moss_block'})
                    masks=[0]*256
                    for (x,y,zz),m in vox.items():
                        if m not in PASSABLE:masks[x+16*zz]|=1<<(y+OFF)
                    ids=array('I')
                    for m in masks:
                        v=unique.get(m)
                        if v is None:
                            v=len(self.masks);unique[m]=v
                            self.masks.append(m);self.feet.append((m<<1)&~m&~(m>>1))
                        ids.append(v)
                    self.chunks[cx,cz]=ids

    def distances(self,start,targets,*,allow_missing=False):
        chunks,feet,masks=self.chunks,self.feet,self.masks
        x,y,z=start
        c=chunks.get((x//16,z//16));at=(x%16)+16*(z%16);bit=1<<(y+OFF)
        require(c is not None and feet[c[at]]&bit,'Starting stance not present')
        q=deque([start]);single={};multi={}
        self.mark(x,z,bit,feet[c[at]],single,multi)
        remain=set(targets)-{start}
        found={start:0} if start in targets else {}
        step=0
        while q and remain:
            step+=1
            for _ in range(len(q)):
                x,y,z=q.popleft();bit=1<<(y+OFF);key=x//16,z//16;at=x%16+16*(z%16)
                up_blocked=masks[chunks[key][at]]&(bit<<2)
                for dx,dz in ADJ:
                    a,b=x+dx,z+dz;k=a//16,b//16;i=a%16+16*(b%16)
                    c=chunks.get(k)
                    if c is None:continue
                    v=c[i];f=feet[v]
                    if not f:continue
                    m=masks[v];arrived=f&(bit|(bit<<1)|(bit>>1))
                    if up_blocked:arrived&=~(bit<<1)
                    if m&(bit<<1):arrived&=~(bit>>1)
                    if not arrived:continue
                    arrived=self.mark(a,b,arrived,f,single,multi)
                    while arrived:
                        n=arrived&-arrived;arrived^=n
                        p=a,n.bit_length()-OFF-1,b
                        q.append(p)
                        if p in remain:remain.remove(p);found[p]=step
        if not allow_missing:
            require(not remain,'unreachable verified waypoint '+str(sorted(remain)))
        return found

    @staticmethod
    def mark(x,z,bit,all_feet,single,multi):
        if all_feet&(all_feet-1):
            p=x,z;old=multi.get(p,0)
            multi[p]=old|bit
            return bit&~old
        k=x//16,z//16;i=x%16+16*(z%16)
        row=single.get(k)
        if row is None:row=single[k]=bytearray(256)
        if row[i]:return 0
        row[i]=1;return bit
