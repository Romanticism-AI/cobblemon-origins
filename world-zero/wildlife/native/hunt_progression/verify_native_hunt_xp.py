"""Pinned official detached Fabric XP profile codec, never a server."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,subprocess,sys,hmac,re
HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[2]
sys.path.insert(0,str(WORLD/'fishing/native/settlement'))
from compile_rebuilt_reference import REMAPPER,PINS
def h(p):return sha256(p.read_bytes()).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def verify(base,java):
    pins={n:base/(n+'.jar') for n in ('mojang','loader','intermediary','fabric')}
    for n,p in pins.items():need(h(p)==PINS[n],'wrong pinned '+n)
    with TemporaryDirectory(prefix='origins-hunt-xp-native-') as t:
        root=Path(t);libs=root/'libs';libs.mkdir();out=root/'classes';out.mkdir()
        with ZipFile(pins['loader']) as z:
            for r in json.loads(z.read('fabric-installer.json'))['libraries']['common']:
                _,a,v=r['name'].split(':');p=base/'loader-libs'/f'{a}-{v}.jar';need(h(p)==r['sha256'],'wrong loader dep');(libs/p.name).write_bytes(p.read_bytes())
        with ZipFile(pins['mojang']) as z:
            (root/'official-inner.jar').write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
            for n in z.namelist():
                if n.startswith('META-INF/libraries/') and n.endswith('.jar'):
                    p=libs/Path(n).name;need(not p.exists(),'duplicate library');p.write_bytes(z.read(n))
        with ZipFile(pins['fabric']) as z:(root/'attachments.jar').write_bytes(z.read('META-INF/jars/fabric-data-attachment-api-v1-0.116.19.jar'))
        need(h(root/'attachments.jar')=='be82f39308c882c8ba66944d20d55aac94807552a88e7d6794bb226b2c40d0f2','attachment pin')
        (root/'RemapOnly.java').write_text(REMAPPER)
        def cp(*a):return os.pathsep.join(map(str,(*a,*sorted(libs.glob('*.jar')))))
        subprocess.run([java,'-Xmx600m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-Dfabric.runtimeMappingNamespace=intermediary','-cp',cp(pins['loader'],pins['intermediary']),str(root/'RemapOnly.java')],cwd=root,check=True,stdout=sys.stderr,timeout=100)
        native=root/'remapped/.fabric/remappedJars/minecraft-1.21.1-0.20.1/server-intermediary.jar'
        # Detached codec runner deliberately has no Cobblemon, origin-native or common-owner host.
        # Those coupled classes are compiled by compile_rebuilt_reference, not silently stubbed.
        coupled={'Stage33ClassProfileView.java','Stage33OriginCombatView.java','Stage33NineTalentCombatView.java','Stage33NineTalentCombatViewTest.java','Stage33NineTalentCommonHost.java','CorrectedNineTalentSave.java','CorrectedNineTalentCombatProof.java','CorrectedNineTalentBudgetTest.java','CorrectedNineTalentMenu.java','CorrectedNineTalentRuntime.java','CorrectedNineTalentCommand.java','CorrectedNineTalentCommandTest.java','CorrectedCharacterTalentUnit.java'}
        sources=sorted(p for p in HERE.glob('*.java') if p.name not in coupled)
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-Werror','-Xlint:all,-classfile','-source','21','-target','21','-cp',cp(native,root/'attachments.jar'),'-d',str(out),*map(str,sources)],cwd=root,check=True,timeout=70)
        result=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',cp(out,native,root/'attachments.jar'),'origins.huntxp.HuntXpNativeSaveTest'],cwd=root,text=True,timeout=70)
        need('exact native XP curve/milestone/receipt/Fabric compressed same-player fixture and no inventory change; no live save' in result,'missing exact native fixture')
        mirror=subprocess.check_output([java,'-ea','-cp',cp(out,native,root/'attachments.jar'),'origins.huntxp.HuntXpScoreMirrorTest'],cwd=root,text=True,timeout=30)
        need('absolute XP mirror and partial-write repeat' in mirror,'missing native mirror fixture')
        wire=subprocess.check_output([java,'-ea','-cp',cp(out,native,root/'attachments.jar'),'origins.huntxp.HuntXpCommitWireTest'],cwd=root,text=True,timeout=30)
        need('exact native HMAC wire/opaque mirror/default-key cases' in wire,'missing current HMAC fixture')
        fifty=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',cp(out,native,root/'attachments.jar'),'origins.huntxp.FiftyHuntXpNativeTest'],cwd=root,text=True,timeout=70)
        need('native stage33 separate attachment' in fifty,'missing independent stage33 native fixture')
        selected=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',cp(out,native,root/'attachments.jar'),'origins.huntxp.SelectedScopeMigrationTest'],cwd=root,text=True,timeout=70)
        need('same sole earned attachment' in selected,'missing independent selected same-file migration fixture')
        policy_file=WORLD/'qa/evidence/Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json';policy_raw=policy_file.read_bytes()
        need(sha256(policy_raw).hexdigest()=='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74','wrong final corrected population policy')
        realm={'Articuno':1,'Zapdos':2,'Moltres':3};expected_sites={r['slot']:realm[r['realm']]*100+r['level'] for r in json.loads(policy_raw)['rows'] if r['disposition']=='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE'}
        source_sites={k:int(v) for k,v in re.findall(r'Map.entry\("([^"]+)",(\d+)\)',(HERE/'SelectedOrdinarySiteLevels.java').read_text())}
        need(len(expected_sites)==40 and expected_sites==source_sites,'selected-only native XP slot/cohort drift')
        selected_fixture=root/'selected-ordinary-xp-fixture'
        selected_hunt=subprocess.check_output([java,'-Xmx450m','-XX:+UseSerialGC','-XX:ActiveProcessorCount=2','-ea','-cp',cp(out,native,root/'attachments.jar'),'origins.huntxp.SelectedHuntXpCommitWireTest',str(selected_fixture)],cwd=root,text=True,timeout=70)
        need('live mirror absent and signer denied' in selected_hunt,'missing selected native mirror refusal')
        marker_raw=(selected_fixture/'marker.json').read_bytes();marker=json.loads(marker_raw);receipt_raw=(selected_fixture/'detached-receipt.json').read_bytes();domain,receipt=json.loads(receipt_raw)
        canonical=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')
        need(marker_raw==canonical(marker) and receipt_raw==canonical([domain,receipt]) and domain=='ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-XP-SAVED-V1' and receipt['markerSha']==sha256(marker_raw).hexdigest() and receipt['after']=={k:marker[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','outcome')} and marker['claim']==sha256(canonical(['ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-XP-POLICY-V1',marker['scope'],marker['terminal']])).hexdigest() and hmac.compare_digest(hmac.digest(bytes([71])*32,receipt_raw,'sha256').hex(),(selected_fixture/'detached-receipt.hmac').read_text()),'selected detached native/Python canonical XP wire mismatch')

        return {'schema':'origins/hunt-xp-native-detached-save/1','inputs':{n:h(p) for n,p in pins.items()},'nativeDerived':h(native),'source':{p.name:h(p) for p in sources},'coupledSourcesVerifiedByFullNativeRunner':sorted(coupled),'test':result.strip(),'mirrorTest':mirror.strip(),'wireTest':wire.strip(),'fiftyTest':fifty.strip(),'selectedScopeMigrationTest':selected.strip(),'selectedHuntXpTest':selected_hunt.strip(),'selectedDetachedNativePythonWireMatch':True,'selectedCorrectedStaticSites':40,'nativeEffect':False,'serverStarted':False,'hostRegistered':False,'nativeXpAwarded':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('--java',default='java');a=p.parse_args();print(json.dumps(verify(a.inputs.resolve(),a.java),indent=2))
