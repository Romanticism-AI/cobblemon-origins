"""Exact dry route graph: sparse multilevel old terrain plus compact one-floor new substrate."""
from array import array
from collections import deque
from hashlib import sha256
from zipfile import ZipFile

from compare_landscape_routes import REGION,ADJ,OFF,load_bits,feet_masks
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk

EMPTY=-32768
OLD='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
PASSABLE={'minecraft:short_grass','minecraft:fern','minecraft:air'}

def require(ok,why):
    if not ok:raise ValueError(why)

class CompactGraph:
    """New terrain is one contiguous solid column per XZ; verify, never assume it."""
    def __init__(self,old,candidate,expected,allow_complex=False):
        self.old=load_bits(old,OLD)
        self.oldfeet=feet_masks(self.old)
        self.new={}
        self.newcomplex=0
        require(sha256(candidate.read_bytes()).hexdigest()==expected,'wrong candidate')
        with ZipFile(old) as base,ZipFile(candidate) as joined:
            prior=set(base.namelist())
            for name in joined.namelist():
                match=REGION.fullmatch(name)
                if not match:continue
                rx,rz=map(int,match.groups())
                existing=records(base.read(name)) if name in prior else {}
                actual=records(joined.read(name))
                require(existing.keys()<=actual.keys(),'candidate removed inherited packet')
                for i,packet in actual.items():
                    if existing.get(i)==packet:continue
                    cx,cz=32*rx+i%32,32*rz+i//32
                    vox=parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
                    current={}
                    for (x,y,z),m in vox.items():
                        if m in PASSABLE:continue
                        p=x+16*cx,z+16*cz
                        current[p]=current.get(p,0)|(1<<(y+OFF))
                    if i in existing:
                        previous={(x,z):self.old[x,z] for z in range(16*cz,16*cz+16) for x in range(16*cx,16*cx+16) if (x,z) in self.old}
                        require(all(current.get(p)==m for p,m in previous.items()),'changed old multilevel column')
                    else:
                        require(not any(p in self.old for p in current),'new packet overlaps old column')
                    for p,m in current.items():
                        if p in self.old:continue
                        height=m.bit_length()-1-OFF
                        bottom=(m&-m).bit_length()-1-OFF
                        if m!=((1<<(height-bottom+1))-1)<<(bottom+OFF):
                            require(allow_complex,'new terrain contains unsupported cavity')
                            # Newly authored groves/overhangs need the exact multilevel
                            # support and headroom mask, never an assumed surface-only step.
                            self.old[p]=m;self.oldfeet[p]=(m<<1)&~m&~(m>>1)
                            self.newcomplex+=1
                            continue
                        chunk=self.new.get((cx,cz))
                        if chunk is None:chunk=self.new[cx,cz]=array('h',[EMPTY])*256
                        at=(p[0]%16)+16*(p[1]%16)
                        require(chunk[at]==EMPTY,'duplicate new coordinate')
                        chunk[at]=height+1
        self.newcount=self.newcomplex+sum(v!=EMPTY for chunk in self.new.values() for v in chunk)

    def newfoot(self,x,z):
        chunk=self.new.get((x//16,z//16))
        return EMPTY if chunk is None else chunk[x%16+16*(z%16)]

    def distances(self,start,targets):
        x,y,z=start
        require(self.oldfeet.get((x,z),0)&(1<<(y+OFF)),'start not inherited verified support')
        q=deque([start]);oldseen={(x,z):1<<(y+OFF)};newseen={}
        # New support occupies exactly one possible foot; old supports use the
        # same multi-level stance, headroom and move rule as the signed graph.
        remaining=set(targets);found={}
        if start in remaining:found[start]=0;remaining.remove(start)
        dist=0
        while q and remaining:
            dist+=1
            for _ in range(len(q)):
                x,y,z=q.popleft();key=x,z;bit=1<<(y+OFF)
                source_mask=self.old.get(key,0)
                for dx,dz in ADJ:
                    nx,nz=x+dx,z+dz;nk=nx,nz
                    target_mask=self.old.get(nk,0)
                    if target_mask:
                        candidates=self.oldfeet[nk]&(bit|(bit<<1)|(bit>>1))&~oldseen.get(nk,0)
                        if source_mask&(bit<<2):candidates&=~(bit<<1)
                        if target_mask&(bit<<1):candidates&=~(bit>>1)
                        if not candidates:continue
                        oldseen[nk]=oldseen.get(nk,0)|candidates
                        while candidates:
                            b=candidates&-candidates;candidates^=b
                            n=(nx,b.bit_length()-1-OFF,nz);q.append(n)
                            if n in remaining:remaining.remove(n);found[n]=dist
                    else:
                        ck=nx//16,nz//16
                        chunk=self.new.get(ck)
                        if chunk is None:continue
                        at=nx%16+16*(nz%16);h=chunk[at]
                        if h==EMPTY or abs(h-y)>1 or (h>y and source_mask&(bit<<2)):continue
                        seen=newseen.get(ck)
                        if seen is None:seen=newseen[ck]=bytearray(256)
                        if seen[at]:continue
                        seen[at]=1;n=(nx,h,nz);q.append(n)
                        if n in remaining:remaining.remove(n);found[n]=dist
        require(not remaining,'unreachable signed waypoint: '+str(sorted(remaining)))
        return found
