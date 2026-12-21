"""Explicit read-only Stage31/32 native review transport; no scheduler or grants."""
from hashlib import sha256
import hmac,json,re,sys,uuid
from pathlib import Path
from symmetric_guardian_spool import read_pair
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'encounters/native_pair'))
from verify_31db_stage_packset_installation import STAGES,ARENA,LATER,canonical_packs
STAGE_MANIFESTS={'31':'37f1216218834065caac7540c9370413df6ddbf91f6acbd0a1d9d487591016f3',
                 '32':'b339064d260ac8c82e20cc78676d0cd14c1e145114230ab2429959208abaa6d3'}
SITES={'moraine','cinderline','iceglass','fulgar','blackglass','whiteout','thunderhead','ashencrown'}
def need(ok,label):
    if not ok:raise ValueError(label)
def ident(v):
    u=uuid.UUID(v);need(u.int!=0 and str(u)==v,'noncanonical native UUID');return v
def number(v,allow_zero=False):
    need(re.fullmatch('0|[1-9][0-9]{0,18}' if allow_zero else '[1-9][0-9]{0,18}',v) is not None,'noncanonical native number')
    return int(v)
def stage_manifest(stage):
    need(stage in STAGES,'explicit late stage required')
    f=ROOT/'encounters/native_pair'/f'31db-stage{stage}-packset-preflight.json'
    raw=f.read_bytes();need(sha256(raw).hexdigest()==STAGE_MANIFESTS[stage],'changed exact stage proof')
    p=json.loads(raw);need(p['packsetSha256']==STAGES[stage]['packset']==canonical_packs(p['packs']) and
                            p['stageArchiveSha256']==STAGES[stage]['archive'] and p['mapGeometrySha256']==LATER and p['arenaManifestSha256']==ARENA and
                            p['signed'] is p['operatorAuthority'] is p['activation'] is False,'wrong unsigned stage manifest')
    return p
def unwrap(payload,stage,kind):
    p=STAGES[stage]
    try:header,code,archive,packset,inner=payload.decode('ascii').split('\n',4)
    except (ValueError,UnicodeError):raise ValueError('invalid late stage domain') from None
    need(header==f'ORIGINS-GUARDIAN-MULTI-LATE-STAGE-{kind}-1' and code==stage and archive==p['archive'] and packset==p['packset'],
         'same-map other stage or bare old receipt refused')
    return inner.split('\n')
def verify_readonly_pair(base,run,stage,key,review_key_pin,now):
    """Requires independent exact review key pin and stage; never calls an
    inbox or scheduler. Native operator approval is not issued by this parser."""
    need(type(now) is int and now>0 and isinstance(key,bytes) and len(key)>=32 and isinstance(review_key_pin,str) and
         hmac.compare_digest(sha256(key).hexdigest(),review_key_pin),'exact stage review key required')
    p=stage_manifest(stage)
    need(isinstance(run,str) and re.fullmatch('[0-9a-f]{32}',run) is not None,'explicit canonical run required')
    (claim,_),(receipt,_)=read_pair(base,run,key)
    d=unwrap(claim,stage,'DISPATCH');r=unwrap(receipt,stage,'REVIEW')
    need(len(d)==16 and d[0]=='ORIGINS-GUARDIAN-MULTI-DISPATCH-1' and d[1]==run and d[2] in SITES and d[3:5]==[LATER,ARENA],
         'wrong late dispatch scope')
    need(len(r)==18 and r[0]=='ORIGINS-GUARDIAN-MULTI-FULL-MAP-REVIEW-1' and r[1:4]==[run,'minecraft:overworld',d[2]] and r[16:18]==[LATER,ARENA],
         'wrong late review scope')
    for v in d[5:13]+r[4:11]:ident(v)
    need(len(set(d[5:13]+[r[4]]))==9 and r[5:7]==d[5:7] and r[7:11]==d[9:13],'changed original actors/guardian/support or alias')
    expiry,dispatched,tick=(number(v,allow_zero=i==2) for i,v in enumerate(d[13:16]))
    observed=number(r[11]);faints=[number(v,True) for v in r[12:14]]
    need(0<dispatched<=observed<expiry and observed<=now and tick>=0 and all(v<=2**31-1 for v in faints),'stale or inconsistent native terminal')
    modes=r[14:16];need(all(v in ('attack','heal','both') for v in modes) and modes!=['heal','heal'],'both original actors must qualify')
    return dict(schema='origins/late-stage-native-guardian-review-readonly/1',run=run,site=d[2],stage=stage,stageArchiveSha256=p['stageArchiveSha256'],
                mapGeometrySha256=LATER,arenaManifestSha256=ARENA,packsetSha256=p['packsetSha256'],
                battle=r[4],firstPlayer=r[5],secondPlayer=r[6],guardianEntity=r[7],guardianPokemon=r[8],supportEntity=r[9],supportPokemon=r[10],
                observed=observed,modes=modes,originalLeads=d[7:9],receiptSha256=sha256(receipt).hexdigest(),
                readOnly=True,operatorApprovalIssued=False,canonicalProgression=False,reward=False)
