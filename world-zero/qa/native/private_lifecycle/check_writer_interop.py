"""Compile the pure writer and check its fixture prefix with the existing Python verifier."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from check_private_player_journal import check, raw, read_json


def require(condition,label):
    if not condition: raise AssertionError(label)


def run(jdk):
    with TemporaryDirectory(prefix='origins-private-writer-') as temp:
        root=Path(temp)
        out=root/'java-classes'
        subprocess.run([str(jdk/'javac'),'-Xlint:all','-Werror','--release','21','-d',str(out),
                        *map(str,[HERE/name for name in ('PrivateLifecycle.java','PrivateJournalWriter.java',
                                                        'PrivateJournalWriterTest.java')])],check=True,timeout=25)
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
        return {'javaTests':note.strip(),'canonicalByteParity':True,'verifierChain':True,
                'fixtureRecords':result['events_checked'],'authPlaytestVerified':False,
                'fixtureStageVerified':False,'partialWrongKeyTamperDenied':True,'serverStarted':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--jdk',type=Path,required=True)
    print(json.dumps(run(p.parse_args().jdk),indent=2))
