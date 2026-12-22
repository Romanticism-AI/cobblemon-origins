"""Exact optional shared owner ingress with capture miss Mixin loaded in the same transform."""
from argparse import ArgumentParser
from pathlib import Path
import subprocess
def disassemble(path,name,java):
    return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main','-p','-c','-classpath',str(path),name],text=True,timeout=30)
def method(s,start):return s.split(start,1)[1].split('\n  public ',1)[0]
def exact(text,bci,needle):
    if len([r for r in text.splitlines() if r.strip().startswith(f'{bci}:') and needle in r])!=1:raise ValueError(f'owner lock/capture combined BCI drift {bci} {needle}')
def verify(path,java='java'):
    net=disassemble(path,'net.minecraft.class_3244',java)
    use=method(net,'public void method_12065(')
    exact(use,9,'class_2600.method_11073')
    exact(use,29,'origins$denyUse')
    exact(use,170,'class_3225.method_14256')
    pickup=method(disassemble(path,'net.minecraft.class_1542',java),'public void method_5694(')
    for bci,needle in ((17,'origins$denyPickup'),(28,'return'),(32,'origins$beforeMissPickup'),(48,'origins$afterMissPickup'),(101,'class_1661.method_7394'),(122,'method_31472'),(152,'origins$afterMissPickup')):exact(pickup,bci,needle)
    player=disassemble(path,'net.minecraft.class_3222',java)
    damage=method(player,'public boolean method_5643(')
    if 'origins$markDamage' not in damage:raise ValueError('damage quarantine hook absent')
    print('PASS owner freeze + capture combined exact network 29/170, pickup 17/28/32/48/101/122/152, damage remains native; no game class loading')
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('transformed',type=Path);p.add_argument('--java',default='java');a=p.parse_args();verify(a.transformed,a.java)
