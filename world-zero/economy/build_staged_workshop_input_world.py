"""Separate 32-disabled pack stage with exact current player menu bridge.
No geometry change, no activation, no live payment or installed authority.
"""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import gzip,json,os,re,subprocess
import build_staged_late_commercial_world as late
from build_staged_v3_regional_world import parse_level,WORLD as CODE_ROOT
from stormfern_usable_repair_reserve import read,bundle,js,need
from build_exploration_save import serialize
from check_pack_set import inspect
from verify_with_minecraft import SERVER_SHA256,JAR_PATH

PARENT='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260'
LEVEL='a908407577e33a5f82cc916bd3ff15a01f88704a08abf4dfdf5583a2e0d08eed'
INPUT='c6cba140e9bb7e4cbb237df9727f05f2d16eb287dd1ae06b04be3f142267c1a6'
INPUT_NAME='ORIGINS-Native-Workshop-Input-OFF.zip'
WORLD='ORIGINS-Staged-Late-Workshop-OFF/'
TITLE='ORIGINS | Staged Late Workshop Review OFF'
def h(raw):return sha256(raw).hexdigest()
def metadata(raw,previous,names):
    need(h(raw)==LEVEL and len(previous)==31 and len(names)==32 and set(names)==set(previous)|{INPUT_NAME},'wrong distinct 32 roster')
    nbt,old=parse_level(raw);a={'Enabled':['vanilla'],'Disabled':['file/'+k for k in previous]};b={'Enabled':['vanilla'],'Disabled':['file/'+k for k in names]}
    need(old['DataPacks']==a and old['GameType']==2 and old['DataVersion']==3955 and 'Player' not in old,'not pristine prior stage')
    for key,x,y in (('DataPacks',a,b),('LevelName',old['LevelName'],TITLE)):
        old_tag,new_tag=serialize(key,x),serialize(key,y);need(nbt.count(old_tag)==1,'wrong raw metadata field');nbt=nbt.replace(old_tag,new_tag,1)
    result=gzip.compress(nbt,mtime=0);back,actual=parse_level(result)
    need(back==nbt and actual=={**old,'DataPacks':b,'LevelName':TITLE},'non-metadata change')
    return result,tuple(actual['Spawn'+k] for k in 'XYZ')
def loads(packs):
    funcs={};entries=[]
    for k,raw in packs.items():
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
    need((len(entries),len(seen),len(armed))==(31,51,37) and set(host)=={'scoreboard players set #native_host owic_host 0','scoreboard players set #native_host owfn_host 0'},'wrong exact 32 load closure')
    return {'entries':31,'transitiveLoadFunctions':51,'armedZeroWrites':37,'nativeHostZeroWrites':2,'nativeLoadExecuted':False}
def native(level,spawn,packs,java,server):
    need(h(server.read_bytes())==SERVER_SHA256,'exact official native metadata source')
    with TemporaryDirectory(prefix='origins-staged-workshop-32-') as td:
        path=Path(td);p=path/'level.dat';p.write_bytes(level);order=path/'order.txt';order.write_text(''.join('file/'+k+'\n' for k in sorted(packs)))
        with ZipFile(server) as z:cp=os.pathsep.join(z.extract(n,path) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts)
        proc=subprocess.run([java,'-Xmx650m','-cp',cp,str(CODE_ROOT/'qa/VanillaStagedWorkshopMetadataAudit.java'),str(p),*map(str,spawn),str(order)],cwd=path,check=True,capture_output=True,text=True,timeout=90)
        need('1 enabled vanilla, 32 exact ordered disabled packs, native roundtrip equal.' in proc.stdout,'official metadata parser did not attest exact roster')
        d=path/'packs';d.mkdir();paths=[]
        for k,v in sorted(packs.items()):
            p=d/k;p.write_bytes(v);paths.append(p)
        f,t,r=inspect(paths);need((f,t,r)==(1478,3,2393),'wrong 32 actual standalone linkage')
        return {'nativeMetadataRoundtrip':True,'exactServerSHA':SERVER_SHA256,'actualFunctions':f,'actualTags':t,'actualReferences':r,'serverStarted':False}
def assemble(parent,input_pack,java,server):
    need(h(parent)==PARENT and h(input_pack)==INPUT,'exact prior stage and menu source')
    d=read(parent,PARENT);p=json.loads(d['STAGED-Review-Proof.json'])
    need(p['geometry']==late.GEO and p['serverStarted'] is False and p['mountAuthorized'] is False and len(p['packs'])==31 and len(p['regions'])==55,'invalid predecessor')
    src=json.loads(read(input_pack,INPUT)['origins-native-workshop-input.json'])
    need(src['geometry']==late.GEO and src['active'] is False and src['mutationAuthority'] is False and src['nativeHostMounted'] is False
        and len(src['orders'])==24 and sum(v['kind']=='craft' for v in src['orders'].values())==15 and sum(v['kind']=='field' for v in src['orders'].values())==9,'wrong 24 request menu')
    packs={k:d[late.WORLD+'datapacks/'+k] for k in p['packs']};regions={k:d[late.WORLD+'region/'+Path(k).name] for k in p['regions']}
    need({k:h(v) for k,v in packs.items()}==p['packs'] and {k:h(v) for k,v in regions.items()}==p['regions'],'prior package bytes lost')
    packs[INPUT_NAME]=input_pack;level,spawn=metadata(d[late.WORLD+'level.dat'],sorted(p['packs']),sorted(packs))
    proof={'schema':'origins/staged-late-workshop-32-disabled/1','priorStage':PARENT,'geometry':late.GEO,'inputSource':INPUT,
        'regions':p['regions'],'packs':{k:h(v) for k,v in sorted(packs.items())},'prior31PackBytesExact':True,'all55RegionBytesExact':True,
        'enabled':['vanilla'],'orderedDisabled':['file/'+k for k in sorted(packs)],'levelDatSha256':h(level),'loadAudit':loads(packs),'nativeMetadata':native(level,spawn,packs,java,server),
        'craftRequestChoices':15,'fieldRequestChoices':9,'newMutationAuthority':False,'nativeHostMounted':False,'serverStarted':False,'eulaAccepted':False,'mountAuthorized':False,'visualApproval':False,'notAPlayableRelease':True}
    files={WORLD+'region/'+Path(k).name:v for k,v in regions.items()};files.update({WORLD+'datapacks/'+k:v for k,v in packs.items()});files[WORLD+'level.dat']=level
    files['STAGED-Review-Proof.json']=js(proof);files['Prior-31-Review-Proof.json']=d['STAGED-Review-Proof.json'];files['Canonical-Source-Verification.json']=d['Canonical-Source-Verification.json']
    for k,v in d.items():
        if k.startswith('PROOFS/'):files[k]=v
    files['README.txt']=b'OFF staged 32-provider menu source. All previous geometry and packs exact. No native input acknowledgement, mutation, authorization or server.\n'
    raw=bundle(files);need(read(raw,h(raw))==files,'staged payload changed')
    return raw,proof
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','input','server','out'):p.add_argument(k,type=Path)
    p.add_argument('--java',default='java');a=p.parse_args();raw,proof=assemble(a.parent.read_bytes(),a.input.read_bytes(),a.java,a.server)
    with a.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':h(raw),**proof},indent=2))
