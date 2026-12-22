"""Strict Stage33 native terminal evidence validation, no native authority minting."""
import hmac,json,re
from native_stage33_scheduler import canonical,digest,need
MAX_GUARDIAN_EVIDENCE=262144
def verify_guardian_raw(scheduler,packet,now,raw,mac):
    need(isinstance(raw,bytes) and 1<=len(raw)<=MAX_GUARDIAN_EVIDENCE and isinstance(mac,str) and re.fullmatch('[a-f0-9]{64}',mac) is not None and
        hmac.compare_digest(hmac.digest(scheduler.event_keys['guardian'],raw,'sha256').hex(),mac),'missing signed native terminal evidence')
    roster=scheduler._roster(packet['run'],now);p=packet['payload']
    need(roster is not None and len(roster) in (1,2) and p['participants']==[x['actor'] for x in roster] and p['leads']==[x['lead'] for x in roster] and
        packet['actor']==roster[0]['actor'] and packet['session']==roster[0]['session'],'lost original guardian participant or lead')
    if len(roster)==1:verify_solo(scheduler,packet,raw)
    else:verify_pair(scheduler,packet,now,raw)
    return packet['run'],raw,mac,digest(raw)
def verify_solo(scheduler,packet,raw):
    v=json.loads(raw);need(isinstance(v,list) and canonical(v)==raw and len(v)==3 and v[0]=='ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-V1','wrong canonical native solo evidence')
    direct,native=v[1:];p=packet['payload'];scope=packet['scope'];actor=packet['actor']
    need(isinstance(direct,list) and isinstance(native,list) and len(direct)==9 and direct[:3]==['ORIGINS-STAGE33-NATIVE-SOLO-DIRECT-HP-V1',scope,packet['run']] and
         direct[4:7]==[p['battle'],p['leads'][0],p['guardianPokemon']] and digest(canonical(direct))==p['directContributionProofSha'],'wrong original solo direct proof')
    site=direct[3];manifest='de02eab6d7ef39d49552aac3a0bfcef01fe82feaffbb6a40be8721f6580f1016' if site=='reedglass' else 'db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3'
    need(site in ('reedglass','moraine','cinderline','iceglass','fulgar','blackglass') and len(native)==13 and
         native[:5]==['ORIGINS-STAGE33-NATIVE-SOLO-POST-CLOSE-V1',scope,packet['run'],site,manifest] and
         isinstance(native[5],str) and re.fullmatch('[0-9a-f]{64}',native[5]) is not None and native[5]!='0'*64 and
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
def verify_pair(scheduler,packet,now,raw):
    v=json.loads(raw);need(isinstance(v,list) and canonical(v)==raw and len(v)==3 and v[0]=='ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-V1','wrong canonical native pair evidence')
    direct,native=v[1:];p=packet['payload'];scope=packet['scope'];roster=scheduler._roster(packet['run'],now)
    need(roster is not None and len(roster)==2 and p['participants']==[x['actor'] for x in roster] and p['leads']==[x['lead'] for x in roster] and
         packet['actor']==roster[0]['actor'] and packet['session']==roster[0]['session'],'lost original ordered pair')
    need(isinstance(direct,list) and isinstance(native,list) and len(direct)==12 and direct[:3]==['ORIGINS-STAGE33-NATIVE-PAIR-DIRECT-HP-V1',scope,packet['run']] and
         direct[4:9]==[p['battle'],*p['leads'],p['guardianPokemon'],p['supportPokemon']] and digest(canonical(direct))==p['directContributionProofSha'],'wrong original pair direct proof')
    site=direct[3];manifest='bf9b66ed3b5122c2945f2461b8383ab8bec8a286db79e36c9864eaaafcbb868b' if site=='reedglass' else 'cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d'
    need(site in ('moraine','reedglass','cinderline','iceglass','fulgar','blackglass','whiteout','thunderhead','ashencrown') and len(native)==19 and
         native[:5]==['ORIGINS-STAGE33-NATIVE-PAIR-POST-CLOSE-V1',scope,packet['run'],site,manifest] and
         isinstance(native[5],str) and re.fullmatch('[0-9a-f]{64}',native[5]) is not None and native[5]!='0'*64 and
         native[6:16]==[p['battle'],roster[0]['actor'],roster[0]['session'],roster[1]['actor'],roster[1]['session'],
                        p['guardianEntity'],p['guardianPokemon'],p['supportEntity'],p['supportPokemon'],packet['observed']] and
         all(type(x) is int and x>=0 for x in native[16:18]) and native[18]==p['directContributionProofSha'] and digest(canonical(native))==packet['nativeProofSha'],'wrong exact native pair post-close proof')
    changes=direct[11];need(isinstance(changes,list) and 1<=len(changes)<=2048,'missing positive pair contributions')
    modes={'first':set(),'second':set()};last=0
    for c in changes:
        need(isinstance(c,list) and len(c)==7,'invalid native pair change')
        kind,who,target,move,turn,before,after=c
        need(isinstance(who,str) and who in modes and type(turn) is int and turn>=max(1,last) and isinstance(move,str) and re.fullmatch('[a-z0-9_]{1,40}',move) is not None and type(before) is int and type(after) is int and min(before,after)>=0,'invalid native pair HP data')
        if kind=='attack':need(target in ('guardian','support') and before>after,'invalid opposing HP damage')
        elif kind=='heal':need(target==('second' if who=='first' else 'first') and after>before>0,'invalid genuine ally heal')
        else:raise ValueError('unknown native contribution')
        modes[who].add(kind);last=turn
    need(all(modes.values()) and any('attack' in x for x in modes.values()),'both original contributors required')
    expected=['both' if len(modes[k])==2 else next(iter(modes[k])) for k in ('first','second')]
    need(direct[9:11]==expected,'changed native contribution modes')
    need(scheduler.db.execute('SELECT dungeon FROM runs WHERE id=?',(packet['run'],)).fetchone()==(site,),'wrong canonical original pair site')
