"""Exact geometry-only+two commercial source pack successor, all 31 disabled.

The old staged 29 pack bytes remain untouched. No player, server, EULA,
native host, tool issuance, room authority or visual approval is generated.
"""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import gzip,json,os,re,subprocess
import build_staged_v3_regional_world as prior
from build_staged_starters_atomic_world import WORLD as PARENT_WORLD
from stormfern_usable_repair_reserve import read,bundle,js,need
from build_exploration_save import serialize
from check_pack_set import inspect
from verify_with_minecraft import SERVER_SHA256,JAR_PATH

PARENT='30111886fb87eea54820a5fc4384c31924dbfa1663a88ba08013f749a0912b75'
PARENT_GEO='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
PARENT_LEVEL='ab561d780e9418d3e9831d14c5a99115f264c5b4a442d264bf3e42df615970d6'
GEO='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
QUAL='90dc9e5bc8470a6878ead43d05e8a08739629d8edb2190bf2ddc1d647d1d4605'
COMMERCIAL='889cf7b41ff257d345987e5b48a8d8da131efeb90becf7ded21e005b0964a968'
QUAL_NAME='ORIGINS-Iceglass-Qualification-OFF.zip'
COMMERCIAL_NAME='ORIGINS-Iceglass-Commercial-OFF.zip'
WORLD='ORIGINS-Staged-Late-Commercial-OFF/'
TITLE='ORIGINS | Staged Late Commercial Review OFF'
CHANGED={'region/r.-1.4.mca','region/r.-3.-5.mca','region/r.-4.-4.mca','region/r.-4.3.mca','region/r.3.1.mca'}
def h(raw):return sha256(raw).hexdigest()

def metadata(raw,names):
    need(h(raw)==PARENT_LEVEL,'exact earlier native metadata required')
    need(tuple(names)==tuple(sorted((*prior.ORDERED_PACKS,QUAL_NAME,COMMERCIAL_NAME))),'wrong exact ordered 31 roster')
    nbt,old=prior.parse_level(raw)
    expected={'Enabled':['vanilla'],'Disabled':['file/'+k for k in prior.ORDERED_PACKS]}
    new={'Enabled':['vanilla'],'Disabled':['file/'+k for k in names]}
    need(old['DataPacks']==expected and old['GameType']==2 and old['DataVersion']==3955 and 'Player' not in old,'wrong earlier disabled roster')
    for key,a,b in (('DataPacks',expected,new),('LevelName',old['LevelName'],TITLE)):
        x,y=serialize(key,a),serialize(key,b);need(nbt.count(x)==1,'ambiguous native tag');nbt=nbt.replace(x,y,1)
    result=gzip.compress(nbt,mtime=0);raw_back,actual=prior.parse_level(result)
    need(raw_back==nbt and actual=={**old,'DataPacks':new,'LevelName':TITLE},'non-metadata change')
    return result,tuple(actual['Spawn'+k] for k in 'XYZ')

def audit_packs(packs):
    funcs={};loads=[]
    for key,raw in sorted(packs.items()):
        data=read(raw,h(raw))
        for path,blob in data.items():
            m=re.fullmatch(r'data/([^/]+)/function/(.+)\.mcfunction',path)
            if m:
                name=m[1]+':'+m[2];need(name not in funcs,'duplicate function');funcs[name]=blob.decode().splitlines()
            if path=='data/minecraft/tags/function/load.json':
                tag=json.loads(blob);need(not tag.get('replace',False),'unreviewed load tag override');loads+=tag['values']
    q=deque(loads);seen=set();armed=[];nativeHost=[]
    while q:
        name=q.popleft()
        if name in seen:continue
        need(name in funcs,'missing exact load dependency');seen.add(name)
        for line in funcs[name]:
            if line.startswith('#'):continue
            q.extend(re.findall(r'\bfunction ([\w.:/-]+)',line))
            if re.search(r'\bscoreboard players (?:set|add|remove|operation) #armed\b',line):
                need(re.search(r'\bscoreboard players (?:set|add) #armed \S+ 0$',line),'armed write not zero');armed.append(line)
            if re.search(r'\bscoreboard players (?:set|add|remove|operation) #native_host\b',line):
                need(re.search(r'\bscoreboard players set #native_host \S+ 0$',line),'native host not zero');nativeHost.append(line)
    need((len(loads),len(seen),len(armed))==(30,50,36) and 'scoreboard players set #native_host owic_host 0' in nativeHost,'wrong load topology')
    return {'loadEntries':30,'transitiveLoadFunctions':50,'armedWritesZero':36,'nativeHostDefaultZero':True,'actualLoadExecuted':False}

