"""Compile and, only when explicitly authorized, launch one ephemeral F005 physical QA."""
import argparse
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'qa'))
from run_alpha_onboarding_headless import (Console, HOSTED_ARCHIVE, WORLD, exact, extract,
                                           need, properties, reviewed_source, stage_exact_cache)

WET='a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa'
MC='a67d4f4f121e3be617c61c60d728e6ea8a6f9a9771a8072076272b354ba75e96'
NS='origins_meltwater_fixture:'
ARM='meltwater-fit-one-shot.arm'
TOKEN='865e/a73d F005 Lower Meltwater Pocket native physical QA only'
CELLS=((-1288,-442),(-1287,-442),(-1288,-441),(-1287,-441),(-1286,-441))
PACK='ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip'
PREFIX='ORIGINS_MELTWATER_FIT '
POLICY={'server-ip':'127.0.0.1','online-mode':'true','white-list':'true','enforce-whitelist':'true',
        'enforce-secure-profile':'true','enable-query':'false','enable-rcon':'false',
        'enable-command-block':'false','level-name':WORLD}
META={'schemaVersion':1,'id':'origins_meltwater_fit_qa','version':'0.0.1',
      'environment':'server','entrypoints':{'server':['origins.fishing.qa.MeltwaterFit']},
      'depends':{'minecraft':'1.21.1','fabricloader':'0.20.1','cobblemon':'1.8.4'}}

def compile_mod(a,root):
    exact(a.intermediary,MC)
    classes=root/'qa-classes'
    classes.mkdir()
    # API classes are embedded in the vetted Fabric outer jar.
    outer=next((root/'mods').glob('fabric-api-*.jar'))
    nested=[]
    with ZipFile(outer) as z:
        for name in z.namelist():
            if re.fullmatch(r'META-INF/jars/fabric-(?:api-base|lifecycle-events-v1)-[\w.+-]+\.jar',name):
                out=classes/Path(name).name
                out.write_bytes(z.read(name))
                nested.append(out)
    need(len(nested)==2,'exact nested Fabric API unavailable')
    deps=[a.intermediary,*nested,*sorted((root/'mods').glob('*.jar')),*sorted((root/'libraries').rglob('*.jar'))]
    subprocess.run([str(a.jdk/'javac'),'-proc:none','-cp',':'.join(map(str,deps)),
                    '-d',str(classes),str(HERE/'MeltwaterFit.java')],check=True)
    with ZipFile(root/'mods/origins-meltwater-fit-qa.jar','x') as z:
        z.writestr('fabric.mod.json',json.dumps(META))
        for f in sorted(classes.rglob('*.class')):
            z.write(f,f.relative_to(classes))

def scenario(c,root):
    c.empty()
    need(not c.forced(),'preexisting chunk tickets')
    held=[]
    wet=False
    try:
        for x,z in CELLS:
            box=x//16,z//16
            if box not in held:
                c.send(f'execute in minecraft:overworld run forceload add {x} {z}')
                held.append(box)
        need(c.forced()==set(held),'missing temporary owned tickets')
        c.retry(NS+'guard/fresh')
        c.function(NS+'operator/arm')
        c.function(NS+'operator/place')
        wet=True
        c.retry(NS+'verify/wet')
        # Atomic single-shot arming; nothing to process before this operator step.
        arm=root/ARM
        tmp=root/(ARM+'.tmp')
        with tmp.open('x') as f: f.write(TOKEN)
        tmp.rename(arm)
        line=c.wait(lambda l:PREFIX+'SPAWNED' in l or PREFIX+'REFUSED' in l,'single exact typed native F005 insertion')
        need(PREFIX+'SPAWNED' in line,line.strip())
        end=c.wait(lambda l:PREFIX+'PASS' in l or PREFIX+'REFUSED' in l,'full anchored wet fit window')
        need(PREFIX+'PASS ticks=24 touchingWaterTicks=24 maxLocalPokemon=1 cleanup=empty' in end,end.strip())
        need(not arm.exists(),'arm was not consumed')
        return {'spawnedWitness':line.strip(),'windowWitness':end.strip()}
    finally:
        (root/ARM).unlink(missing_ok=True)
        c.function(NS+'operator/disarm')
        c.empty()
        if wet:
            c.function(NS+'verify/wet')
            for x,z in CELLS:
                c.send(f'execute in minecraft:overworld run setblock {x} 104 {z} minecraft:tuff replace')
            c.function(NS+'guard/fresh')
        for x,z in held:
            c.send(f'execute in minecraft:overworld run forceload remove {x*16} {z*16}')
        need(not c.forced(),'temporary owned tickets leaked')
        c.empty()

