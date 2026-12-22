"""Exactly named private Stage33 event transport; no scanning or minting."""
import hmac,json,os,re,stat
from pathlib import Path
from native_stage33_scheduler import NativeStage33Scheduler,EVENT_DOMAIN,FAMILY,hexid,need,canonical,digest
from stage33_guardian_evidence import MAX_GUARDIAN_EVIDENCE
HEADER=b'ORIGINS-NATIVE-STAGE33-EVENT-SPOOL-1'
def _identity(x):return (x.st_dev,x.st_ino,x.st_uid,x.st_mode)
def _same_file(x,y):return _identity(x)==_identity(y) and (x.st_size,x.st_mtime_ns,x.st_ctime_ns)==(y.st_size,y.st_mtime_ns,y.st_ctime_ns)
def _read_named(base,name,limit=4300):
    need(limit in (4300,MAX_GUARDIAN_EVIDENCE+256),'invalid private transport bound')
    need(isinstance(base,Path) and base.is_absolute() and base.resolve(strict=True)==base,'canonical private native event directory')
    dfd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        d=os.fstat(dfd);need(stat.S_ISDIR(d.st_mode) and stat.S_IMODE(d.st_mode)==0o700 and _identity(d)==_identity(os.stat(base,follow_symlinks=False)),'unsafe private native spool')
        fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=dfd)
        try:
            a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_uid==d.st_uid and 1<=a.st_size<=limit,'unsafe native event file')
            data=b''
            while len(data)<limit+1:
                b=os.read(fd,min(65536,limit+1-len(data)))
                if not b:break
                data+=b
            need(len(data)==a.st_size and _same_file(a,os.fstat(fd)) and _same_file(a,os.stat(name,dir_fd=dfd,follow_symlinks=False)),'changed native event file')
        finally:os.close(fd)
        need(_identity(d)==_identity(os.fstat(dfd))==_identity(os.stat(base,follow_symlinks=False)),'replaced native event directory')
    finally:os.close(dfd)
    return data
def read(base,event):
    hexid(event);data=_read_named(base,f'native33-event-{event}.review')
    header,purpose,size,mac,raw=data.split(b'\n',4)
    need(header==HEADER and re.fullmatch(b'[1-9][0-9]{0,3}',size) is not None and int(size)==len(raw)<=4096 and re.fullmatch(b'[a-f0-9]{64}',mac) is not None,'invalid native event transport')
    p=purpose.decode('ascii');need(p in FAMILY,'unknown native event purpose')
    v=json.loads(raw)
    need(isinstance(v,list) and len(v)==2 and v[0]==EVENT_DOMAIN and isinstance(v[1],dict) and v[1].get('event')==event,'wrong exact event file identity')
    return raw,mac.decode('ascii'),p
def read_guardian_evidence(base,event,participants):
    data=_read_named(base,f'native33-guardian-evidence-{event}.review',MAX_GUARDIAN_EVIDENCE+256)
    header,size,mac,raw=data.split(b'\n',3)
    expected=b'ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-SPOOL-1' if participants==1 else b'ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-SPOOL-1'
    need(participants in (1,2) and header==expected and re.fullmatch(b'[1-9][0-9]{0,5}',size) is not None and int(size)==len(raw)<=MAX_GUARDIAN_EVIDENCE and
         re.fullmatch(b'[a-f0-9]{64}',mac) is not None,'wrong native guardian evidence envelope')
    return raw,mac.decode('ascii')
def read_return_evidence(base,event):
    data=_read_named(base,f'native33-return-evidence-{event}.review')
    header,size,mac,raw=data.split(b'\n',3)
    need(header==b'ORIGINS-STAGE33-RETURN-EVIDENCE-SPOOL-1' and re.fullmatch(b'[1-9][0-9]{0,3}',size) is not None and int(size)==len(raw)<=4096 and
         re.fullmatch(b'[a-f0-9]{64}',mac) is not None,'wrong exact native return evidence envelope')
    return raw,mac.decode('ascii')
def read_egg_evidence(base,event):
    data=_read_named(base,f'native33-egg-evidence-{event}.review')
    header,size,mac,raw=data.split(b'\n',3)
    need(header==b'ORIGINS-STAGE33-EGG-EVIDENCE-SPOOL-1' and re.fullmatch(b'[1-9][0-9]{0,3}',size) is not None and int(size)==len(raw)<=4096 and
         re.fullmatch(b'[a-f0-9]{64}',mac) is not None,'wrong exact native egg evidence envelope')
    return raw,mac.decode('ascii')
def ingest_exact(scheduler,base,event,now):
    if not isinstance(scheduler,NativeStage33Scheduler) or scheduler.fixture is not False:raise PermissionError('exact nonfixture native scheduler only')
    try:
        raw,mac,purpose=read(base,event);packet=json.loads(raw)[1]
        if packet.get('kind')=='guardian':
            return scheduler.ingest(raw,mac,purpose,now,guardian_evidence=read_guardian_evidence(base,event,len(packet['payload']['participants'])))
        elif packet.get('kind')=='egg':return scheduler.ingest(raw,mac,purpose,now,egg_evidence=read_egg_evidence(base,event))
        elif packet.get('kind')=='return':return scheduler.ingest(raw,mac,purpose,now,return_evidence=read_return_evidence(base,event))
        return scheduler.ingest(raw,mac,purpose,now)
    except (ValueError,KeyError,TypeError,UnicodeError,OSError):return 'rejected'
