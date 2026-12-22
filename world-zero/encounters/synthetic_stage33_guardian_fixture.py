"""Tests only: generate synthetic signed terminal proof shape, never a native exporter."""
import hmac
from native_stage33_scheduler import canonical,digest
def proof(scheduler,packet,key):
    p=dict(packet['payload']);v=dict(packet,payload=p)
    run=packet['run'];scope=packet['scope'];battle=p['battle'];actor=packet['actor'];session=packet['session'];t=packet['observed']
    row=scheduler.db.execute('SELECT dungeon FROM runs WHERE id=?',(run,)).fetchone()
    if row is None:return v,None
    site=row[0];roster=scheduler._roster(run,t)
    if not roster:return v,None
    permit=digest((run+'synthetic-test-not-native-approval').encode())
    if len(roster)==1:
        direct=['ORIGINS-STAGE33-NATIVE-SOLO-DIRECT-HP-V1',scope,run,site,battle,*p['leads'],p['guardianPokemon'],12,[[1,'tackle',12,0]]]
        manifest='de02eab6d7ef39d49552aac3a0bfcef01fe82feaffbb6a40be8721f6580f1016' if site=='reedglass' else 'db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3'
        p['directContributionProofSha']=digest(canonical(direct))
        native=['ORIGINS-STAGE33-NATIVE-SOLO-POST-CLOSE-V1',scope,run,site,manifest,permit,battle,actor,session,p['guardianEntity'],p['guardianPokemon'],t,p['directContributionProofSha']]
        domain='ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-V1'
    elif len(roster)==2:
        direct=['ORIGINS-STAGE33-NATIVE-PAIR-DIRECT-HP-V1',scope,run,site,battle,*p['leads'],p['guardianPokemon'],p['supportPokemon'],'attack','attack',
                [['attack','first','guardian','tackle',1,12,0],['attack','second','support','scratch',1,13,0]]]
        manifest='bf9b66ed3b5122c2945f2461b8383ab8bec8a286db79e36c9864eaaafcbb868b' if site=='reedglass' else 'cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d'
        p['directContributionProofSha']=digest(canonical(direct))
        native=['ORIGINS-STAGE33-NATIVE-PAIR-POST-CLOSE-V1',scope,run,site,manifest,permit,battle,actor,session,roster[1]['actor'],roster[1]['session'],
                p['guardianEntity'],p['guardianPokemon'],p['supportEntity'],p['supportPokemon'],t,1,1,p['directContributionProofSha']]
        domain='ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-V1'
    else:return v,None
    v['nativeProofSha']=digest(canonical(native))
    raw=canonical([domain,direct,native])
    return v,(raw,hmac.digest(key,raw,'sha256').hex())
