"""Offline official intermediary bytecode check; no server or native write."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import subprocess,json,re
PIN='a963341142df7304e2b0abbf365a379f698840709ea08a1154b44d7a54e63e86'
def need(x,m):
 if not x:raise ValueError(m)
def verify(jar):
 need(sha256(jar.read_bytes()).hexdigest()==PIN,'wrong exact historical remap')
 def show(name):
  return subprocess.run(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-classpath',str(jar),'-c','net.minecraft.'+name],capture_output=True,text=True,check=True).stdout
 def method(s,name):
  m=re.search(r'(?m)^  public [^\n]* '+name+r'\([^\n]*\);\n(.*?)(?=\n  (?:public|protected|private)|\n})',s,re.S)
  need(m is not None,'missing exact method '+name);return m.group(0)
 entity=show('class_1297');setter=method(entity,'method_20803');getter=method(entity,'method_20802')
 need('putfield' in setter and 'Field field_5956:I' in setter and 'getfield' in getter and 'Field field_5956:I' in getter,'wrong timer state')
 need('invoke' not in setter,'unexpected native timer side effect')
 player=method(show('class_1657'),'method_20803')
 need('field_7480:Z' in player and 'Math.min:(II)I' in player and 'class_1309.method_20803:(I)V' in player,'player invulnerability clamp not exact')
 need('public void method_20803(int);' not in show('class_1309') and 'public void method_20803(int);' not in show('class_3222'),'unexpected override')
 flame=show('class_2398');need(re.search(r'String flame.*?Field field_11240:Lnet/minecraft/class_2400;',flame,re.S),'wrong flame particle')
 world=show('class_3218');need('boolean method_14166(net.minecraft.class_3222,' in world,'private target particle method absent')
 return dict(remap=PIN,exactNativeTimerReadback=True,entitySetterField='field_5956',playerInvulnerabilityClamps=True,playerAbilityInspectedBeforeWrite=True,privateFlameField='field_11240',privateParticleBooleanReturn=True,installed=False,nativeEffectExecuted=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('jar',type=Path);print(json.dumps(verify(p.parse_args().jar),indent=2))
