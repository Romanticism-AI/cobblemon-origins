#!/usr/bin/env python3
"""Detached exact earned Alchemy/Salve worker→native receipt→worker replay.
No live player authentication, no production key or operation."""
from pathlib import Path
import argparse,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for field in ('classpath','woodland','providers','cobblemon','markers','output'):p.add_argument('--'+field,required=True)
 a=p.parse_args();out=Path(a.output).absolute();out.mkdir(mode=0o700);classes=out/'classes';classes.mkdir()
 cp=str(classes)+os.pathsep+a.classpath;src=ROOT/'world-zero/economy/native/workshop'
 def run(cmd,**kwargs):subprocess.run(cmd,cwd=ROOT,check=True,**kwargs)
 names=('CorrectedAlchemyPaidWireFixture','CorrectedSalveUseWireFixture','CorrectedAlchemyRuntimeCacheTest','CorrectedSalveRuntimeCacheTest')
 run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*[str(src/(n+'.java')) for n in names]])
 alchemy=out/'alchemy.json';salve=out/'salve.json';acache=out/'alchemy-cache.txt';scache=out/'salve-cache.txt'
 env=dict(os.environ,ORIGINS_CORRECTED_WOODLAND=str(Path(a.woodland).resolve()),ORIGINS_CORRECTED_PROVIDER_CONTAINER=str(Path(a.providers).resolve()),ORIGINS_CORRECTED_COBBLEMON=str(Path(a.cobblemon).resolve()),ORIGINS_CORRECTED_RESOURCE_MARKERS_GOLDEN=str(Path(a.markers).resolve()),ORIGINS_ALCHEMY_WORKER_NATIVE_CASE=str(alchemy),ORIGINS_SALVE_WORKER_NATIVE_CASE=str(salve),ORIGINS_ALCHEMY_RUNTIME_CACHE_FIXTURE=str(acache),ORIGINS_SALVE_RUNTIME_CACHE_FIXTURE=str(scache),PYTHONPATH=os.pathsep.join(str(ROOT/x) for x in ('world-zero','world-zero/economy','world-zero/runtime','world-zero/encounters','world-zero/encounters/native_pair')))
 # Prevent inherited unrelated fixture aliases from changing this run.
 env.pop('ORIGINS_ALCHEMY_ACTUAL_WORKER_GOLDEN',None);env.pop('ORIGINS_SALVE_ACTUAL_WORKER_GOLDEN',None)
 test=[sys.executable,'-m','unittest','test_corrected_alchemy_worker'];run(test,env=env)
 for name,case,key in ((names[0],alchemy,'ORIGINS_ALCHEMY_ACTUAL_WORKER_GOLDEN'),(names[1],salve,'ORIGINS_SALVE_ACTUAL_WORKER_GOLDEN')):
  log=case.with_suffix('.native.log')
  with log.open('w') as f:run(['java','-cp',cp,'origins.workshop.'+name,str(case),'actual-worker-fixture'],stdout=f,stderr=subprocess.STDOUT)
  env[key]=str(log)
  # Salve custody is derived from actual released Alchemy native file hash.
  # Recompute downstream case after replacing synthetic predecessor with native proof.
  if key=="ORIGINS_ALCHEMY_ACTUAL_WORKER_GOLDEN":run(test,env=env)
 run(test,env=env)
 run(['java','-cp',cp,'origins.workshop.'+names[2],str(acache),str(alchemy),Path(str(alchemy)+'.custody').read_text()])
 run(['java','-cp',cp,'origins.workshop.'+names[3],str(scache),str(salve)+'.request',str(salve)])
 print('PASS actual independently earned paid Alchemy and paid consumed Salve, native same-file proofs and Java worker custody gates (detached)')
if __name__=='__main__':main()
