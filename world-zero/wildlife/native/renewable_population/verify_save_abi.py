"""Exact native passive flush is only a boundary; storage errors can be logged."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import subprocess,sys,json
PINS={
'net.minecraft.server.MinecraftServer':'b5aa6e85cebdfecdfcf658290d45b62491d78a487d4998c96fc183bc2f681815',
'net.minecraft.class_3218':'039a94e72b1b0b7276bef0643023244197b8fc9c6f648e4cf3a1d3bd49c88230',
'net.minecraft.class_5579':'64867b7231825ada45d89edea65ed491f0319546e470425dd33bbf3899a7419b',
'net.minecraft.class_5565':'8f7b7509bfda5f7c7f1e1cbbfbfb79488aea4ccff7ced3228e51b995b97b9e85',
'net.minecraft.class_9172':'9d3cb00a4ef483f09609a20f7e34609520c0c48b2af70006549861112f677162'}
def verify(jar):
 with ZipFile(jar) as z:
  if any(sha256(z.read(c.replace('.','/')+'.class')).hexdigest()!=pin for c,pin in PINS.items()):raise ValueError('wrong exact released intermediary class bytes')
 def dump(c):return subprocess.check_output(['java','-m','jdk.jdeps/com.sun.tools.javap.Main','-c','-p','-classpath',str(jar),c],text=True)
 def method(text,a,b):return text[text.index(a):text.index(b,text.index(a)+1)]
 server=method(dump('net.minecraft.server.MinecraftServer'),'public boolean method_3723','public boolean method_39218')
 world=method(dump('net.minecraft.class_3218'),'public void method_14176','private void method_14188')
 mgr=method(dump('net.minecraft.class_5579'),'public void method_31836','public void close')
 storage=dump('net.minecraft.class_5565')
 flush=method(storage,'public void method_31758','public void close')
 if 'iload_2' not in server or 'class_3218.method_14176:' not in server or 'ifne          81' not in server:raise ValueError('save args changed')
 if not world.index('iload_3')<world.index('return')<world.index('class_3215.method_17298:')<world.index('class_5579.method_31836:')<world.index('class_5579.method_31829:'):raise ValueError('flush versus ordinary save ordering changed')
 if 'iconst_1' not in mgr or 'class_5571.method_31758:' not in mgr or not flush.index('class_9172.method_56574:')<flush.index('CompletableFuture.join:'):raise ValueError('native flush future order changed')
 if 'CompletableFuture.exceptionally:' not in storage or 'method_61001' not in storage:raise ValueError('write error handling changed')
 return dict(intermediaryClassBytes=PINS,passiveActualNativeFlush=True,ordinarySaveNotFlush=True,storageWriteFailureCanBeLogged=True,flushAloneIsNotAbsence=True,live=False)
if __name__=='__main__':print(json.dumps(verify(Path(sys.argv[1])),indent=2))
