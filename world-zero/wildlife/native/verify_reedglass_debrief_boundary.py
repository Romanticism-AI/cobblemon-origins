"""Static check of the actual compiled native debrief callback; no game classes loaded."""
from argparse import ArgumentParser
from pathlib import Path
import subprocess


def verify(classes,java):
    text=subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p',
        '-classpath',str(classes),'origins.nativeproof.FabricGuardianMod$NativeFlag'],text=True,timeout=20)
    mark=text.split('void mark(',1)[1].split('int scoreValue(',1)[0]
    body=text.split('void visitReturn(',1)[1]
    ordered=('String ocs_exit','String method_24828','FabricGuardianMod.height:',
             'FabricGuardianMod.exactPad:','ReturnDebrief.ready:','Field addTag:')
    cursor=0
    for token in ordered:
        i=body.find(token,cursor)
        if i<0:raise ValueError('Native debrief missing ordered return evidence: '+token)
        cursor=i+len(token)
    if 'String ocs_exit' not in mark or 'ReturnDebrief.earned:' not in mark or 'bipush        10' in body:
        raise ValueError('No same-attempt pre-stamp fence or obsolete coarse timer')
    return 'Native Reedglass return stamp, grounded feet, exact geometry and held-seat witness before tag.'


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('classes',type=Path);p.add_argument('--java',default='java')
    a=p.parse_args();print(verify(a.classes,a.java))
