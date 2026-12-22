"""Exactly named private Stage33 event transport; no scanning or minting."""
import hmac,json,os,re,stat
from pathlib import Path
from native_stage33_scheduler import NativeStage33Scheduler,EVENT_DOMAIN,FAMILY,hexid,need,canonical,digest
HEADER=b'ORIGINS-NATIVE-STAGE33-EVENT-SPOOL-1'
def _identity(x):return (x.st_dev,x.st_ino,x.st_uid,x.st_mode)
def _same_file(x,y):return _identity(x)==_identity(y) and (x.st_size,x.st_mtime_ns,x.st_ctime_ns)==(y.st_size,y.st_mtime_ns,y.st_ctime_ns)
def _read_named(base,name):
    need(isinstance(base,Path) and base.is_absolute() and base.resolve(strict=True)==base,'canonical private native event directory')
    dfd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        d=os.fstat(dfd);need(stat.S_ISDIR(d.st_mode) and stat.S_IMODE(d.st_mode)==0o700 and _identity(d)==_identity(os.stat(base,follow_symlinks=False)),'unsafe private native spool')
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
    return data
def read(base,event):
    hexid(event);data=_read_named(base,f'native33-event-{event}.review')
    header,purpose,size,mac,raw=data.split(b'\n',4)
    need(header==HEADER and re.fullmatch(b'[1-9][0-9]{0,3}',size) is not None and int(size)==len(raw)<=4096 and re.fullmatch(b'[a-f0-9]{64}',mac) is not None,'invalid native event transport')
    p=purpose.decode('ascii');need(p in FAMILY,'unknown native event purpose')
    v=json.loads(raw)
    need(isinstance(v,list) and len(v)==2 and v[0]==EVENT_DOMAIN and isinstance(v[1],dict) and v[1].get('event')==event,'wrong exact event file identity')
    return raw,mac.decode('ascii'),p
def verify_solo_guardian_evidence(scheduler,base,event,packet):
    data=_read_named(base,f'native33-guardian-evidence-{event}.review')
    header,size,mac,raw=data.split(b'\n',3)
    need(header==b'ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-SPOOL-1' and re.fullmatch(b'[1-9][0-9]{0,3}',size) is not None and int(size)==len(raw)<=4096 and
         re.fullmatch(b'[a-f0-9]{64}',mac) is not None and hmac.compare_digest(hmac.digest(scheduler.event_keys['guardian'],raw,'sha256').hex().encode(),mac),'wrong native solo evidence envelope')
    v=json.loads(raw);need(canonical(v)==raw and len(v)==3 and v[0]=='ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-V1','wrong canonical native solo evidence')
    direct,native=v[1:];p=packet['payload'];scope=packet['scope'];actor=packet['actor']
    need(len(direct)==9 and direct[:3]==['ORIGINS-STAGE33-NATIVE-SOLO-DIRECT-HP-V1',scope,packet['run']] and
         direct[4:7]==[p['battle'],p['leads'][0],p['guardianPokemon']] and digest(canonical(direct))==p['directContributionProofSha'],'wrong original solo direct proof')
    site=direct[3];manifest='de02eab6d7ef39d49552aac3a0bfcef01fe82feaffbb6a40be8721f6580f1016' if site=='reedglass' else 'db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3'
    need(site in ('reedglass','moraine','cinderline','iceglass','fulgar','blackglass') and len(native)==13 and
         native[:5]==['ORIGINS-STAGE33-NATIVE-SOLO-POST-CLOSE-V1',scope,packet['run'],site,manifest] and
         isinstance(native[5],str) and re.fullmatch('[0-9a-f]{64}',native[5]) is not None and
         native[6:]==[p['battle'],actor,packet['session'],p['guardianEntity'],p['guardianPokemon'],packet['observed'],p['directContributionProofSha']] and
         digest(canonical(native))==packet['nativeProofSha'],'wrong exact native solo post-close proof')
    hits=direct[8];need(isinstance(hits,list) and 1<=len(hits)<=1024 and type(direct[7]) is int and direct[7]>0,'missing positive direct hit data')
    total=0;last=0
    for hit in hits:
        need(isinstance(hit,list) and len(hit)==4,'invalid native HP hit')
        turn,move,before,after=hit
        need(type(turn) is int and turn>=max(1,last) and isinstance(move,str) and re.fullmatch('[a-z0-9_]{1,40}',move) is not None and type(before) is int and type(after) is int and before>after>=0,'invalid native direct HP reduction')
        total+=before-after;last=turn
    need(total==direct[7] and total<=2**31-1,'wrong native direct damage sum')
    need(scheduler.db.execute('SELECT dungeon FROM runs WHERE id=?',(packet['run'],)).fetchone()==(site,),'wrong canonical original solo site')
