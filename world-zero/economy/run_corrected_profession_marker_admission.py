#!/usr/bin/env python3
"""Reproducible detached native terrain/marker + worker/cache cross-wire.
Input classpath must contain the actual corrected native build plus official
Minecraft/Cobblemon/Fabric classpath. Uses detached test-only identity/key
fixtures; never installs into a server or accepts production authorization."""
from pathlib import Path
import argparse,hashlib,hmac,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
def run(cmd,**kw):return subprocess.run(cmd,cwd=ROOT,check=True,**kw)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for field in ('classpath','woodland','providers','cobblemon','output'):p.add_argument('--'+field,required=True)
 args=p.parse_args();out=Path(args.output).absolute();out.mkdir(mode=0o700);classes=out/'classes';classes.mkdir()
 cp=str(classes)+os.pathsep+args.classpath;src=ROOT/'world-zero/economy/native/workshop'
 run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp,'-d',str(classes),*[str(src/x) for x in ('CorrectedResourceMarkerSaveTest.java','CorrectedProfessionAdmissionCacheTest.java','CorrectedOfflineResourceMarkerCandidate.java')]])
 golden=out/'combined-native.log'
 with golden.open('w') as f:run(['java','-cp',cp,'origins.workshop.CorrectedResourceMarkerSaveTest','combined'],stdout=f,stderr=subprocess.STDOUT)
 rows=[json.loads(s.split('CORRECTED_RESOURCE_MARKER_GOLDEN ',1)[1]) for s in golden.read_text().splitlines() if 'CORRECTED_RESOURCE_MARKER_GOLDEN ' in s]
 assert len(rows)==22
 k=b'm'*32;key=out/'detached-fixture-only.key';key.write_bytes(k);key.chmod(0o600)
 seats=out/'detached-fixture-only-seats.json';seats.write_text(json.dumps([dict(seat=json.loads(r['seat']),tag=hmac.digest(k,b'origins/corrected-native-resource-marker-source/1\0'+r['seat'].encode(),'sha256').hex()) for r in rows]))
 candidate=out/'OFF-companion';run(['java','-cp',cp,'origins.workshop.CorrectedOfflineResourceMarkerCandidate',str(Path(args.woodland).resolve()),str(seats),str(key),str(candidate)])
 cache=out/'cache-wire.txt';env=dict(os.environ,ORIGINS_CORRECTED_WOODLAND=str(Path(args.woodland).resolve()),ORIGINS_CORRECTED_PROVIDER_CONTAINER=str(Path(args.providers).resolve()),ORIGINS_CORRECTED_COBBLEMON=str(Path(args.cobblemon).resolve()),ORIGINS_COMBINED_MARKERS_GOLDEN=str(golden),ORIGINS_OFFLINE_RESOURCE_MARKER_CANDIDATE=str(candidate),ORIGINS_PROFESSION_ADMISSION_CACHE_FIXTURE=str(cache),PYTHONPATH=os.pathsep.join(str(ROOT/x) for x in ('world-zero','world-zero/economy','world-zero/runtime','world-zero/encounters','world-zero/encounters/native_pair')))
 run([sys.executable,'-m','unittest','test_corrected_profession_admission'],env=env)
 run(['java','-cp',cp,'origins.workshop.CorrectedProfessionAdmissionCacheTest',str(cache)])
 key.unlink()
 print('PASS: detached native exact 22-marker companion, separate reviewed OFF worker proof and Java control cache')
if __name__=='__main__':main()