def native(level,spawn,packs,java,server):
    need(h(server.read_bytes())==SERVER_SHA256,'exact official 1.21.1 bundle required')
    with TemporaryDirectory(prefix='origins-late-commercial-native-') as td:
        root=Path(td);path=root/'level.dat';path.write_bytes(level);order=root/'order.txt'
        order.write_text(''.join('file/'+k+'\n' for k in sorted(packs)))
        with ZipFile(server) as z:cp=os.pathsep.join(z.extract(k,root) for k in z.namelist() if JAR_PATH.fullmatch(k) and '..' not in Path(k).parts)
        proc=subprocess.run([java,'-Xmx650m','-cp',cp,str(prior.WORLD/'qa/VanillaStagedLateMetadataAudit.java'),str(path),*map(str,spawn),str(order)],cwd=root,check=True,capture_output=True,text=True,timeout=90)
        expected='1 enabled vanilla, 31 exact ordered disabled packs, native roundtrip equal.'
        need(expected in proc.stdout,'missing native metadata attestation')
        files=[];d=root/'packs';d.mkdir()
        for key,raw in sorted(packs.items()):
            p=d/key;p.write_bytes(raw);files.append(p)
        f,t,r=inspect(files);need((f,t,r)==(1438,3,2321),'wrong exact pack dependency census')
    return {'officialMetadataRoundtrip':True,'sourceJar':SERVER_SHA256,'enabledVanillaOnly':True,'disabledCount':31,'actualFunctions':f,'actualTags':t,'actualReferences':r,'nativeServerStarted':False}