def verify_pair_guardian_evidence(scheduler,base,event,packet,now):
    data=_read_named(base,f'native33-guardian-evidence-{event}.review')
    header,size,mac,raw=data.split(b'\n',3)
    need(header==b'ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-SPOOL-1' and re.fullmatch(b'[1-9][0-9]{0,3}',size) is not None and int(size)==len(raw)<=4096 and
         re.fullmatch(b'[a-f0-9]{64}',mac) is not None and hmac.compare_digest(hmac.digest(scheduler.event_keys['guardian'],raw,'sha256').hex().encode(),mac),'wrong native pair evidence envelope')
    v=json.loads(raw);need(canonical(v)==raw and len(v)==3 and v[0]=='ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-V1','wrong canonical native pair evidence')
    direct,native=v[1:];p=packet['payload'];scope=packet['scope'];roster=scheduler._roster(packet['run'],now)
    need(roster is not None and len(roster)==2 and p['participants']==[x['actor'] for x in roster] and p['leads']==[x['lead'] for x in roster] and
         packet['actor']==roster[0]['actor'] and packet['session']==roster[0]['session'],'lost original ordered pair')
    need(len(direct)==12 and direct[:3]==['ORIGINS-STAGE33-NATIVE-PAIR-DIRECT-HP-V1',scope,packet['run']] and
         direct[4:9]==[p['battle'],*p['leads'],p['guardianPokemon'],p['supportPokemon']] and digest(canonical(direct))==p['directContributionProofSha'],'wrong original pair direct proof')
    site=direct[3];manifest='cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d'
    need(site in ('moraine','cinderline','iceglass','fulgar','blackglass','whiteout','thunderhead','ashencrown') and len(native)==19 and
         native[:5]==['ORIGINS-STAGE33-NATIVE-PAIR-POST-CLOSE-V1',scope,packet['run'],site,manifest] and
         isinstance(native[5],str) and re.fullmatch('[0-9a-f]{64}',native[5]) is not None and
         native[6:16]==[p['battle'],roster[0]['actor'],roster[0]['session'],roster[1]['actor'],roster[1]['session'],
                        p['guardianEntity'],p['guardianPokemon'],p['supportEntity'],p['supportPokemon'],packet['observed']] and
         all(type(x) is int and x>=0 for x in native[16:18]) and native[18]==p['directContributionProofSha'] and digest(canonical(native))==packet['nativeProofSha'],'wrong exact native pair post-close proof')
    changes=direct[11];need(isinstance(changes,list) and 1<=len(changes)<=2048,'missing positive pair contributions')
    modes={'first':set(),'second':set()};last=0
    for c in changes:
        need(isinstance(c,list) and len(c)==7,'invalid native pair change')
        kind,who,target,move,turn,before,after=c
        need(who in modes and type(turn) is int and turn>=max(1,last) and isinstance(move,str) and re.fullmatch('[a-z0-9_]{1,40}',move) is not None and type(before) is int and type(after) is int and min(before,after)>=0,'invalid native pair HP data')
        if kind=='attack':need(target in ('guardian','support') and before>after,'invalid opposing HP damage')
        elif kind=='heal':need(target==('second' if who=='first' else 'first') and after>before>0,'invalid genuine ally heal')
        else:raise ValueError('unknown native contribution')
        modes[who].add(kind);last=turn
    need(all(modes.values()) and any('attack' in x for x in modes.values()),'both original contributors required')
    expected=['both' if len(modes[k])==2 else next(iter(modes[k])) for k in ('first','second')]
    need(direct[9:11]==expected,'changed native contribution modes')
    need(scheduler.db.execute('SELECT dungeon FROM runs WHERE id=?',(packet['run'],)).fetchone()==(site,),'wrong canonical original pair site')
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
            if len(packet['payload']['participants'])==1:verify_solo_guardian_evidence(scheduler,base,event,packet)
            else:verify_pair_guardian_evidence(scheduler,base,event,packet,now)
        elif packet.get('kind')=='egg':return scheduler.ingest(raw,mac,purpose,now,egg_evidence=read_egg_evidence(base,event))
        elif packet.get('kind')=='return':return scheduler.ingest(raw,mac,purpose,now,return_evidence=read_return_evidence(base,event))
        return scheduler.ingest(raw,mac,purpose,now)
    except (ValueError,KeyError,TypeError,UnicodeError,OSError):return 'rejected'
