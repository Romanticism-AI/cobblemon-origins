"""Private, read-only finite scenario singles evidence; never canonical progress."""
from hashlib import sha256
import hmac,os,re,stat
from pathlib import Path
from late_guardian_stage_review_reader import STAGES,LATER,ident,need,number,stage_manifest
from symmetric_guardian_spool import _directory_same,_read_at
OLD_MAP='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
SOLO_OLD_PIN='9f0776ea64c6d14f9237a7126ff4c5a960b17e99d61cd0837b9c279d758542c8'
SOLO_LATE_PIN='7f328a93d56c186a7149e34cbd1acaa2f75dd57520d50f464c2bd23d2bd098f4'
def _decode(raw,key):
    lines=raw.split(b'\n')
    need(len(lines)>3 and lines[-1]==b'' and re.fullmatch(b'[a-f0-9]{64}',lines[-2]) is not None,'invalid signed solo envelope')
    payload=b'\n'.join(lines[:-2]);need(hmac.compare_digest(hmac.digest(key,payload,'sha256').hex().encode(),lines[-2]),'bad solo review MAC')
    return payload,payload.decode('ascii').split('\n')
def read_limited_solo(base,run,stage,key,review_key_pin,now):
    need(isinstance(base,Path) and base.is_absolute() and base.resolve(strict=True)==base and isinstance(run,str) and re.fullmatch('[a-f0-9]{32}',run) is not None,'exact private run required')
    need(isinstance(key,bytes) and len(key)>=32 and isinstance(review_key_pin,str) and hmac.compare_digest(sha256(key).hexdigest(),review_key_pin) and type(now) is int and now>0,'exact review key/time required')
    if stage is None:
        map_pin,geom,stage_suffix=OLD_MAP,SOLO_OLD_PIN,[]
        domain='ORIGINS-REEDGLASS-LIMITED-SOLO-SCENARIO-'
    else:
        p=stage_manifest(stage)
        map_pin,geom,stage_suffix=LATER,SOLO_LATE_PIN,['|'.join((stage,p['stageArchiveSha256'],p['packsetSha256']))]
        domain='ORIGINS-REEDGLASS-LIMITED-SOLO-SCENARIO-LATE-STAGE-'
    geo=Path(__file__).resolve().parents[2]/"encounters/native_pair"/("reedglass-canonical-solo-02c.json" if stage is None else "reedglass-canonical-solo-31db.json")
    need(sha256(geo.read_bytes()).hexdigest()==geom,"changed exact solo geometry manifest")
    dfd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        a=os.fstat(dfd)
        need(stat.S_ISDIR(a.st_mode) and stat.S_IMODE(a.st_mode)==0o700 and _directory_same(a,os.stat(base,follow_symlinks=False)),'unsafe retained solo directory')
        _,d=_decode(_read_at(dfd,f'reedglass-solo-{run}.dispatch',a.st_uid),key)
        receipt,r=_decode(_read_at(dfd,f'reedglass-solo-limited-scenario-{run}.review',a.st_uid),key)
        need(_directory_same(a,os.fstat(dfd)) and _directory_same(a,os.stat(base,follow_symlinks=False)),'replaced retained directory')
    finally:os.close(dfd)
    n=7+len(stage_suffix)
    need(len(d)==n+3 and len(r)==n+5 and d[0]==domain+'DISPATCH-1' and r[0]==domain+'REVIEW-1' and d[1:n]==r[1:n],'wrong review domain or changed claim')
    need(d[2:5]==[run,map_pin,geom] and d[6:n]==['F003:tackle:5']+stage_suffix,'crossed map/stage or scenario')
    ids=[ident(v) for v in d[5].split(',')];ident(d[1]);battle=ident(r[n]);need(len(ids)==5 and len(set(ids+[d[1],battle]))==7,'alias native UUID')
    expiry,dispatched,tick=(number(v,allow_zero=i==2) for i,v in enumerate(d[n:]))
    observed_tick,observed=number(r[n+1],True),number(r[n+2])
    need(dispatched<=observed<expiry and observed<=now and observed_tick>=tick and expiry-dispatched<=900 and 0<number(r[n+3])<=2**31-1 and r[n+4]=='review-only-no-canonical-guardian-receipt','inconsistent terminal time or marker')
    return dict(schema='origins/limited-solo-native-guardian-review-readonly/1',run=run,stage=stage,mapGeometrySha256=map_pin,
                soloManifestSha256=geom,player=ids[0],originalPokemon=ids[1],clonePokemon=ids[2],guardianEntity=ids[3],guardianPokemon=ids[4],battle=battle,
                observed=observed,worldTick=observed_tick,directDamage=number(r[n+3]),receiptSha256=sha256(receipt).hexdigest(),readOnly=True,canonicalProgression=False,reward=False)

