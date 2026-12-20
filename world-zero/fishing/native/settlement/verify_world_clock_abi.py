"""Verify the two tick domains using pinned Mojang 1.21.1 and Yarn only; never launches Minecraft."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

MOJANG='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
MAPPINGS='9d0b04bead421c8229aff14b534432bbc927bea642e7c8593d1276b8df8ba53f'
YARN='4ec570889585cb958b7d3c9dd94ce4064b16ab797dffec152bc8486c59a4010b'
INNER='c301de10f575027d13eac18c7f34409d60648cf56a35d566aa1f530ff617840a'


def exact(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError('Not the reviewed Minecraft 1.21.1 input: '+path.name)


def require(text,*needles):
    if not all(n in text for n in needles):
        raise ValueError('The reviewed world-clock witness did not match')


def verify(server,mappings,yarn,java):
    for path,digest in ((server,MOJANG),(mappings,MAPPINGS),(yarn,YARN)):
        exact(path,digest)
    official=mappings.read_text()
    require(official,'long getGameTime() -> Z','long getDayTime() -> aa',
            'int getTickCount() -> al','net.minecraft.world.level.storage.PrimaryLevelData -> erj:')
    with ZipFile(yarn) as z:
        named=z.read('mappings/mappings.tiny').decode()
    require(named,'m\t()J\tmethod_8510\tgetTime\n','m\t()J\tmethod_8532\tgetTimeOfDay\n',
            'm\t()I\tmethod_3780\tgetTicks\n')
    with TemporaryDirectory(prefix='origins-clock-abi-') as temp:
        inner=Path(temp)/'server.jar'
        with ZipFile(server) as z:
            inner.write_bytes(z.read('META-INF/versions/1.21.1/server-1.21.1.jar'))
        exact(inner,INNER)
        def javap(klass):
            return subprocess.check_output([java,'-m','jdk.jdeps/com.sun.tools.javap.Main',
                                            '-c','-p','-classpath',str(inner),klass],text=True,timeout=15)
        def method(text,signature):
            return text.split(signature,1)[1].split('\n\n',1)[0]
        level=javap('dcw')
        require(method(level,'  public long Z();'),'erm.c:()J','lreturn')
        require(method(level,'  public long aa();'),'erm.d:()J','lreturn')
        data=javap('erj')
        require(method(data,'  public long c();'),'Field m:J','lreturn')
        require(method(data,'  public void a(long);'),'putfield','Field m:J')
        # Exact primary level-data decode and write both use the Time long.
        segments=data.split('// String Time\n')
        if len(segments)!=3:
            raise ValueError('Expected one saved Time read and one write')
        require(segments[1].splitlines()[0],'Dynamic.get')
        require('\n'.join(segments[1].splitlines()[:5]),'asLong:(J)J')
        require('\n'.join(segments[2].splitlines()[:5]),'Field m:J','Ljava/lang/String;J')
        require(method(javap('net.minecraft.server.MinecraftServer'),'  public int al();'),'Field T:I','ireturn')
    print('PASS: saved world Time long, separate day time long, and separate process tick int. No Fabric compile or launch.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('server','mappings','yarn'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java',default='java')
    verify(**vars(p.parse_args()))
