"""Actual released intermediary origin function runner and native player save ABI."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import subprocess,json,sys
PINS={'net.minecraft.class_2991':'b993d5b1d4be701c2f068222075489411ea47ec7cb81aaefc291194440724770','net.minecraft.class_8862':'c0dc538d8bb785ac2b4779cdd2b4016478a85583f882dfb310aaee981aa39daf','net.minecraft.server.MinecraftServer':'b5aa6e85cebdfecdfcf658290d45b62491d78a487d4998c96fc183bc2f681815','net.minecraft.class_3324':'66cab3e2d7ad86e3d64b659087f24770d9da1ff0fb98246340a9de7f4d6218c8'}
def verify(jar):
    with ZipFile(jar) as z:
        if any(sha256(z.read(k.replace('.','/')+'.class')).hexdigest()!=v for k,v in PINS.items()):raise ValueError('wrong exact native ABI')
    def dump(c):return subprocess.check_output(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(jar),c],text=True)
    root=dump('net.minecraft.class_2991');nested=dump('net.minecraft.class_8862');server=dump('net.minecraft.server.MinecraftServer');save=dump('net.minecraft.class_3324')
    if 'method_29460:' not in root or 'method_12904:' not in root or 'class_2170.method_54313:' not in root or 'class_2991.method_18699:' not in server or 'class_8868.comp_1994:' not in nested or 'class_8863.method_54414:' not in nested or 'method_14577(net.minecraft.class_3222)' not in save:raise ValueError('origin native control flow changed')
    return dict(classes=PINS,nativeTickRootFunction=True,nestedExactFunctionQueue=True,nativePlayerSave=True,registered=False,live=False)
if __name__=='__main__':print(json.dumps(verify(Path(sys.argv[1])),indent=2))
