"""Build against the exact Fabric Loader artifact; does not install or run Minecraft."""
import argparse,hashlib,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

p=argparse.ArgumentParser()
p.add_argument('--loader',type=Path,required=True)
p.add_argument('--javac',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
if hashlib.sha256(a.loader.read_bytes()).hexdigest()!='ea300b841949a290641db8c137e3da205462a089a7472d8f1657179fd23bcf4a':
    raise ValueError('expected pinned Fabric Loader 0.18.4')
src=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    classes=Path(tmp)
    subprocess.run([str(a.javac),'-Werror','-Xlint:all','--release','21','-cp',str(a.loader),'-d',tmp,
        *(str(src/f) for f in ('FabricGuardianMod.java','GuardianEvidence.java','ReceiptAuthority.java'))],check=True)
    with ZipFile(a.out,'w') as z:
        for f in sorted(classes.rglob('*.class'))+[src/'fabric.mod.json']:
            name=f.name if f.suffix=='.json' else f.relative_to(classes).as_posix()
            z.writestr(ZipInfo(name,date_time=(2026,1,1,0,0,0)),f.read_bytes(),compress_type=ZIP_DEFLATED)
print(hashlib.sha256(a.out.read_bytes()).hexdigest())
