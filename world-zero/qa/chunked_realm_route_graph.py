"""Memory-bounded equivalent of CompactGraph's dry-support movement proof.

Retain per-chunk old/complex masks only, calculate feet on demand, and
store visited flags by chunk. No global per-column tuple dictionary.
"""
from array import array
from collections import deque
from hashlib import sha256
from zipfile import ZipFile
from compact_realm_access_routes import OLD, EMPTY, require
from compare_landscape_routes import REGION,ADJ,OFF,PASSABLE
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk

def masks(packet,cx,cz):
    out=[0]*256
    if packet is not None:
        for (x,y,z),m in parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'}).items():
            if m not in PASSABLE:out[x+16*z]|=1<<(y+OFF)
    return out

def feet(mask):return (mask<<1)&~mask&~(mask>>1)
def address(x,z):return (x//16,z//16),x%16+16*(z%16)

class ChunkedGraph:
    def __init__(self,old,candidate,expected,allow_complex=False):
        require(sha256(old.read_bytes()).hexdigest()==OLD,'wrong original')
        require(sha256(candidate.read_bytes()).hexdigest()==expected,'wrong candidate')
        self.complex={};self.surface={};self.newcomplex=0;self.newcount=0
        with ZipFile(old) as base,ZipFile(candidate) as joined:
            prior={n for n in base.namelist() if REGION.fullmatch(n)}
            latter={n for n in joined.namelist() if REGION.fullmatch(n)}
            require(prior<=latter,'prior region removed')
            for name in sorted(latter):
                rx,rz=map(int,REGION.fullmatch(name).groups())
                existing=records(base.read(name)) if name in prior else {}
                actual=records(joined.read(name))
                require(existing.keys()<=actual.keys(),'candidate removed inherited packet')
                for i,packet in actual.items():
                    ck=(32*rx+i%32,32*rz+i//32)
                    previous=masks(existing.get(i),*ck)
                    current=previous if existing.get(i)==packet else masks(packet,*ck)
                    old_columns=[0]*256;new_columns=None
                    for j,(o,n) in enumerate(zip(previous,current)):
                        if o:
                            require(n==o,'changed old multilevel column')
                            old_columns[j]=o
                        elif n:
                            self.newcount+=1
                            high=n.bit_length()-1-OFF;low=(n&-n).bit_length()-1-OFF
                            if n!=((1<<(high-low+1))-1)<<(low+OFF):
                                require(allow_complex,'new terrain contains unsupported cavity')
                                old_columns[j]=n;self.newcomplex+=1
                            else:
                                if new_columns is None:new_columns=array('h',[EMPTY])*256
                                new_columns[j]=high+1
                    if any(old_columns):self.complex[ck]=old_columns
                    if new_columns is not None:self.surface[ck]=new_columns

    def mask(self,x,z):
        ck,j=address(x,z);m=self.complex.get(ck)
        return 0 if m is None else m[j]
    def newfoot(self,x,z):
        ck,j=address(x,z);s=self.surface.get(ck)
        return EMPTY if s is None else s[j]

    def distances(self,start,targets):
        x,y,z=start;require(feet(self.mask(x,z))&(1<<(y+OFF)),'start not inherited verified support')
        sc,j=address(x,z);oldseen={sc:[0]*256};oldseen[sc][j]=1<<(y+OFF)
        newseen={};q=deque([start]);remaining=set(targets);found={};dist=0
        if start in remaining:found[start]=0;remaining.remove(start)
        while q and remaining:
            dist+=1
            for _ in range(len(q)):
                x,y,z=q.popleft();bit=1<<(y+OFF);source_mask=self.mask(x,z)
                for dx,dz in ADJ:
                    nx,nz=x+dx,z+dz;ck,j=address(nx,nz)
                    row=self.complex.get(ck);target_mask=0 if row is None else row[j]
                    if target_mask:
                        visited=oldseen.get(ck)
                        unseen=0 if visited is None else visited[j]
                        candidates=feet(target_mask)&(bit|(bit<<1)|(bit>>1))&~unseen
                        if source_mask&(bit<<2):candidates&=~(bit<<1)
                        if target_mask&(bit<<1):candidates&=~(bit>>1)
                        if not candidates:continue
                        if visited is None:visited=oldseen[ck]=[0]*256
                        visited[j]|=candidates
                        while candidates:
                            b=candidates&-candidates;candidates^=b
                            n=(nx,b.bit_length()-1-OFF,nz);q.append(n)
                            if n in remaining:remaining.remove(n);found[n]=dist
                    else:
                        chunk=self.surface.get(ck)
                        if chunk is None:continue
                        h=chunk[j]
                        if h==EMPTY or abs(h-y)>1 or (h>y and source_mask&(bit<<2)):continue
                        seen=newseen.get(ck)
                        if seen is None:seen=newseen[ck]=bytearray(256)
                        if seen[j]:continue
                        seen[j]=1;n=(nx,h,nz);q.append(n)
                        if n in remaining:remaining.remove(n);found[n]=dist
        require(not remaining,'unreachable signed waypoint: '+str(sorted(remaining)))
        return found
