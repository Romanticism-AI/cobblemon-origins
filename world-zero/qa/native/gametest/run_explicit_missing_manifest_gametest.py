"""Verify the separate explicitly installed candidate refuses native startup
without independently supplied manifest. Disposable stock no-client fixture
only; no credentials, production world, EULA change or gameplay activation.
"""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
import json, os, shutil, subprocess
from run_integrated_dormant_gametest import PINS, GAME_TEST,h,need

def run(inputs,out,artifact,readiness,gametest,java='java'):
    inputs=inputs.resolve(strict=True);artifact=artifact.resolve(strict=True);readiness=readiness.resolve(strict=True);gametest=gametest.resolve(strict=True);out=out.resolve()
    need(not out.exists() and 'mods' not in out.parts,'new isolated test directory')
    r=json.loads(readiness.read_bytes())
    need(r['candidateJarSha256']==h(artifact.read_bytes()) and r['entrypointPresent'] is True and r['actualActivePermit'] is False and r['alphaReady'] is False and h(gametest.read_bytes())==GAME_TEST,'exact explicit OFF artifact')
    with ZipFile(artifact) as z:
        m=json.loads(z.read('fabric.mod.json'))
        need(m['entrypoints']=={'server':['origins.nativeproof.CorrectedPrivateRuntimeEntrypoint']} and m['environment']=='server','exact single private entrypoint')
    paths={k:inputs/(k+'.jar') for k in PINS}
    for k,p in paths.items():need(h(p.read_bytes())==PINS[k],'wrong official input '+k)
    out.mkdir(mode=0o700);mods=out/'mods';mods.mkdir();libs=out/'libs';libs.mkdir()
    with ZipFile(paths['loader']) as z:deps=json.loads(z.read('fabric-installer.json'))['libraries']['common']
    selected=[]
    for d in deps:
        _,name,version=d['name'].split(':');name=name+'-'+version+'.jar';raw=(inputs/'loader-libs'/name).read_bytes();need(h(raw)==d['sha256'],'wrong official loader dependency')
        p=libs/name;p.write_bytes(raw);selected.append(p)
    for source,name in ((paths['fabric'],'fabric-api.jar'),(paths['cobblemon'],'cobblemon.jar'),(gametest,'fabric-gametest-api.jar'),(artifact,'origins-explicit-off.jar')):shutil.copyfile(source,mods/name)
    (out/'server.properties').write_text('server-ip=127.0.0.1\nonline-mode=true\nenable-rcon=false\nenable-query=false\nserver-port=25592\n')
    cp=os.pathsep.join(map(str,(paths['loader'],paths['intermediary'],*selected)))
    env={k:v for k,v in os.environ.items() if k not in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS')}
    log=out/'native-explicit-denial.log'
    with log.open('xb') as stream:
        res=subprocess.run([java,'-Xmx1300m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric-api.gametest','-Dfabric.gameJarPath='+str(paths['mojang']),'-cp',cp,'net.fabricmc.loader.impl.launch.server.FabricServerLauncher','nogui'],cwd=out,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=240)
    raw=log.read_bytes();s=raw.decode(errors='replace')
    need(res.returncode!=0 and 'explicit private runtime is not authorized or not ready' in s and 'explicit private runtime configuration missing' in s and 'CorrectedPrivateRuntimeEntrypoint.onInitializeServer' in s,'native explicit refusal was not observed')
    need('Done (' not in s and not (out/'world'/'level.dat').exists(),'unauthorized candidate reached world readiness')
    receipt={'schema':'origins/native-explicit-missing-manifest-denial/1','actualNativeLauncherExecuted':True,'nativeEntrypointRefusedMissingIndependentAuthorization':True,'nativePrivateRuntimeActivated':False,'nativeAuthenticatedClientObserved':False,'worldReadinessObserved':False,'alphaReady':False,'returnCode':res.returncode,'artifactSha256':h(artifact.read_bytes()),'readinessSha256':h(readiness.read_bytes()),'logSha256':h(raw),'runnerSourceSha256':h(Path(__file__).read_bytes()),'actualNativeInputs':PINS}
    (out/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
    return receipt
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('out',type=Path);p.add_argument('--artifact',type=Path,required=True);p.add_argument('--readiness',type=Path,required=True);p.add_argument('--gametest',type=Path,required=True);p.add_argument('--java',default='java');a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2,sort_keys=True))