def run(a):
    need(reviewed_source(a.archive)==HOSTED_ARCHIVE,'approved hosted 865e only')
    exact(a.fixture,WET)
    with TemporaryDirectory(prefix='origins-meltwater-physical-') as tmp:
        root=Path(tmp)
        extract(a.archive,root)
        cached=stage_exact_cache(a.cache,root)
        compile_mod(a,root)
        if not a.accept_eula_for_this_fixture:
            return {'compiledExactWithoutBoot':True,'verifiedCacheFiles':cached}
        with (root/WORLD/'datapacks'/PACK).open('xb') as f: f.write(a.fixture.read_bytes())
        props=root/'server.properties'
        original=properties(props)
        need(all(original.get(k)==v for k,v in POLICY.items()) and original['server-port']=='25565',
             'source not a private empty-list online fixture')
        need(json.loads((root/'whitelist.json').read_text())==[],'unexpected whitelist entries')
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0))
            port=sock.getsockname()[1]
        props.write_text(props.read_text().replace('server-port=25565\n',f'server-port={port}\n'))
        (root/'ops.json').write_text('[]\n')
        with (root/'eula.txt').open('x') as f: f.write('eula=true\n')
        with subprocess.Popen([str(a.jdk/'java'),'-Xmx3200m','-Dorigins.qa.meltwater.fit=true',
               '-jar','fabric-server.jar','nogui'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
               stderr=subprocess.STDOUT,text=True,bufsize=1) as proc:
            c=Console(proc)
            try:
                c.wait(lambda l:bool(re.search(r'\bDone \([\d.]+s\)!',l)),'Fabric ready',150)
                need(any('Loading Minecraft 1.21.1 with Fabric Loader 0.20.1' in l for l in c.lines)
                     and any('- cobblemon 1.8.4' in l for l in c.lines),'pinned native runtime not observed')
                need(not any(PREFIX in l for l in c.lines),'probe unexpectedly ran without arm')
                proof=scenario(c,root)
                c.send('save-all flush')
                c.wait(lambda l:'Saved the game' in l,'clean save')
            finally:
                try:
                    if proc.poll() is None:
                        c.send('stop')
                        proc.wait(timeout=25)
                except (OSError,ValueError,subprocess.TimeoutExpired):
                    if proc.poll() is None:
                        proc.kill()
                        proc.wait(timeout=10)
                c.reader.join(timeout=3)
                a.log.write_text(''.join(c.lines))
        need(proc.returncode==0 and any('All dimensions are saved' in l for l in c.lines),'unclean shutdown')
        need(sum(PREFIX+'SPAWNED' in l for l in c.lines)==1 and not any('joined the game' in l for l in c.lines),
             'unexpected duplicate insertion or player join')
        pdata=root/WORLD/'playerdata'
        need(not pdata.exists() or not any(pdata.iterdir()),'unexpected player records')
        return {'schema':'origins/meltwater-f005-physical-qa/1','hostedSha256':HOSTED_ARCHIVE,'wetSha256':WET,
                'verifiedCacheFiles':cached,'players':0,'physicalFitOnly':True,'cleanupResetDisarmed':True,
                'noAiNoGravity':True,'cleanStop':True,'fishCatchVerified':False,'naturalSpawnVerified':False,
                'captureOrBattleVerified':False,'rewardsVerified':False,**proof}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('archive','fixture','cache','intermediary','jdk','report','log'):
        p.add_argument(key,type=Path)
    p.add_argument('--accept-eula-for-this-fixture',action='store_true')
    a=p.parse_args()
    try:
        result=run(a)
    except Exception as e:
        a.report.write_text(json.dumps({'passes':False,'reason':str(e)},indent=2)+'\n')
        raise
    a.report.write_text(json.dumps({'passes':True,**result},indent=2)+'\n')

if __name__=='__main__': main()
