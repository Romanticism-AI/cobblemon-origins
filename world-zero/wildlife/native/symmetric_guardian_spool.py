"""Explicit private file transport reader for fixture review only; no scan or reward."""
import hmac
import os
import re
import stat
from pathlib import Path
from symmetric_guardian_review import ReviewInbox,_run,_time

HEADER=b'ORIGINS-GUARDIAN-MULTI-REVIEW-SPOOL-1'
DISPATCH='ORIGINS-GUARDIAN-MULTI-DISPATCH-1'

def _same(a,b):
    return (a.st_dev,a.st_ino,a.st_mode,a.st_uid,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_uid,b.st_size,b.st_mtime_ns)

def _directory_same(a,b):
    # File publication may update parent size/mtime, but never its identity/owner/mode.
    return (a.st_dev,a.st_ino,a.st_mode,a.st_uid)==(b.st_dev,b.st_ino,b.st_mode,b.st_uid)

def _read_at(dfd,name,owner):
    fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=dfd)
    try:
        a=os.fstat(fd)
        if not stat.S_ISREG(a.st_mode) or stat.S_IMODE(a.st_mode)!=0o600 or a.st_uid!=owner or not 1<=a.st_size<=4300:
            raise ValueError('unsafe retained review file')
        raw=b''
        while len(raw)<4301:
            b=os.read(fd,4301-len(raw))
            if not b:break
            raw+=b
        if len(raw)!=a.st_size or not _same(a,os.fstat(fd)) or not _same(a,os.stat(name,dir_fd=dfd,follow_symlinks=False)):
            raise ValueError('retained review changed')
        return raw
    finally:os.close(fd)

def _decode(raw,key):
    try:header,size,mac,payload=raw.split(b'\n',3)
    except ValueError:raise ValueError('invalid retained review envelope') from None
    if (header!=HEADER or not re.fullmatch(b'[1-9][0-9]{0,3}',size) or int(size)!=len(payload)
            or not 1<=len(payload)<=4096 or not re.fullmatch(b'[a-f0-9]{64}',mac)
            or not hmac.compare_digest(hmac.digest(key,payload,'sha256').hex().encode(),mac)):
        raise ValueError('invalid retained review authentication')
    return payload,mac.decode('ascii')

def read_pair(base,run,key):
    if not isinstance(base,Path) or not base.is_absolute() or base.resolve(strict=True)!=base or not _run(run):
        raise ValueError('canonical private directory and exact run required')
    dfd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        a=os.fstat(dfd)
        if not stat.S_ISDIR(a.st_mode) or stat.S_IMODE(a.st_mode)!=0o700 or not _directory_same(a,os.stat(base,follow_symlinks=False)):
            raise ValueError('unsafe retained directory')
        p=f'guardian-multi-{run}'
        claim=_decode(_read_at(dfd,p+'.dispatch',a.st_uid),key)
        receipt=_decode(_read_at(dfd,p+'.review',a.st_uid),key)
        if not _directory_same(a,os.fstat(dfd)) or not _directory_same(a,os.stat(base,follow_symlinks=False)):
            raise ValueError('retained directory replaced')
        return claim,receipt
    finally:os.close(dfd)

def ingest_spool_fixture(review,base,run,now,*,fixture=False):
    if fixture is not True or not isinstance(review,ReviewInbox):raise PermissionError('explicit fixture review only')
    if not _time(now):return 'rejected'
    try:
        (claim,_),(payload,mac)=read_pair(base,run,review.key)
        packet=review._verified(payload,mac,now)
        if packet is None:return 'rejected'
        r,world,site,battle,first,second,g,gm,s,sm,observed,*_=packet
        p=claim.decode('ascii').split('\n')
        if len(p)!=16 or p[0]!=DISPATCH or p[1:7]!=[run,site,review._key_scope(),review._arena(),first,second]                 or p[9:13]!=[g,gm,s,sm] or r!=run:
            return 'rejected'
        if any(not re.fullmatch('0|[1-9][0-9]{0,10}',v) for v in p[13:16]):return 'rejected'
        expiry,dispatch_epoch,dispatch_tick=map(int,p[13:16])
        if not 0<dispatch_epoch<=observed<expiry:return 'rejected'
        draft=review.db.execute('SELECT payload FROM symmetric_guardian_reservation_draft WHERE run=?',(run,)).fetchone()
        if not draft or not review._draft(run,world,site,first,second,g,gm,s,sm,dispatch_epoch):return 'rejected'
        d=review._draft_values(draft[0])
        if p[7:9]!=d[13:15] or expiry!=int(d[8]) or not int(d[5])<=dispatch_tick<int(d[6]):return 'rejected'
        binding=review.db.execute('SELECT * FROM symmetric_guardian_review_binding WHERE run=?',(run,)).fetchone()
        if binding is None:
            if not review.bind(run,world,site,first,second,g,gm,s,sm,dispatch_epoch):return 'rejected'
        elif binding!=(run,world,site,first,second,g,gm,s,sm,dispatch_epoch):return 'rejected'
        return review.ingest(payload,mac,now)
    except (OSError,ValueError,UnicodeError):return 'rejected'