def read_original_solo(base,run,stage,key,review_key_pin,now):
    """Read stock singles review only; explicit separate from finite clone."""
    need(isinstance(base,Path) and base.is_absolute() and base.resolve(strict=True)==base and isinstance(run,str) and re.fullmatch('[0-9a-f]{32}',run) is not None,'exact private run required')
    need(isinstance(key,bytes) and len(key)>=32 and isinstance(review_key_pin,str) and hmac.compare_digest(sha256(key).hexdigest(),review_key_pin) and type(now) is int and now>0,'exact review key/time required')
    if stage is None:
        map_pin,geom,suffix=OLD_MAP,SOLO_OLD_PIN,[]
        domain='ORIGINS-REEDGLASS-SOLO-'
    else:
        p=stage_manifest(stage);map_pin,geom,suffix=LATER,SOLO_LATE_PIN,['|'.join((stage,p['stageArchiveSha256'],p['packsetSha256']))]
        domain='ORIGINS-REEDGLASS-SOLO-LATE-STAGE-'
    geo=Path(__file__).resolve().parents[2]/"encounters/native_pair"/("reedglass-canonical-solo-02c.json" if stage is None else "reedglass-canonical-solo-31db.json")
    need(sha256(geo.read_bytes()).hexdigest()==geom,"changed exact solo geometry manifest")
    dfd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        a=os.fstat(dfd)
        need(stat.S_ISDIR(a.st_mode) and stat.S_IMODE(a.st_mode)==0o700 and _directory_same(a,os.stat(base,follow_symlinks=False)),'unsafe retained solo directory')
        _,d=_decode(_read_at(dfd,f'reedglass-solo-{run}.dispatch',a.st_uid),key)
        receipt,r=_decode(_read_at(dfd,f'reedglass-solo-{run}.review',a.st_uid),key)
        need(_directory_same(a,os.fstat(dfd)) and _directory_same(a,os.stat(base,follow_symlinks=False)),'replaced retained directory')
    finally:os.close(dfd)
    n=5+len(suffix)
    need(len(d)==n+7 and len(r)==n+9 and d[0]==domain+'DISPATCH-1' and r[0]==domain+'REVIEW-1' and d[1:n]==r[1:n],'wrong review domain or changed claim')
    need(d[2:n]==[run,map_pin,geom]+suffix and d[n:n+4]==r[n+1:n+5],'crossed map/stage or native roster')
    ids=[ident(v) for v in d[n:n+4]];ident(d[1]);battle=ident(r[n]);need(len(set(ids+[d[1],battle]))==6,'alias native UUID')
    expiry,dispatched,tick=(number(v,allow_zero=i==2) for i,v in enumerate(d[n+4:]))
    observed_tick,observed=number(r[n+5],True),number(r[n+6])
    need(dispatched<=observed<expiry and observed<=now and observed_tick>=tick and expiry-dispatched<=900 and 0<number(r[n+7])<=2**31-1 and r[n+8]=='review-only-no-reward','inconsistent terminal time or marker')
    return dict(schema='origins/original-solo-native-guardian-review-readonly/1',run=run,stage=stage,mapGeometrySha256=map_pin,
                soloManifestSha256=geom,player=ids[0],originalPokemon=ids[1],guardianEntity=ids[2],guardianPokemon=ids[3],battle=battle,
                dispatched=dispatched,dispatchWorldTick=tick,observed=observed,worldTick=observed_tick,directDamage=number(r[n+7]),receiptSha256=sha256(receipt).hexdigest(),readOnly=True,canonicalProgression=False,reward=False)
