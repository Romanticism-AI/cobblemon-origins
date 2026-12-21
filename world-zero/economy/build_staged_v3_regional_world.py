"""Independent exact 29-disabled-pack staged save; not an installer or server."""
from argparse import ArgumentParser
from collections import deque
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import gzip,json,os,re,subprocess,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD),str(WORLD/'platform'),str(WORLD/'qa')]
from build_exploration_save import serialize
from private_rehearsal_policy import PACKS
from save_evidence import NBT
from check_pack_set import inspect
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
import compose_v3_cinder_nook_review as source
from stormfern_usable_repair_reserve import read,bundle,js,need

COMPACT='f9dcd73f42acf9dd68f4bfa36db8c46b4168bd74305ab66204511aa1218823b4'
SOURCE_LEVEL='e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0'
STAGED_WORLD='ORIGINS-Staged-V3-Regional-OFF/'
TITLE='ORIGINS | Staged Regional Review OFF'
MAX_LEVEL=4_194_304
ORDERED_PACKS=(
    'ORIGINS-Blackglass-Survey-Chalk-OFF.zip',
    'ORIGINS-Canonical-Arrival-OFF.zip',
    'ORIGINS-Canonical-Blackglass-Copper-OFF.zip',
    'ORIGINS-Canonical-Class-OFF.zip',
    'ORIGINS-Canonical-Discovery-OFF.zip',
    'ORIGINS-Canonical-Drills-OFF.zip',
    'ORIGINS-Canonical-Expedition-XP-OFF.zip',
    'ORIGINS-Canonical-Frostpine-OFF.zip',
    'ORIGINS-Canonical-Repair-Kit-OFF.zip',
    'ORIGINS-Canonical-Rift-Ring-OFF.zip',
    'ORIGINS-Canonical-Room-Authority-OFF.zip',
    'ORIGINS-Canonical-Solo-Admission-OFF.zip',
    'ORIGINS-Canonical-Starter-Service-OFF.zip',
    'ORIGINS-Canonical-Stormfern-OFF.zip',
    'ORIGINS-Canonical-Talents-OFF.zip',
    'ORIGINS-Canonical-Tools-OFF.zip',
    'ORIGINS-Canonical-Workshops-OFF.zip',
    'ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip',
    'ORIGINS-Field-Signs-OFF.zip',
    'ORIGINS-Iceglass-Observation-Private.zip',
    'ORIGINS-Lockbank-Clay-Shared-OFF.zip',
    'ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip',
    'ORIGINS-Private-Priest-Aid-Talent-OFF.zip',
    'ORIGINS-Private-Priest-Cleanse-OFF.zip',
    'ORIGINS-Private-Rogue-Sidestep-Talent-OFF.zip',
    'ORIGINS-Regional-Cook-Expansion-OFF.zip',
    'ORIGINS-Rushwater-Field-Poultice-OFF.zip',
    'ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip',
    'Shore-Field-Cook-Scoped-XP-OFF.zip',
)


def parse_level(raw):
    with gzip.GzipFile(fileobj=BytesIO(raw)) as g:nbt=g.read(MAX_LEVEL+1)
    need(len(nbt)<=MAX_LEVEL,'oversized level metadata');reader=NBT(nbt);doc=reader.root();need(not reader.s.read(1) and set(doc)=={'Data'},'unexpected level NBT root')
    return nbt,doc['Data']


def staged_level(raw):
    need(source.current.c.sha(raw)==SOURCE_LEVEL,'exact original expanded level.dat required')
    nbt,prior=parse_level(raw);old={'Enabled':['vanilla',*('file/'+p for p in PACKS)],'Disabled':[]};new={'Enabled':['vanilla'],'Disabled':['file/'+p for p in ORDERED_PACKS]}
    need(prior['DataPacks']==old and prior['DataVersion']==3955 and prior['GameType']==2 and prior['allowCommands']==0 and 'Player' not in prior,'unexpected historical fresh Adventure metadata')
    # Only these two exact serialized NBT fields change. Every other raw
    # NBT tag, width, ordering, spawn and worldgen setting remains identical.
    for k,a,b in (('DataPacks',old,new),('LevelName',prior['LevelName'],TITLE)):
        x,y=serialize(k,a),serialize(k,b);need(nbt.count(x)==1,'exact original metadata field missing/ambiguous');nbt=nbt.replace(x,y,1)
    result=gzip.compress(nbt,mtime=0);readback,now=parse_level(result)
    need(readback==nbt and now=={**prior,'DataPacks':new,'LevelName':TITLE},'unexpected staged metadata changes')
    return result,tuple(now['Spawn'+k] for k in 'XYZ')


