"""Compose exact recovered 43 providers with a separately reviewed map.
This is an OFF review container, not a Minecraft world or native deployment.
It deliberately does not repin historical Stage33 or register a host.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED,ZIP_STORED
import json
HIST33='27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc'
OVERLAY='1ecbd85df6eebb68fad7d66ef0bf783fad698c829838e1740fddda50a34ed7f1'
PACKSET='ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390'
PITH='cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1'
NEUTRAL='7ee536b0ff8fe94d273e48ae435f5ea23c2a14d45275ec71f8116007dd840a2f'
GLOBAL='8a0dc91b56088c9627e6d1a2c39b2b560c2423928876ba48fa79c9ecf59765ad'
NATIVE='739706ffa5ea824b774f2b5a576585f240979db19fed11f4364f6018c759578f'
ROOM='ORIGINS-Canonical-Room-Authority-OFF.zip'
def h(raw):return sha256(raw).hexdigest()
def js(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def read(path,pin):
    raw=path.read_bytes();need(h(raw)==pin,'wrong exact source '+path.name);return raw
def members(path,pin,proofname):
    read(path,pin)
    with ZipFile(path) as z:
        need(len(z.namelist())==len(set(z.namelist())),'duplicate archive member')
        proof=json.loads(z.read(proofname))
        packs={Path(n).name:z.read(n) for n in z.namelist() if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')}
    return proof,packs
def put(z,key,raw,method=ZIP_DEFLATED):
    zi=ZipInfo(key,(2026,1,1,0,0,0));z.writestr(zi,raw,method,compresslevel=9 if method==ZIP_DEFLATED else None)
def build(historical,overlay,geometry,global_proof,native_proof,out):
    p,old=members(historical,HIST33,'Review-Proof.json')
    q,new=members(overlay,OVERLAY,'Compatibility-Proof.json')
    need(len(old)==33 and p['runtimeActivated'] is False and p['hostRegistered'] is False and {k:h(v) for k,v in old.items()}==p['packHashes'],'exact historical33 scope')
    need(len(new)==11 and set(old)&set(new)=={ROOM} and q['full43CompositionAudited'] is True and q['active'] is False and q['installed'] is False and q['stage33Repinned'] is False,'full exact overlay composition')
    pack={**old,**new};pins={k:h(v) for k,v in sorted(pack.items())}
    need(len(pack)==43 and pins==q['expectedCandidate43Members'] and h(js(pins))==q['expectedCandidate43PacksetSha256']==PACKSET,'exact candidate 43 bytes')
    parser=q['officialOfflineParser']
    need(parser['functions']==6091 and parser['lines']==320940 and parser['rejected']==0 and len(parser['parserOnlyCobblemonSelectorSubstitutions'])==3 and parser['nativeCobblemonEntitySelectorValidated'] is False and parser['launched'] is False,'exact honest syntax parser proof')
    g=json.loads(read(global_proof,GLOBAL));n=json.loads(read(native_proof,NATIVE));terrain=read(geometry,PITH)
    need(g['archive']==n['archive']==PITH and g['base']==NEUTRAL and g['changedBoundaryDistances']==0 and g['priorHabitatRawCells']==19141 and g['providerGuards']==276 and g['nativeWaterSources']==228 and n['serverStarted'] is False and n['runtimeActivated'] is False,'exact successor guard proof')
    with ZipFile(geometry) as z:
        need(len(z.namelist())==len(set(z.namelist())) and all(name.startswith('region/') or name in ('geometry-receipt.json','README.txt','README.md') for name in z.namelist()),'not a pure native geometry archive')
        meta=json.loads(z.read('geometry-receipt.json'));regs=meta['regions'];need(len(regs)==84,'unexpected native region count')
        for name,r in regs.items():need(h(z.read(name))==r['sha256'],'native region pin '+name)
    report={'schema':'origins/dec22-composed-off-alpha-review/1','geometry':PITH,'historical33':HIST33,'full43Overlay':OVERLAY,'providerPackset':PACKSET,'members':pins,'regionCount':84,'routeGuardProof':GLOBAL,'nativePithProof':NATIVE,'officialOfflineParser':parser,'nativeGameplayValidated':False,'nativeHostRegistered':False,'stage33AuthorityRepinned':False,'runtimeActivated':False,'visualApproval':False,'notAPlayableRelease':True}
    with ZipFile(out,'x') as z:
        put(z,'REVIEW_ONLY/Geometry-Native-OFF.zip',terrain,ZIP_STORED)
        for name,raw in sorted(pack.items()):put(z,'REVIEW_ONLY/Providers/'+name,raw,ZIP_STORED)
        put(z,'REVIEW_ONLY/Provider-Review-Proof.json',js(report)+b'\n')
        put(z,'README.txt',b'OFF review only. Geometry and provider bytes are separate. No level.dat, activation, native server host, signed deployment, player authorization, or native authentication. The prior Stage33 authority remains unchanged. The vanilla parser used three explicit Cobblemon entity selector substitutions for syntax only; original provider ZIP is preserved.\n')
    return {'archive':h(out.read_bytes()),**report}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('historical','overlay','geometry','global_proof','native_proof','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2,sort_keys=True))
