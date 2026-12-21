"""Exactly named private Stage33 event transport; no scanning or minting."""
import json,os,re,stat
from pathlib import Path
from native_stage33_scheduler import NativeStage33Scheduler,EVENT_DOMAIN,FAMILY,hexid,need
HEADER=b'ORIGINS-NATIVE-STAGE33-EVENT-SPOOL-1'
def _identity(x):return (x.st_dev,x.st_ino,x.st_uid,x.st_mode)
def _same_file(x,y):return _identity(x)==_identity(y) and (x.st_size,x.st_mtime_ns,x.st_ctime_ns)==(y.st_size,y.st_mtime_ns,y.st_ctime_ns)
def read(base,event):
    hexid(event)
    need(isinstance(base,Path) and base.is_absolute() and base.resolve(strict=True)==base,'canonical private native event directory')
    dfd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        d=os.fstat(dfd);need(stat.S_ISDIR(d.st_mode) and stat.S_IMODE(d.st_mode)==0o700 and _identity(d)==_identity(os.stat(base,follow_symlinks=False)),'unsafe private native spool')
        name=f'native33-event-{event}.review'
        fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=dfd)
        try:
            a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_uid==d.st_uid and 1<=a.st_size<=4300,'unsafe native event file')
            data=b''
            while len(data)<4301:
                b=os.read(fd,4301-len(data))
                if not b:break
                data+=b
            need(len(data)==a.st_size and _same_file(a,os.fstat(fd)) and _same_file(a,os.stat(name,dir_fd=dfd,follow_symlinks=False)),'changed native event file')
        finally:os.close(fd)
        need(_identity(d)==_identity(os.fstat(dfd))==_identity(os.stat(base,follow_symlinks=False)),'replaced native event directory')
    finally:os.close(dfd)
    header,purpose,size,mac,raw=data.split(b'\n',4)
    need(header==HEADER and re.fullmatch(b'[1-9][0-9]{0,3}',size) is not None and int(size)==len(raw)<=4096 and re.fullmatch(b'[a-f0-9]{64}',mac) is not None,'invalid native event transport')
    p=purpose.decode('ascii');need(p in FAMILY,'unknown native event purpose')
    v=json.loads(raw)
    need(isinstance(v,list) and len(v)==2 and v[0]==EVENT_DOMAIN and isinstance(v[1],dict) and v[1].get('event')==event,'wrong exact event file identity')
    return raw,mac.decode('ascii'),p
def ingest_exact(scheduler,base,event,now):
    if not isinstance(scheduler,NativeStage33Scheduler) or scheduler.fixture is not False:raise PermissionError('exact nonfixture native scheduler only')
    try:return scheduler.ingest(*read(base,event),now)
    except (ValueError,KeyError,TypeError,UnicodeError,OSError):return 'rejected'
