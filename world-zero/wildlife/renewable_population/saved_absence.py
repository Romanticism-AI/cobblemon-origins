"""Read-only, independently authenticated native save absence. PvW only; no signer."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import hmac,json,os,re,stat,struct,zlib,sys
from cadence import NativeAuthority,Receipt,Scope,_digest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'native'))
from capture_save_artifact import _NBT,exact,field,decode,need,Refused,_finger
DOMAIN='ORIGINS-RENEWABLE-SAVE-FLUSH-V1'
MANIFEST='ORIGINS-RENEWABLE-STOPPED-WORLD-EXPORT-V1'
KIND='NATIVE_TERMINAL_SAVE_ABSENCE'
MAX_REGION=256*1024*1024
MAX_NBT=24_000_000
@dataclass(frozen=True)
class SnapshotInput:
    root:Path
    flush:bytes
    manifest:bytes
    tag:bytes

def canonical(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii')
def hex64(v):return type(v) is str and bool(re.fullmatch('[0-9a-f]{64}',v))
def hex32(v):return type(v) is str and bool(re.fullmatch('[0-9a-f]{32}',v)) and v!='0'*32
def read(root,rel,limit):
    p=root/rel
    need(p.resolve(strict=True)==p,'unsafe snapshot path')
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        before=os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_uid==os.geteuid() and before.st_nlink==1 and 0<before.st_size<=limit,'unsafe snapshot file')
        with os.fdopen(os.dup(fd),'rb') as f:data=f.read(limit+1)
        need(len(data)==before.st_size and _finger(before)==_finger(os.fstat(fd))==_finger(p.lstat()),'snapshot file changed')
        return data
    finally:os.close(fd)
def roster(root):
    out=set()
    for d,dirs,files in os.walk(root,followlinks=False):
        p=Path(d)
        need(p.resolve(strict=True)==p and p.stat().st_uid==os.geteuid(),'unsafe snapshot directory')
        for n in dirs:need(not (p/n).is_symlink(),'snapshot directory symlink')
        if p.name!='entities':continue
        need(not dirs,'unexpected entity subdirectory')
        for n in files:
            need(bool(re.fullmatch(r'r\.-?[0-9]+\.-?[0-9]+\.mca',n)),'unknown/external entity region file')
            out.add((p/n).relative_to(root).as_posix())
    need(1<=len(out)<=4096,'missing or unbounded native entity roster')
    return out
def raw_nbt(raw,kind):
    if kind==3:return raw
    need(kind in (1,2),'unsupported native compression')
    d=zlib.decompressobj(31 if kind==1 else 15)
    v=d.decompress(raw,MAX_NBT+1)
    need(len(v)<=MAX_NBT and d.eof and not d.unused_data and not d.unconsumed_tail,'bad compressed entity NBT')
    return v
def alias_scan(t,aliases):
    if t.code==11:need(t.value not in aliases,'old entity/Pokemon alias in saved NBT')
    elif t.code==10:
        for child in t.value.values():alias_scan(child,aliases)
    elif t.code==9:
        for child in t.value[1]:alias_scan(child,aliases)
def entity(t,aliases):
    d=exact(t,10);need(len(field(d,'UUID',11))==16,'wrong native entity UUID')
    id_=field(d,'id',8)
    if id_=='cobblemon:pokemon':
        if 'Pokemon' in d:need(len(field(field(d,'Pokemon',10),'UUID',11))==16,'wrong native Pokemon UUID')
        elif 'Tethering' in d:need(len(field(field(d,'Tethering',10),'UUID',11))==16,'wrong native tether UUID')
        else:raise Refused('unknown stock Pokemon save shape')
    alias_scan(t,aliases)
    if 'Passengers' in d:
        sub,items=field(d,'Passengers',9);need(sub in (0,10),'wrong native passenger list')
        for q in items:entity(q,aliases)
def region_scan(raw,name,aliases):
    need(len(raw)>=8192 and len(raw)%4096==0,'invalid entity region sector length')
    rx,rz=map(int,Path(name).name[2:-4].split('.'));used={0,1};chunks=0;count=0
    for i in range(1024):
        v=int.from_bytes(raw[4*i:4*i+4],'big')
        if not v:continue
        start,n=v>>8,v&255
        need(start>=2 and n>0 and start+n<=len(raw)//4096,'invalid region allocation')
        sectors=set(range(start,start+n));need(not used&sectors,'overlapping region allocation');used|=sectors
        off=start*4096;length=int.from_bytes(raw[off:off+4],'big')
        need(1<length<=n*4096-4,'wrong entity record length')
        root=_NBT(raw_nbt(raw[off+5:off+4+length],raw[off+4])).root()
        need(field(root,'DataVersion',3)==3955 and field(root,'Position',11)==struct.pack('>ii',rx*32+i%32,rz*32+i//32),'wrong native entity chunk version/location')
        sub,rows=field(root,'Entities',9);need(sub in (0,10) and (sub==10 or not rows),'wrong native entity list')
        for q in rows:entity(q,aliases)
        chunks+=1;count+=len(rows)
    return chunks,count
class SavedAbsenceAuthority(NativeAuthority):
    _scope_type=Scope
    _domain=DOMAIN
    _manifest=MANIFEST
    _kind=KIND
    _online=False
    def __init__(self,flush_key,snapshot_key,*,delegate=None):
        if any(type(k) is not bytes or len(k)!=32 for k in (flush_key,snapshot_key)) or flush_key==snapshot_key:raise ValueError('two independent save authority keys required')
        if delegate is not None and not isinstance(delegate,NativeAuthority):raise ValueError('wrong delegate')
        self._flush=flush_key;self._snapshot=snapshot_key;self._delegate=delegate
    def review(self,kind,scope,expected,opaque):
        if kind!=KIND:return self._delegate.review(kind,scope,expected,opaque) if self._delegate else None
        if type(scope) is not self._scope_type:return None
        try:return self._verify(scope,expected,opaque)
        except (ValueError,TypeError,KeyError,OSError,UnicodeError,OverflowError,zlib.error,struct.error):return None
    def _verify(self,scope,e,x):
        need(type(x) is SnapshotInput and e['reason']=='NATIVE_PVW_DEFEAT','wrong opaque save or terminal type')
        need(type(x.manifest) is bytes and 0<len(x.manifest)<2_000_000 and type(x.tag) is bytes and hmac.compare_digest(hmac.digest(self._snapshot,x.manifest,'sha256'),x.tag),'wrong independent snapshot seal')
        m=json.loads(x.manifest);need(canonical(m)==x.manifest and set(m)==({'schema','scope','flush','fields','levelSha256','entityRegions'}|({'liveSource'} if self._online else set())),'wrong snapshot manifest')
        need(m['schema']==self._manifest and m['scope']==scope.fields() and hex64(m['levelSha256']),'wrong exact export scope')
        f=m['fields'];need(set(f)=={'slot','generation','entity','pokemon','terminal_serial','terminal_tick','reason','saved_tick','boot'},'wrong flush fields')
        for name in ('slot','generation','entity','pokemon','terminal_serial','reason','saved_tick'):need(f[name]==e[name],'wrong terminal/flush identity')
        need(all(hex32(f[n]) for n in ('entity','pokemon','boot')) and hex64(f['terminal_serial']) and type(f['terminal_tick']) is int and type(f['saved_tick']) is int and 0<=f['terminal_tick']<f['saved_tick']<=e['now'],'wrong flush clock')
        need(f['boot'] not in (m['scope']['deployment'],m['scope']['world']),'invalid boot alias')
        ctx=_digest(['NATIVE_SAVE_FLUSH',scope.fields(),f]);serial=sha256((self._domain+'\x00'+ctx).encode()).hexdigest()
        body='\t'.join((self._domain,serial,ctx,str(f['saved_tick']))).encode()
        need(type(x.flush) is bytes and hmac.compare_digest(body+b'\t'+hmac.digest(self._flush,body,'sha256').hex().encode()+b'\n',x.flush) and m['flush']==serial,'wrong actual native flush receipt')
        root=x.root;need(type(root) is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'wrong canonical snapshot root')
        before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'private snapshot root required')
        files=roster(root);regions=m['entityRegions'];need(type(regions) is dict and set(regions)==files and all(hex64(x) for x in regions.values()),'snapshot entity roster mismatch')
        raw=read(root,'level.dat',MAX_NBT);need(sha256(raw).hexdigest()==m['levelSha256'],'wrong level save bytes')
        data=field(decode(raw),'Data',10)
        need(field(data,'DataVersion',3)==3955 and field(data,'Time',4)==f['saved_tick'],'wrong saved world clock/version')
        aliases={bytes.fromhex(f[n]) for n in ('entity','pokemon')};total=0
        for n in sorted(files):
            raw=read(root,n,MAX_REGION);need(sha256(raw).hexdigest()==regions[n],'wrong entity region bytes')
            chunks,_=region_scan(raw,n,aliases);total+=chunks
        need(total>0 and roster(root)==files and _finger(before)==_finger(root.stat()),'empty or changed export')
        # One immutable receipt per independently sealed snapshot/actual flush/context.
        context=_digest([self._kind,scope.fields(),dict(e)])
        return Receipt(sha256((self._manifest+'\x00'+serial+'\x00'+sha256(x.manifest).hexdigest()+'\x00'+context).encode()).hexdigest(),context)
