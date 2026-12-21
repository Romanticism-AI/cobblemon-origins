"""Distinct 33-provider staged native save, vanilla only, all optional disabled.
The exact prior stage is not repinned in any native authority. No boot/EULA."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import gzip,json,os,subprocess,sys,re
from collections import deque
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/k) for k in ('','qa','platform','continental')]
from hashlib import sha256
from stormfern_usable_repair_reserve import read,bundle,js,need
from build_staged_v3_regional_world import parse_level,WORLD as CODE_ROOT
from build_exploration_save import serialize
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
from check_pack_set import inspect
PARENT='e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913';OLD_ROOT='ORIGINS-Staged-Late-Workshop-OFF/'
GEO='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
PACKSET='27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc';PARSER='6cb1c36a0a7bb1c8be42bfd8144d7ad8dbf2e0a0924e60cbb894bb9e04d54ab8'
LEVEL='33d4e6d11b9516c619e3d8d212241f410874b22d75ededfeb90b75e0b9a9754d'
ROOT='ORIGINS-Staged-Physical-33-OFF/';TITLE='ORIGINS | Staged Physical 33 Review OFF'
REMOVED={'ORIGINS-Iceglass-Qualification-OFF.zip','ORIGINS-Iceglass-Commercial-OFF.zip'}
ADDED={'ORIGINS-Iceglass-Physical-Qualification-OFF.zip','ORIGINS-Native-Gather-Markers-OFF.zip','ORIGINS-Iceglass-Commercial-Input-OFF.zip'}
CHANGED={'ORIGINS-Canonical-Blackglass-Copper-OFF.zip','ORIGINS-Native-Workshop-Input-OFF.zip','ORIGINS-Canonical-Stormfern-OFF.zip'}
def h(v):return sha256(v).hexdigest()
def metadata(raw,old_names,new_names):
    need(h(raw)==LEVEL and len(old_names)==32 and len(new_names)==33,'wrong stage metadata')
    nbt,old=parse_level(raw);a={'Enabled':['vanilla'],'Disabled':['file/'+k for k in sorted(old_names)]};b={'Enabled':['vanilla'],'Disabled':['file/'+k for k in sorted(new_names)]}
    need(old['DataPacks']==a and old['GameType']==2 and old['DataVersion']==3955 and 'Player' not in old,'wrong pristine metadata')
    for key,x,y in (('DataPacks',a,b),('LevelName',old['LevelName'],TITLE)):
        old_tag,new_tag=serialize(key,x),serialize(key,y);need(nbt.count(old_tag)==1,'ambiguous raw metadata');nbt=nbt.replace(old_tag,new_tag,1)
    raw=gzip.compress(nbt,mtime=0);back,actual=parse_level(raw);need(back==nbt and actual=={**old,'DataPacks':b,'LevelName':TITLE},'unexpected metadata mutation')
    return raw,tuple(actual['Spawn'+k] for k in 'XYZ')
def load_audit(packs):
    funcs={};entries=[]
    for raw in packs.values():
        for n,b in read(raw,h(raw)).items():
            m=re.fullmatch(r'data/([^/]+)/function/(.+)\.mcfunction',n)
            if m:
                name=m[1]+':'+m[2];need(name not in funcs,'duplicate native function');funcs[name]=b.decode().splitlines()
            if n=='data/minecraft/tags/function/load.json':
                tag=json.loads(b);need(not tag.get('replace',False),'unapproved load override');entries+=tag['values']
    q=deque(entries);seen=set();armed=[];host=[]
    while q:
        a=q.popleft()
        if a in seen:continue
        need(a in funcs,'unknown load command');seen.add(a)
        for line in funcs[a]:
            if line.startswith('#'):continue
            q.extend(re.findall(r'\bfunction ([\w.:/-]+)',line))
            if re.search(r'\bscoreboard players (?:set|add|remove|operation) #armed\b',line):
                need(re.search(r'\bscoreboard players (?:set|add) #armed \S+ 0$',line),'unapproved load arm');armed.append(line)
            if re.search(r'\bscoreboard players (?:set|add|remove|operation) #native_host\b',line):
                need(re.search(r'\bscoreboard players set #native_host \S+ 0$',line),'unapproved host activation');host.append(line)
    need((len(entries),len(seen),len(armed))==(32,52,38) and set(host)=={'scoreboard players set #native_host owic_host 0','scoreboard players set #native_host owng_host 0','scoreboard players set #native_host owfn_host 0'},'wrong exact load closure')
    return {'entries':32,'transitiveLoadFunctions':52,'armedZeroWrites':38,'nativeHostZeroWrites':3,'nativeLoadExecuted':False}
def native(raw,spawn,packs,java,server):
    need(h(server.read_bytes())==SERVER_SHA256,'exact official Mojang bundle required')
    with TemporaryDirectory(prefix='origins-staged-physical-33-') as td:
        path=Path(td);p=path/'level.dat';p.write_bytes(raw);order=path/'order.txt';order.write_text(''.join('file/'+k+'\n' for k in sorted(packs)))
        with ZipFile(server) as z:cp=os.pathsep.join(z.extract(n,path) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts)
        proc=subprocess.run([java,'-Xmx650m','-cp',cp,str(CODE_ROOT/'qa/VanillaStagedPhysicalMetadataAudit.java'),str(p),*map(str,spawn),str(order)],cwd=path,check=True,capture_output=True,text=True,timeout=90)
        need('1 enabled vanilla, 33 exact ordered disabled packs, native roundtrip equal.' in proc.stdout,'native metadata verification failed')
        directory=path/'packs';directory.mkdir();paths=[]
        for k,v in sorted(packs.items()):
            x=directory/k;x.write_bytes(v);paths.append(x)
        f,t,r=inspect(paths);need((f,t,r)==(1488,3,2428),'wrong exact 33 standalone linkage')
    return {'nativeMetadataRoundtrip':True,'exactServerSHA':SERVER_SHA256,'standaloneFunctions':f,'standaloneTags':t,'standaloneReferences':r,'serverStarted':False}
def assemble(prior,geometry,providers,parser,java,server):
    need((h(prior),h(geometry),h(providers),h(parser))==(PARENT,GEO,PACKSET,PARSER),'wrong exact distinct stage sources')
    before=read(prior,PARENT);g=read(geometry,GEO);p=read(providers,PACKSET);proof=json.loads(p['Review-Proof.json']);parsed=json.loads(parser)
    old=json.loads(before['STAGED-Review-Proof.json']);geo=json.loads(g['geometry-receipt.json'])
    need(old['mountAuthorized'] is False and old['serverStarted'] is False and len(old['packs'])==32,'wrong prior stage')
    need(proof['geometry']==GEO and proof['runtimeActivated'] is False and proof['hostRegistered'] is False and proof['nativeCurrentScopeRepinned'] is False and len(proof['exactPhysicalStates'])==276,'bad exact new provider proof')
    need(parsed['archive']==PACKSET and parsed['geometry']==GEO and parsed['optionalPacks']==33 and parsed['parserRejected']==0 and parsed['functions']==5627 and parsed['references']==24567,'wrong exact parser result')
    packs={Path(k).name:v for k,v in p.items() if k.startswith('REVIEW_ONLY/') and k.endswith('.zip')};old_packs=old['packs'];names=set(packs)
    need(len(names)==33 and {k:h(v) for k,v in packs.items()}==proof['packHashes'] and old_packs.keys()-names==REMOVED and names-old_packs.keys()==ADDED,'unexpected pack roster')
    need({k for k in old_packs.keys()&names if h(packs[k])!=old_packs[k]}==CHANGED,'unexpected migrated provider bytes')
    need(all(h(before[OLD_ROOT+'datapacks/'+k])==v for k,v in old_packs.items()),'changed earlier stage')
    need(len(geo['regions'])==55 and geo['terrain_chunks']==16856 and geo['dry_blocks']==48924502 and geo['source_water']==5,'wrong native world census')
    regions={k:g[k] for k in geo['regions']};need(all(h(v)==geo['regions'][k]['sha256'] for k,v in regions.items()),'changed native region bytes')
    level,spawn=metadata(before[OLD_ROOT+'level.dat'],old_packs,names)
    result={'schema':'origins/staged-physical-33-disabled/1','priorStage':PARENT,'geometry':GEO,'providerArchive':PACKSET,'providerParser':PARSER,'regions':{k:h(v) for k,v in regions.items()},'packs':proof['packHashes'],'prior27Unchanged':True,'removedPriorProviders':sorted(REMOVED),'addedProviders':sorted(ADDED),'changedPriorProviders':sorted(CHANGED),'enabled':['vanilla'],'orderedDisabled':['file/'+k for k in sorted(names)],'levelDatSha256':h(level),'loadAudit':load_audit(packs),'nativeMetadata':native(level,spawn,packs,java,server),'nativeSourceWater':5,'officialParserFunctions':parsed['functions'],'officialParserReferences':parsed['references'],'newMutationAuthority':False,'nativeHostMounted':False,'serverStarted':False,'eulaAccepted':False,'mountAuthorized':False,'visualApproval':False,'notAPlayableRelease':True}
    files={ROOT+k:v for k,v in regions.items()};files.update({ROOT+'datapacks/'+k:v for k,v in packs.items()});files[ROOT+'level.dat']=level
    files['STAGED-Review-Proof.json']=js(result);files['Prior-32-Review-Proof.json']=before['STAGED-Review-Proof.json'];files['Provider-Review-Proof.json']=p['Review-Proof.json'];files['Provider-Parser-Proof.json']=parser;files['Geometry-Review-Proof.json']=g['geometry-receipt.json'];files['README.txt']=b'OFF geometry with all 33 optional packs disabled, no native authority or launch. Not a playable release.\n'
    raw=bundle(files);need(read(raw,h(raw))==files,'staged archive bytes differ');return raw,result
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('prior','geometry','providers','parser','server','out'):p.add_argument(k,type=Path)
    p.add_argument('--java',default='java');a=p.parse_args();raw,proof=assemble(a.prior.read_bytes(),a.geometry.read_bytes(),a.providers.read_bytes(),a.parser.read_bytes(),a.java,a.server)
    with a.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':h(raw),**proof},indent=2))