def assemble(parent,geometry,qual,commercial,routes,guards,codec,arena,java,server):
    need(tuple(map(h,(parent,geometry,qual,commercial)))==(PARENT,GEO,QUAL,COMMERCIAL),'exact successor sources required')
    old=read(parent,PARENT);g=read(geometry,GEO)
    oldproof=json.loads(old['STAGED-Review-Proof.json']);meta=json.loads(g['geometry-receipt.json'])
    need(oldproof['geometry']==PARENT_GEO and oldproof['allRuntimeGatesOff'] is True and oldproof['orderedDisabled']==['file/'+x for x in prior.ORDERED_PACKS],'unreviewed earlier stage')
    regions={k:g[k] for k in meta['regions']};need(len(regions)==55 and meta['terrain_chunks']==16752 and meta['dry_blocks']==48612539,'wrong late geometry census')
    need(set(regions)==set(oldproof['regions']) and all(h(v)==meta['regions'][k]['sha256'] for k,v in regions.items()),'region roster or digest changed')
    need({k for k,v in regions.items() if old[PARENT_WORLD+'region/'+Path(k).name]!=v}==CHANGED,'unexpected region transition')
    packs={k:old[PARENT_WORLD+'datapacks/'+k] for k in prior.ORDERED_PACKS}
    need({k:h(v) for k,v in packs.items()}==oldproof['packs'],'prior 29 pack custody lost')
    packs.update({QUAL_NAME:qual,COMMERCIAL_NAME:commercial})
    qmeta=json.loads(read(qual,QUAL)['origins-forge-shelf-source.json']);cmeta=json.loads(read(commercial,COMMERCIAL)['origins-iceglass-commercial-input.json'])
    need(qmeta['archive']==cmeta['archive']==GEO and qmeta['region']==cmeta['region']==h(regions['region/r.-4.-4.mca'])
        and qmeta['desk']==cmeta['desk']=='minecraft:smithing_table' and qmeta['dynamicPlacement'] is False
        and qmeta['has_runtime_awards'] is False and cmeta['physicalShelfQualification']==QUAL and cmeta['nativeHostMounted'] is False,'unreviewed commercial source')
    need(tuple(map(h,(routes,guards,codec,arena)))==('28a68fd442a0e895055d36c4d1ef4c6c9164707994071287ab0cb6d158f03776', '0f2894eb0ed74be4202acb9eb273194154f281b1f6d4722610ef5f6cda673196', 'c911099a21981d6229b8e0aa383dc1977e0decc1335dc83da23c63672fe1629e', 'eaa97b76a6c40174ef51ea23902a581d0179d526dbf146a275134ce5a7beb34c'),'exact distinct late successor proofs required')
    r,b,c,a=map(json.loads,(routes,guards,codec,arena))
    need(r['archive']==GEO and r['base']=='264547f886991524bc74709b55372c2c9decde4daca1deaf92c3b19b5c10ff9d' and r['globalSignedDistances']==42 and r['oldQualificationRoutes']==r['newQualificationRoutes'] and r['nativePlayed'] is False,'wrong late route proof')
    need(b['fixed']['candidate']==GEO and b['fixed']['allFixedTruthPreserved'] is True and b['fixed']['fixedOccurrences']==1735
        and b['relative']['riftRingGeometry']['allSampledOutcomesPreserved'] is True and b['relative']['frostpineDrillAim']['exactSampledRayPreserved'] is True
        and b['regional-guards']['geometry']==GEO and b['regional-guards']['status']=={'exact':1482,'changed':0} and b['regional-guards']['fixedOccurrences']==1983,'wrong late fixed/relative guard proof')
    need(c['archive']==GEO and c['decodedChunks']==16752 and c['decodedSections']==35620 and c['decodedDryBlocks']==48612539 and c['officialRegionFileNBTBlockStateCodec'] is True and c['serverStarted'] is False,'wrong full native decoder proof')
    need(any(x['geometry']==GEO and x['exactWitnesses']==1038 and x['exactRegions']==8 and x['newMapAuthority'] is False for x in a),'wrong arena proof')
    level,spawn=metadata(old[PARENT_WORLD+'level.dat'],sorted(packs));gate=audit_packs(packs);n=native(level,spawn,packs,java,server)
    proof={'schema':'origins/staged-late-commercial-31-disabled/1','parentStage':PARENT,'parentGeometry':PARENT_GEO,'geometry':GEO,'qualificationSource':QUAL,'commercialSource':COMMERCIAL,
        'regions':{k:h(v) for k,v in sorted(regions.items())},'changedRegionFiles':sorted(CHANGED),'unchangedRegions':50,'packs':{k:h(v) for k,v in sorted(packs.items())},
        'earlier29PackBytesExact':True,'enabled':['vanilla'],'orderedDisabled':['file/'+k for k in sorted(packs)],'levelDatSha256':h(level),'loadAudit':gate,'nativeMetadata':n,'physicalGuardProof':h(guards),'nativeGeometryProof':h(codec),'routeProof':h(routes),'arenaProof':h(arena),
        'serverStarted':False,'eulaAccepted':False,'mountAuthorized':False,'nativeHostMounted':False,'visualApproval':False,'noPlayerOrScoreboardState':True,'notAPlayableRelease':True}
    files={WORLD+'region/'+Path(k).name:v for k,v in regions.items()};files.update({WORLD+'datapacks/'+k:v for k,v in packs.items()});files[WORLD+'level.dat']=level
    files.update({'STAGED-Review-Proof.json':js(proof),'Canonical-Source-Verification.json':old['Canonical-Source-Verification.json'],'PROOFS/Global-Routes.json':routes,'PROOFS/Guard-Contracts.json':guards,'PROOFS/Native-Codec.json':codec,'PROOFS/Arena-Compatibility.json':arena,'README.txt':b'OFF exact 31-provider staging review only. No authority, server, EULA, install, player or scoreboard. Visual HOLD.\n'})
    raw=bundle(files);reopened=read(raw,h(raw));need(reopened==files,'late stage changed after roundtrip')
    return raw,proof

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','geometry','qualification','commercial','routes','guards','codec','arena','server','out'):p.add_argument(k,type=Path)
    p.add_argument('--java',default='java');a=p.parse_args()
    raw,proof=assemble(*(getattr(a,k).read_bytes() for k in ('parent','geometry','qualification','commercial','routes','guards','codec','arena')),a.java,a.server)
    with a.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':h(raw),**proof},indent=2))
