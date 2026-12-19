"""Compile the pure writers and verify their synthetic prefix and sealed pilot."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from check_private_player_journal import check, raw, read_json
from check_private_arrival_pilot import SCENARIO, check as check_pilot


def require(condition,label):
    if not condition: raise AssertionError(label)


def run(jdk):
    with TemporaryDirectory(prefix='origins-private-writer-') as temp:
        root=Path(temp)
        out=root/'java-classes'
        compiler = [str(jdk/'javac')] if (jdk/'javac').is_file() else [
            str(jdk/'java'), '-m', 'jdk.compiler/com.sun.tools.javac.Main']
        subprocess.run([*compiler,'-Xlint:all','-Werror',*(['--release','21'] if len(compiler)==1 else
                          ['-source','21','-target','21']),'-d',str(out),
                        *map(str,[HERE/name for name in ('PrivateLifecycle.java','PrivateJournalWriter.java',
                                                        'PrivateJournalWriterTest.java','ArrivalClassSnapshot.java',
                                                        'PlainTriggerIntent.java','ArrivalClassWitness.java',
                                                        'ArrivalClassWitnessTest.java','PrivateArrivalPilotTest.java')])],check=True,timeout=25)
        note=subprocess.check_output([str(jdk/'java'),'-cp',str(out),
                            'origins.qa.lifecycle.PrivateJournalWriterTest',str(root)],text=True,timeout=15)
        trust={'schema':'origins/private-client-trust/1','mode':'fixture','run':'1'*32,
                'source_revision':'2'*40,'world_sha256':'3'*64,'packset_sha256':'4'*64,'collector':'5'*32}
        key=bytes([73])*32 # synthetic fixture only
        journal=root/'fixture.ndjson'
        content=journal.read_bytes().splitlines()
        require(all(line==raw(read_json(line)) for line in content),'noncanonical writer bytes')
        result=check(journal,trust,key)
        require(result['valid_chain'] and result['events_checked']==5 and result['scope']=='fixture',
                'existing Python verification did not check the exact chain')
        require(not result['authenticated_client_verified'] and not result['fixture_verified'] and result['pending'],
                'lifecycle prefix claimed completion')
        require(not check(root/'aborted.ndjson',trust,key)['authenticated_client_verified'],'aborted prefix credited')
        for path,k in ((root/'partial.ndjson',key),(journal,bytes(32))):
            try: check(path,trust,k)
            except ValueError: pass
            else: raise AssertionError('partial record or wrong authentication key accepted')
        damaged=root/'tampered.ndjson'
        damaged.write_bytes(journal.read_bytes().replace(b'"tick":24',b'"tick":25',1))
        try: check(damaged,trust,key)
        except ValueError: pass
        else: raise AssertionError('tampered signed record accepted')
        pilot_root=root/'pilot'
        pilot_root.mkdir(mode=0o700)
        subprocess.run([str(jdk/'java'),'-cp',str(out),'origins.qa.lifecycle.PrivateArrivalPilotTest',
                        str(pilot_root)],check=True,timeout=15)
        scope=dict(trust,schema='origins/private-arrival-pilot/1',scenario=SCENARIO,preflight_sha256='6'*64)
        pilot_key=b'0123456789abcdef0123456789abcdef' # synthetic fixture only
        pilot_journal=pilot_root/'arrived.jsonl'
        require(all(line==raw(read_json(line)) for line in pilot_journal.read_bytes().splitlines()),
                'noncanonical sealed pilot')
        expected=(pilot_root/'expected.txt').read_text().strip()
        report=check_pilot(pilot_journal,scope,pilot_key,expected)
        require(report['fixture_arrival_choice_verified'] and report['events_checked']==8
                and not report['authenticated_arrival_choice_verified'] and not report['authenticated_client_verified'],
                'pilot did not remain scoped to a synthetic Arrival')
        pilot_negative=[path for path in pilot_root.glob('*.jsonl') if path != pilot_journal]
        require(len(pilot_negative)==8,'missing Java pilot negative controls')
        for path in pilot_negative:
            try: check_pilot(path,scope,pilot_key,expected)
            except ValueError: pass
            else: raise AssertionError('aborted native pilot accepted')
        return {'syntheticArrivalPilotRecords':report['events_checked'],'pilotNegativeControls':len(pilot_negative),
                'javaTests' :note.strip(),'canonicalByteParity':True,'verifierChain':True,
                'fixtureRecords':result['events_checked'],'authPlaytestVerified':False,
                'fixtureStageVerified':False,'partialWrongKeyTamperDenied':True,'serverStarted':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--jdk',type=Path,required=True)
    print(json.dumps(run(p.parse_args().jdk),indent=2))
