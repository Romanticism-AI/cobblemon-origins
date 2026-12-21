"""Read-only native 1.8.4 default NBT save artifact witness; never a clean-stop or capture authority."""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json,os,re,stat,struct,zlib
from uuid import UUID

_RELEASE='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
MAX_BYTES=24_000_000
MAX_NODES=300_000
EARLY_ROOTS=frozenset('cobblemon:'+x for x in ('geodude','igglybuff','magikarp','pidgey','psyduck','rattata',
    'abra','bergmite','buizel','chingling','cleffa','frillish','hoothoot'))
class Refused(ValueError): pass

def need(ok,why):
    if not ok:raise Refused(why)
@dataclass(frozen=True)
class Scope:
    deployment: UUID
    world: UUID
    reservation: UUID
    origin_boot: UUID
    account: UUID
    specimen: UUID
    species: str
    seal: UUID
    external_manifest_sha256: str
    level_sha256: str
    party_sha256: str
    pc_sha256: str

@dataclass(frozen=True)
class Tag:
    code: int
    value: object
class _NBT:
    def __init__(self,data):self.f=BytesIO(data);self.nodes=0
    def raw(self,n):
        need(0<=n<=MAX_BYTES,'unbounded NBT')
        b=self.f.read(n);need(len(b)==n,'truncated NBT');return b
    def num(self,fmt):return struct.unpack('>'+fmt,self.raw(struct.calcsize('>'+fmt)))[0]
    def string(self):
        raw=self.raw(self.num('H'))
        # Java modified UTF-8 encoding of NUL and UTF-16 surrogate pairs.
        try:return raw.replace(b'\xc0\x80',b'\0').decode('utf-8','surrogatepass').encode('utf-16-be','surrogatepass').decode('utf-16-be','strict')
        except UnicodeError:raise Refused('invalid NBT string') from None
    def value(self,code,depth=0):
        self.nodes+=1;need(depth<=64 and self.nodes<=MAX_NODES,'NBT structural bound exceeded')
        if code in (1,2,3,4,5,6):return Tag(code,self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[code]))
        if code in (7,11,12):
            n=self.num('i');need(0<=n<=MAX_BYTES//{7:1,11:4,12:8}[code],'invalid NBT array')
            return Tag(code,self.raw(n*{7:1,11:4,12:8}[code]))
        if code==8:return Tag(code,self.string())
        if code==9:
            sub=self.num('B');n=self.num('i')
            need(0<=n<=MAX_NODES and (sub!=0 or n==0),'invalid NBT list')
            return Tag(code,(sub,tuple(self.value(sub,depth+1) for _ in range(n))))
        if code==10:
            out={}
            while (sub:=self.num('B')):
                name=self.string();need(name not in out,'duplicate NBT key')
                out[name]=self.value(sub,depth+1)
            return Tag(code,out)
        raise Refused('unsupported NBT tag')
    def root(self):
        need(self.num('B')==10,'invalid NBT root');self.string()
        result=self.value(10).value
        need(not self.f.read(1),'trailing NBT bytes')
        return result
def decode(raw):
    need(type(raw) is bytes and 1<=len(raw)<=MAX_BYTES,'invalid compressed file')
    try:
        decoder=zlib.decompressobj(16+zlib.MAX_WBITS)
        data=decoder.decompress(raw,MAX_BYTES+1)
    except zlib.error:raise Refused('invalid gzip NBT') from None
    need(len(data)<=MAX_BYTES and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'invalid or oversized gzip NBT')
    return _NBT(data).root()

def exact(tag,kind):
    need(isinstance(tag,Tag) and tag.code==kind,'wrong native NBT field type')
    return tag.value
def field(d,k,kind):return exact(d.get(k),kind)
def mon_id(d):
    a=field(d,'UUID',11);need(len(a)==16,'noncanonical native UUID')
    v=UUID(bytes=a);need(v.int!=0,'zero native UUID');return v

def slots(d,limit,metadata=(),required=False):
    rows={}
    for k,v in d.items():
        if k in metadata:continue
        m=re.fullmatch(r'Slot(0|[1-9][0-9]{0,4})',k)
        need(m is not None,'unexpected native slot field')
        i=int(m[1]);need(i<limit,'native slot index out of range')
        rows[i]=exact(v,10)
    if required:need(set(rows)==set(range(len(rows))),'noncanonical backup index')
    return rows

def scan(party,pc,scope):
    need(field(party,'SlotCount',3)==6,'wrong native party capacity')
    count=field(pc,'BoxCount',2);need(1<=count<=333,'wrong native PC capacity')
    need(field(pc,'BoxCountLocked',1) in (0,1),'wrong native box lock')
    need(field(pc,'UnlockedWallpapers',9)[0] in (0,8) and field(pc,'UnseenWallpapers',9)[0] in (0,8),'wrong wallpaper metadata')
    backup=slots(field(pc,'BackupStore',10),10_000,required=True)
    boxes={}
    for name,v in pc.items():
        if name in ('BoxCount','BoxCountLocked','BackupStore','UnlockedWallpapers','UnseenWallpapers'):continue
        m=re.fullmatch(r'Box(0|[1-9][0-9]{0,3})',name)
        need(m is not None,'unexpected native PC field')
        index=int(m[1]);need(index<count,'native box out of range')
        box=exact(v,10);field(box,'BoxWallpaper',8)
        if 'BoxName' in box:field(box,'BoxName',8)
        boxes[index]=slots(box,30,('BoxName','BoxWallpaper'))
    need(set(boxes)==set(range(count)),'missing native PC box')
    seen=set();matches=[]
    for location,rows in [('PARTY',slots(party,6,('SlotCount',))),('BACKUP',backup)]+[('PC',boxes[b]) for b in range(count)]:
        for d in rows.values():
            uid=mon_id(d)
            need(uid not in seen,'duplicate persisted native UUID');seen.add(uid)
            if uid!=scope.specimen:continue
            need(location!='BACKUP','specimen is backup-only')
            need(field(d,'Species',8)==scope.species and field(d,'FormId',8)=='normal','wrong exact species or standard form')
            need(1<=field(d,'Level',3)<=10 and bool(re.fullmatch(r'cobblemon:[a-z][a-z0-9_]{0,63}',field(d,'CaughtBall',8))),'wrong native captured level or ball field')
            if 'PokemonData' in d:
                sub,properties=field(d,'PokemonData',9)
                need(sub in (0,8) and all(x.code==8 for x in properties),'wrong stored custom property shape')
                need(not any(re.search(r'(?i)(?:^|\W)(?:uncatchable|battleclone)(?:$|\W)',x.value) for x in properties),'stored specimen is flagged or ambiguous')
            need(field(d,'PokemonOriginalTrainerType',8)=='PLAYER' and field(d,'PokemonOriginalTrainer',8)==str(scope.account),
                 'wrong original private capture trainer')
            matches.append(location)
    need(len(matches)==1,'exact captured specimen missing or duplicated')
    return matches[0]

def _id(u):return type(u) is UUID and u.int!=0
def _digest(v):return type(v) is str and bool(re.fullmatch(r'[0-9a-f]{64}',v)) and v!='0'*64
def _valid(s):
    need(type(s) is Scope and all(_id(v) for v in (s.deployment,s.world,s.reservation,s.origin_boot,s.account,s.specimen,s.seal))
         and len({s.deployment,s.world,s.reservation,s.origin_boot,s.account,s.specimen,s.seal})==7
         and type(s.species) is str and s.species in EARLY_ROOTS
         and all(_digest(x) for x in (s.external_manifest_sha256,s.level_sha256,s.party_sha256,s.pc_sha256)),
         'invalid independently pinned artifact scope')
def _finger(x):return (x.st_dev,x.st_ino,x.st_mode,x.st_uid,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
def _read(root_fd,parts):
    dirs=[os.dup(root_fd)]
    try:
        for part in parts[:-1]:
            dirs.append(os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=dirs[-1]))
            need(os.fstat(dirs[-1]).st_uid==os.geteuid(),'unsafe artifact directory owner')
        parent=dirs[-1];name=parts[-1]
        if name.endswith('.dat') and name!='level.dat':
            try:os.stat(name+'.temp',dir_fd=parent,follow_symlinks=False)
            except FileNotFoundError:pass
            else:raise Refused('unfinished native temporary save')
        fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
        try:
            before=os.fstat(fd)
            need(stat.S_ISREG(before.st_mode) and before.st_uid==os.geteuid() and before.st_nlink==1
                 and 1<=before.st_size<=MAX_BYTES,'unsafe artifact primary')
            with os.fdopen(os.dup(fd),'rb') as stream:data=stream.read(MAX_BYTES+1)
            need(len(data)==before.st_size and _finger(before)==_finger(os.fstat(fd))
                 and _finger(before)==_finger(os.stat(name,dir_fd=parent,follow_symlinks=False)),'artifact primary changed')
            # Every traversed directory must still refer to the exact original.
            for i,part in enumerate(parts[:-1]):
                actual=os.stat(part,dir_fd=dirs[i],follow_symlinks=False);opened=os.fstat(dirs[i+1])
                need((actual.st_dev,actual.st_ino,actual.st_mode,actual.st_uid)==(opened.st_dev,opened.st_ino,opened.st_mode,opened.st_uid),'artifact directory changed')
            return data,_finger(before)
        finally:os.close(fd)
    finally:
        for fd in dirs:os.close(fd)

def _manifest(scope,raw):
    need(type(raw) is bytes and 1<=len(raw)<=4096 and sha256(raw).hexdigest()==scope.external_manifest_sha256,
         'wrong independently pinned stopped-export manifest')
    expected={'schema':'origins.capture.stopped-export.v1','deployment':str(scope.deployment),'world':str(scope.world),
       'reservation':str(scope.reservation),'originBoot':str(scope.origin_boot),'account':str(scope.account),
       'specimen':str(scope.specimen),'species':scope.species,'seal':str(scope.seal),
       'primarySha256':{'level':scope.level_sha256,'party':scope.party_sha256,'pc':scope.pc_sha256}}
    canonical=(json.dumps(expected,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
    need(raw==canonical,'noncanonical or cross-scope stopped-export manifest')
def inspect(root:Path,scope:Scope,reviewed_manifest:bytes,independently_reviewed_stopped_export:bool):
    """Caller must already possess authentic stopped-export scope and expected digest.
    This does not establish that authority and returns only redacted evidence."""
    _valid(scope);need(independently_reviewed_stopped_export is True,'independent stopped-export review required');_manifest(scope,reviewed_manifest)
    try:
        need(isinstance(root,Path) and root.is_absolute() and root.resolve(strict=True)==root,'canonical private export required')
        before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700
                                 and before.st_uid==os.geteuid(),'private owner-only export required')
        fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            actual=os.fstat(fd);need((before.st_dev,before.st_ino)==(actual.st_dev,actual.st_ino),'export root replaced')
            name=str(scope.account);prefix=name[:2]
            paths=[('level.dat',),('pokemon','playerpartystore',prefix,name+'.dat'),('pokemon','pcstore',prefix,name+'.dat')]
            expected=[scope.level_sha256,scope.party_sha256,scope.pc_sha256]
            need(not any(re.fullmatch(r'level[0-9]+\.dat',name) for name in os.listdir(fd)),'unfinished vanilla temporary level save')
            first=[_read(fd,p) for p in paths]
            need(all(sha256(row[0]).hexdigest()==pin for row,pin in zip(first,expected,strict=True)),'artifact digest mismatch')
            level,party,pc=[decode(row[0]) for row in first]
            need(field(field(level,'Data',10),'DataVersion',3)==3955,'wrong native Minecraft save version')
            location=scan(party,pc,scope)
            # Check exact primary bytes again across all files before issuing evidence.
            second=[_read(fd,p) for p in paths]
            need(not any(re.fullmatch(r'level[0-9]+\.dat',name) for name in os.listdir(fd)),'unfinished vanilla temporary level save')
            need(first==second and root.resolve(strict=True)==root and _finger(root.stat())==_finger(before),'export changed during inspection')
        finally:os.close(fd)
    except OSError:raise Refused('private primary artifact missing or unsafe') from None
    # Scope binds the witness, but identifiers, paths, names and actual stored data never leave memory.
    digest=sha256(json.dumps([_RELEASE,str(scope.deployment),str(scope.world),str(scope.reservation),
      str(scope.origin_boot),str(scope.account),str(scope.specimen),scope.species,str(scope.seal),
      scope.external_manifest_sha256,*expected,location],separators=(',',':')).encode()).hexdigest()
    return {'schema':'origins.capture.primary-artifact-witness.v1','location':location,'witnessSha256':digest,
            'exactPrimaryPair':True,'externalManifestDigestMatched':True,'cleanStopProven':False,
            'nativeRestartProven':False,'captureOrRewardAuthority':False}
