"""Read exact Cobblemon class bytecode to verify BattleStarted.Post registry order."""
import argparse
from hashlib import file_digest
from pathlib import Path
import re
import subprocess

from verify_guardian_session_abi import COBBLEMON


def verify(jar,java):
    with jar.open('rb') as stream:
        if file_digest(stream,'sha256').hexdigest()!=COBBLEMON:
            raise ValueError('expected pinned Cobblemon 1.8.4 archive')
    # Static JDK tooling. No loading or executing game classes.
    text=subprocess.check_output([str(java),'-m','jdk.jdeps/com.sun.tools.javap.Main','-v','-p','-c',
                                  '-classpath',str(jar),'com.cobblemon.mod.common.battles.BattleRegistry'],
                                 text=True,timeout=20)
    body=text.split('BattleStartResult startBattle(',1)[1].split('BattleStartResult startBattle$default(',1)[0]
    hook=text.split('kotlin.Unit startBattle$lambda$0(',1)[1]
    boot=text.split('BootstrapMethods:',1)[1]
    marker=re.search(r'aload\s+4\s*\n\s*\d+: invokedynamic[^\n]+InvokeDynamic #(\d+):invoke:\(L[^\n]+Function0;\s*\n\s*\d+: astore\s+5',body)
    if (not marker or not re.search(rf'^\s*{marker[1]}: [^\n]+\n(?:[^\n]+\n){{1,4}}'
                                   r'[^\n]*REF_invokeStatic [^\n]*\.startBattle\$lambda\$0:',boot,re.M) or
            not re.search(r'aload\s+5\s*\n\s*\d+: invokeinterface[^\n]+Function0\.invoke:'
                          r'[^\n]*\n\s*\d+: pop\s*\n\s*\d+: getstatic[^\n]*BATTLE_STARTED_POST:',body) or
            not re.search(r'Field battleMap:[^\n]*\n[^\n]+\n[^\n]*aload_0\s*\n[^\n]+getBattleId:'
                          r'[^\n]*\n[^\n]*aload_0\s*\n[^\n]+java/util/Map\.put:',hook)):
        raise ValueError('cannot establish exact captured battle registration before the native post event')
    lookup=text.split('PokemonBattle getBattle(java.util.UUID);',1)[1].split('LineNumberTable:',1)[0]
    if not all(x in lookup for x in ('Field battleMap:','ConcurrentHashMap.get:','checkcast')):
        raise ValueError('registry lookup no longer reads the same battle map')
    return 'Pinned native start stores the exact battle before BATTLE_STARTED_POST; lookup reads the same map.'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cobblemon',type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(verify(a.cobblemon,a.java))