def load_gate_audit(packs):
    functions={};queue=deque();loads=[]
    for name,raw in sorted(packs.items()):
        z=read(raw,source.current.c.sha(raw))
        for path,data in z.items():
            m=re.fullmatch(r'data/([^/]+)/function/(.+)\.mcfunction',path)
            if m:
                q=m[1]+':'+m[2];need(q not in functions,'duplicate function');functions[q]=data.decode().splitlines()
            if path=='data/minecraft/tags/function/load.json':
                tag=json.loads(data);need(not tag.get('replace',False),'load tag replacement must be separately reviewed')
                loads.extend(tag['values'])
    queue.extend(loads);seen=set();armed=[]
    while queue:
        name=queue.popleft()
        if name in seen:continue
        need(name in functions,'unresolved actual load function');seen.add(name)
        for line in functions[name]:
            if line.startswith('#'):continue
            for m in re.finditer(r'\bfunction ([\w.:/-]+)',line):queue.append(m[1])
            if re.search(r'\bscoreboard players (?:set|add|remove|operation) #armed\b',line):
                need(re.search(r'scoreboard players (?:set|add) #armed \S+ 0$',line) is not None,'nonzero or ambiguous armed write in load closure');armed.append({'function':name,'command':line})
    need((len(loads),len(seen),len(armed))==(28,45,34),'actual default load topology changed')
    return {'loadEntrypoints':len(loads),'transitiveLoadFunctions':len(seen),'allArmedWritesZero':True,'armedWrites':armed,'loadFunctionsActuallyExecuted':False,'all29DisabledByMetadata':True,'freshScoreboardAbsent':True}


def native_parser(level,spawn,packs,java,server):
    need(server is not None and source.current.c.sha(server.read_bytes())==SERVER_SHA256,'exact official 1.21.1 server bundle required for offline parser only')
    with TemporaryDirectory(prefix='origins-staged-29-offline-') as folder:
        parent=Path(folder);level_path=parent/'level.dat';level_path.write_bytes(level)
        order=parent/'disabled-packs.txt';order.write_text(''.join('file/'+k+'\n' for k in ORDERED_PACKS))
        with ZipFile(server) as bundled:
            cp=os.pathsep.join(bundled.extract(k,parent) for k in bundled.namelist() if JAR_PATH.fullmatch(k) and '..' not in Path(k).parts)
        launcher=os.fspath(java)
        if os.sep in launcher:launcher=str(Path(launcher).resolve(strict=True))
        proc=subprocess.run([launcher,'-Xmx900m','-cp',cp,str(WORLD/'qa/VanillaStagedCookMetadataAudit.java'),str(level_path),*map(str,spawn),str(order)],cwd=parent,check=True,timeout=90,capture_output=True,text=True)
        msg='Mojang 1.21.1 WorldGenSettings and DataPackConfig codecs decoded staged Adventure metadata: 1 enabled vanilla, 29 exact ordered disabled packs, native roundtrip equal.'
        need(msg in proc.stdout,'native pack configuration decoder did not attest exact list')
        actual=parent/'actual';actual.mkdir();paths=[]
        for k in ORDERED_PACKS:
            path=actual/k;path.write_bytes(packs[k]);paths.append(path)
        # All actual 29 staged ZIPs, including real Field Signs rather than
        # the command-parser adaptation used for Mojang/Cobblemon syntax.
        functions,tags,refs=inspect(paths);need((functions,tags,refs)==(1389,3,2201),'actual staged standalone references differ')
        return {'officialMetadataParser':msg,'serverBundleSha256':SERVER_SHA256,'actualStagedFunctions':functions,'actualStagedFunctionTags':tags,'actualStagedFunctionReferences':refs,'fieldSignsSyntaxAdapterInstalled':False,'serverStarted':False}


