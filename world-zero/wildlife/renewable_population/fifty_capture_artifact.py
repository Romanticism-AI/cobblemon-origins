"""Separate stage33 capture-storage review for all 90 canonical root species.
No catchable managed B, capture activation, reward or storage setter. The
independent capture lane must prove an exact real paid capture and sealed export;
managed ordinary PvW and capture-only specimens cannot alias."""
from dataclasses import dataclass,asdict
from pathlib import Path
from uuid import UUID
from hashlib import sha256
import hmac,json,os,re,stat,sys
from fifty_scope import ARCHIVE,STAGE,PACKSET,POLICY
from reward_outbox import source_book,encoded
NATIVE=Path(__file__).resolve().parents[1]/'native';sys.path.insert(0,str(NATIVE))
from capture_save_artifact import scan,decode,field,_read,_finger,need,Refused
CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2';DOMAIN='ORIGINS/STAGE33/CAPTURE-STORAGE/1'
def hx(v):return type(v) is str and bool(re.fullmatch('[0-9a-f]{64}',v)) and v!='0'*64
@dataclass(frozen=True)
class Scope:
    deployment:UUID;world:UUID;account:UUID;specimen:UUID;entity:UUID;reservation:UUID;origin_boot:UUID;seal:UUID;session:UUID
    family:str;species:str;realm:str;capture_policy:str;paid_capture_proof:str;origin_tick:int;saved_tick:int;level_sha256:str;party_sha256:str;pc_sha256:str
    stage:str=STAGE;archive:str=ARCHIVE;packset:str=PACKSET;slot_policy:str=POLICY;capture_lane:str="DISTINCT_CAPTURE_ONLY"
    def payload(self):
        d=asdict(self);return {k:str(v) if isinstance(v,UUID) else v for k,v in d.items()}
class CapturePolicy:
    def review(self,scope,profile):return False
class CaptureStorage:
    def __init__(self,catalog,authority):
        need(sha256(catalog).hexdigest()==CATALOG and isinstance(authority,CapturePolicy),'exact canonical candidate capture source and separate authority required')
        _,self.profiles,self.rows=source_book(catalog);self.auth=authority
    def verify(self,root,scope,manifest,tag,key):
        need(type(scope) is Scope,'exact immutable capture scope')
        ids=(scope.deployment,scope.world,scope.account,scope.specimen,scope.entity,scope.reservation,scope.origin_boot,scope.seal,scope.session)
        need(all(type(v) is UUID and v.int!=0 for v in ids) and len(set(ids))==len(ids),'native UUID alias')
        need((scope.stage,scope.archive,scope.packset,scope.slot_policy,scope.capture_lane)==(STAGE,ARCHIVE,PACKSET,POLICY,'DISTINCT_CAPTURE_ONLY') and all(hx(getattr(scope,k)) for k in ('capture_policy','paid_capture_proof','level_sha256','party_sha256','pc_sha256')) and type(scope.origin_tick) is int and type(scope.saved_tick) is int and 0<=scope.origin_tick<=scope.saved_tick<=2**63-2,'wrong exact stage33 capture provenance')
        p=self.profiles.get(scope.family);need(p is not None and p.native_id==scope.species and scope.realm in p.realms,'evolved/foreign/noncanonical root capture')
        need(type(key) is bytes and len(key)==32 and any(key) and type(manifest) is bytes and len(manifest)<=8192 and type(tag) is str and hx(tag),'independent stopped-export signature required')
        expected=encoded([DOMAIN,scope.payload()]).encode('ascii');need(manifest==expected and hmac.compare_digest(hmac.digest(key,manifest,'sha256').hex(),tag),'wrong canonical signed stage33 capture export')
        try:approved=self.auth.review(scope,p)
        except Exception as e:raise Refused('native paid capture authority unavailable') from e
        need(approved is True,'candidate species and exact paid original capture are unreviewed')
        try:
            need(isinstance(root,Path) and root.is_absolute() and root.resolve(strict=True)==root,'canonical private export required')
            before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'private export required')
            fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:
                actual=os.fstat(fd);need((actual.st_dev,actual.st_ino)==(before.st_dev,before.st_ino),'export root replaced')
                account=str(scope.account);paths=[('level.dat',),('pokemon','playerpartystore',account[:2],account+'.dat'),('pokemon','pcstore',account[:2],account+'.dat')]
                pins=[scope.level_sha256,scope.party_sha256,scope.pc_sha256];need(not any(re.fullmatch(r'level[0-9]+\.dat',n) for n in os.listdir(fd)),'unfinished native save')
                first=[_read(fd,path) for path in paths];need(all(sha256(v[0]).hexdigest()==pin for v,pin in zip(first,pins,strict=True)),'wrong sealed primary bytes')
                level,party,pc=[decode(v[0]) for v in first];d=field(level,'Data',10);need(field(d,'DataVersion',3)==3955 and field(d,'Time',4)==scope.saved_tick,'not exact native saved world time')
                location=scan(party,pc,scope);second=[_read(fd,path) for path in paths]
                need(first==second and root.resolve(strict=True)==root and _finger(root.stat())==_finger(before),'export changed during review')
            finally:os.close(fd)
        except OSError as e:raise Refused('sealed private native primary artifact unavailable') from e
        digest=sha256(encoded([DOMAIN,scope.payload(),location,sha256(manifest).hexdigest()]).encode()).hexdigest()
        return {'schema':'origins/stage33-capture-primary-witness/1','location':location,'witnessSha256':digest,'exactPrimaryPair':True,'nativeSavedWorldTime':scope.saved_tick,'nativeRestartProven':False,'captureAuthority':False,'rewardAuthority':False,'managedCombatPopulationCaptured':False}
def open_live(*args,**kwargs):raise PermissionError('no native capture or root bond issuance host activated')