def assemble(compact,expanded,canonical,java,server):
    c=read(compact,COMPACT);old=read(expanded,source.EXPANDED);rt=read(canonical,source.current.CURRENT)
    geometry=c['GEOMETRY_REVIEW/ORIGINS-V3-Cinder-Nook-Geometry-OFF.zip'];review=c['OPTIONAL_REVIEW/ORIGINS-Regional-Cinder-Nook-29-OFF.zip'];proof=json.loads(c['Combined-Review.json'])
    need(proof['completePhysicalGeometry']==source.V3_NOOK and proof['optionalRegional29Review']==source.v.n.REVIEW and proof['preservedSignedDistances']==42 and proof['runtimeActivated'] is False,'unqualified compact review')
    rr=read(review,source.v.n.REVIEW);manifest=source.current.c.manifest(rr);need(tuple(sorted(manifest))==ORDERED_PACKS and manifest==proof['optional29Packs'],'exact 29 ordered pack list not understood')
    packs={k:rr[source.current.c.REVIEW+k] for k in ORDERED_PACKS}
    canonical_old={Path(k).name:v for k,v in old.items() if k.startswith(source.WORLD+'datapacks/') and k.endswith('.zip')};canonical_payload={Path(k).name:v for k,v in rt.items() if k.startswith('datapacks/') and k.endswith('.zip')}
    need(canonical_old==canonical_payload and len(canonical_old)==18 and old['Canonical-Source-Verification.json']==rt['Trial-Verification.json'],'existing 18 source canonical provenance changed')
    need(packs[source.current.ROOM]==canonical_old[source.current.ROOM],'current Room Authority replacement forbidden')
    g,regions=source.v.unpack(geometry);need(source.current.c.sha(geometry)==source.V3_NOOK and g['terrain_chunks']==16723 and g['dry_blocks']==48551054 and len(regions)==55,'wrong direct native geometry')
    level,spawn=staged_level(old[source.WORLD+'level.dat']);gates=load_gate_audit(packs);native=native_parser(level,spawn,packs,java,server)
    report={'schema':'origins/staged-v3-regional-29-disabled-world/1','sourceExpandedV3':source.EXPANDED,'sourceCanonical18':source.current.CURRENT,'sourceCompactReview':COMPACT,'geometry':source.V3_NOOK,'exactRegional29':source.v.n.REVIEW,
            'sourceLevelDatSha256':SOURCE_LEVEL,'stagedLevelDatSha256':source.current.c.sha(level),'metadataOnlyChanges':['DataPacks','LevelName'],'spawn':spawn,
            'enabled':['vanilla'],'orderedDisabled':['file/'+k for k in ORDERED_PACKS],'packs':manifest,'regions':{k:source.current.c.sha(v) for k,v in sorted(regions.items())},
            'loadAudit':gates,'nativeMetadata':native,'canonicalSourceMetadataSha256':source.current.c.sha(rt['Trial-Verification.json']), 'stagedDatapacks':29,'allRuntimeGatesOff':True,
            'noScoreboardOrPlayerState':True,'mountAuthorized':False,'installationPerformed':False,'eulaAccepted':False,'serverStarted':False,'nativePlayed':False,'visualApproval':False,'notAPlayableRelease':True}
    files={STAGED_WORLD+'region/'+Path(k).name:v for k,v in regions.items()}
    files.update({STAGED_WORLD+'datapacks/'+k:v for k,v in packs.items()});files[STAGED_WORLD+'level.dat']=level
    files['STAGED-Review-Proof.json']=js(report);files['Canonical-Source-Verification.json']=rt['Trial-Verification.json'];files['Combined-Source-Review.json']=c['Combined-Review.json']
    files['README.txt']=b'OFF staged review save layout only. Vanilla is the only enabled pack; all 29 ORIGINS packs are physically staged but explicitly disabled. No server/EULA/installation, no player or scoreboard. Do not run or install. V3 visual HOLD.\n'
    raw=bundle(files);validate_archive(raw,report,regions,packs,level)
    return raw,report


def validate_archive(raw,report,regions,packs,level):
    doc=read(raw,source.current.c.sha(raw));expected={STAGED_WORLD+'region/'+Path(k).name for k in regions}|{STAGED_WORLD+'datapacks/'+k for k in packs}|{STAGED_WORLD+'level.dat','STAGED-Review-Proof.json','Canonical-Source-Verification.json','Combined-Source-Review.json','README.txt'}
    need(set(doc)==expected,'foreign staged save data');need(doc[STAGED_WORLD+'level.dat']==level and json.loads(doc['STAGED-Review-Proof.json'])==json.loads(js(report)),'staged save proof or metadata changed')
    need(all(doc[STAGED_WORLD+'region/'+Path(k).name]==v for k,v in regions.items()) and all(doc[STAGED_WORLD+'datapacks/'+k]==v for k,v in packs.items()),'staged payload byte mismatch')
    _,metadata=parse_level(level);need(metadata['DataPacks']=={'Enabled':['vanilla'],'Disabled':['file/'+k for k in ORDERED_PACKS]},'unreviewed enabled pack')
    return True

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('compact','expanded','canonical','server','out'):p.add_argument(k,type=Path)
    p.add_argument('--java',required=True);a=p.parse_args();raw,report=assemble(a.compact.read_bytes(),a.expanded.read_bytes(),a.canonical.read_bytes(),a.java,a.server)
    with a.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':source.current.c.sha(raw),**report},sort_keys=True))
