"""Build and verify the exact published OFF review from source, never mounting it."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

from check_pack_set import inspect
from verify_with_minecraft import JAR_PATH,SERVER_SHA256

QA=Path(__file__).resolve().parent
ROOT=QA.parent
PINS=json.loads((QA/'evidence/Nine-Dungeon-Challenges-Pin.json').read_text())
OUTER_SHA='18e5df6409aaf82f4792c9ee0c32c21cc4ee5d835df8cc97cb7c4be0d6be7a0b'
CORE_SHA='53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f'
FIXTURE_SHA=PINS['historicalDependencyIncluded']['historicalParentSha256']
KEYS={'dungeons','original','historical','wheel','counterhead','deadKiln','transfer','canopy','crane','wing','splitCrown','apse'}
# Native locale key, controller site, phase, compiler, original flag,
# reviewed-alternate flag, alternate input key, exact proof filename.
PLAN=(
  ('moraine','moraine','combine','moraine_clarifier','host','wheel','wheel','Moraine-Intake-Geometry-Proof.json'),
  ('reedglass','reedglass','test','reedglass_load_trial','host','head','counterhead','Reedglass-Sluice-L3-Proof.json'),
  ('cinderline','cinderline','test','cinderline_tram_detour','host','review','deadKiln','Cinderline-Quarry-L3-Proof.json'),
  ('iceglass','iceglass','test','iceglass_cross_lens','host','review','transfer','Iceglass-Relay-Geometry-Proof.json'),
  ('fulgar','fulgar','combine','fulgar_conductor_loop','host','canopy','canopy','Fulgar-Runworks-L6-Proof.json'),
  ('blackglass','blackglass','combine','blackglass_balance','shared-host','shared-crane','crane','Blackglass-Hoist-L6-Proof.json'),
  ('whiteout','whiteout','combine','whiteout_compass','host','wing','wing','Whiteout-Roost-L10-Proof.json'),
  ('thunderhead','thunderhead','combine','thunderhead_shunt','original','crown','splitCrown','Thunderhead-Array-L10-Proof.json'),
  ('ashencrown','ashencrown','combine','ashen_vows','host','apse','apse','Ashen-Crown-L10-Proof.json'),
)
FLAGS=('--moraine-clarifier','--reedglass-load','--cinderline-tram-detour','--iceglass-cross-lens','--fulgar-loop',
       '--blackglass-balance','--whiteout-compass','--thunderhead-shunt','--ashen-vows')


def require(truth,message):
    if not truth:raise ValueError(message)


def digest(path):
    with Path(path).open('rb') as fp:
        import hashlib
        return hashlib.file_digest(fp,'sha256').hexdigest()


def zip_paths(path,folder,names):
    with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name in sorted(names,key=Path):
            i=ZipInfo(name,date_time=(2024,1,1,0,0,0));i.compress_type=ZIP_DEFLATED
            z.writestr(i,(folder/name).read_bytes())


def run(script,*argv):
    result=subprocess.run([sys.executable,'-B',str(ROOT/script),*map(str,argv)],
                          text=True,check=True,capture_output=True,timeout=150)
    return result.stdout


def inputs(path):
    values=json.loads(path.read_text())
    require(type(values) is dict and values.keys()==KEYS,'Exact named Nine Dungeon source inputs required')
    resolved={k:Path(v).resolve(strict=True) for k,v in values.items()}
    require(resolved['dungeons'].is_dir() and all(v.is_file() for k,v in resolved.items() if k!='dungeons'),
            'Expected source archives and one canonical dungeons folder')
    require(digest(resolved['historical'])==FIXTURE_SHA,'Reedglass board requires the exact archived historical parent')
    return resolved


def entries():
    return [PINS['controller'],*PINS['rooms'],PINS['historicalDependencyIncluded']]


def audit_commands(packs):
    expected={x['file']:x['sha256'] for x in entries()}
    require({p.name for p in packs.glob('*.zip')}==expected.keys(),'Need exactly ten OFF providers and one controller')
    for filename,pin in expected.items():
        p=packs/filename
        require(digest(p)==pin,'Unreviewed nested pack: '+filename)
        with ZipFile(p) as z:
            (entry,)=json.loads(z.read('data/minecraft/tags/function/load.json'))['values']
            ns,name=entry.split(':')
            load=z.read(f'data/{ns}/function/{name}.mcfunction').decode()
            require('operator/arm' not in load and (ns=='origins_starter' or 'operator/disarm' in load or
                    'set #armed owrg_ctl 0' in load),'Unexpected arming from load')
    c=packs/PINS['controller']['file']
    with ZipFile(c) as z:
        prefix='data/origins_starter/function/'
        check=z.read(prefix+'check.mcfunction').decode().splitlines()
        for row,(_,site,phase,*_) in zip(PINS['rooms'],PLAN):
            test=f"{row['gate']} matches 1"
            base=[l for l in check if test in l]
            require(len(base)==2 and all(f'#room_{site} ocs_ctl' in l for l in base),'Missing exact solo/duo guard: '+site)
            pair=z.read(prefix+f'pair/{site}/{phase}.mcfunction').decode().splitlines()
            require(sum(test in l for l in pair)==1,'Missing independent paired guard: '+site)
    return 9,18,9


def rebuild_providers(paths,out):
    d=paths['dungeons']
    for record,(dirname,_,_,script,h,alt,key,proof) in zip(PINS['rooms'],PLAN):
        out_file=out/'packs'/record['file']
        args=[f'--{h}',paths['original'],f'--{alt}',paths[key]]
        if script=='blackglass_balance':
            run(f'encounters/{script}.py',d/dirname/'Blackglass-Hoist-L6-Sparse-Job.json',d/dirname/proof,out_file,*args)
        else:
            run(f'encounters/{script}.py',*args,'--proof',d/dirname/proof,'--output',out_file)
    b=PINS['historicalDependencyIncluded']
    receipt=run('continental/reedglass_gangboard.py',d/'reedglass/Reedglass-Sluice-L3-Sparse-Job.json',
                d/'reedglass/Reedglass-Sluice-L3-Proof.json',paths['historical'],out/'packs'/b['file'])
    (out/'Gangboard-Rebuild-Proof.json').write_text(receipt)
    tree=out/'controller-tree'
    run('encounters/starter/build_starter.py',tree,'--manifest',d/'Starter-Placement-Manifest.json','--private-hooks','--archive-pair-origin','--archive-challenge-feedback','--archive-earned-level',*FLAGS)
    zip_paths(out/'packs'/PINS['controller']['file'],tree,[p.relative_to(tree).as_posix() for p in tree.rglob('*') if p.is_file()])


def official_parser(packs,work,core,java,jar):
    receipt=PINS['officialOfflineParser']
    require(digest(jar)==SERVER_SHA256==receipt['serverBundleSha256'],'Expected exact local Mojang 1.21.1 bundle')
    require(digest(core)==CORE_SHA,'Expected exact stock core input')
    classpath=[]
    with ZipFile(jar) as z:
        for entry in z.infolist():
            if JAR_PATH.fullmatch(entry.filename) and '..' not in Path(entry.filename).parts:
                classpath.append(z.extract(entry,work/'official'))
    require(bool(classpath),'Empty pinned server bundle')
    # Split source compilation from the registry/parser subprocess. This
    # avoids retaining the Java compiler heap in the command-parse phase.
    import os
    cp=os.pathsep.join(classpath)
    source=work/'VanillaPackAudit.java'
    source.write_text('package origins.parsercheck;\n'+(QA/'VanillaPackAudit.java').read_text())
    classes=work/'classes';classes.mkdir()
    subprocess.run([java,'-Xmx75m','-XX:ActiveProcessorCount=1','-XX:+UseSerialGC','-m',
                    'jdk.compiler/com.sun.tools.javac.Main','-proc:none','-cp',cp,'-d',str(classes),str(source)],
                    check=True,timeout=40)
    compiled=subprocess.run([java,'-Xmx153m','-XX:ActiveProcessorCount=1','-XX:+UseSerialGC','-Xss320k',
                    '-cp',str(classes)+os.pathsep+cp,'origins.parsercheck.VanillaPackAudit',str(core),*map(str,packs)],
                    text=True,check=True,capture_output=True,timeout=120)
    print(compiled.stdout,end='')
    expected=(receipt['functions'],receipt['commandLines'],0,receipt['rejected'])
    m=re.search(r'Parsed (\d+) function files, (\d+) lines, (\d+) advancement files; rejected (\d+)',compiled.stdout)
    require(m and tuple(map(int,m.groups()))==expected and 'World preset decoded' in compiled.stdout,
            'Official parser counters differ from exact review')
    return (f"Minecraft command grammar version: {receipt['minecraft']}\n"
            f"Official stock Mojang bundle SHA256: {SERVER_SHA256}\n"
            "Core archive + one Starter Room Controller + 9 challenge providers + exact reconstructed 865e Gangboard dependency.\n"
            f"{receipt['functions']:,} functions, {receipt['functionTags']} function tags, {receipt['references']:,} checked references.\n"
            "World preset decoded with Minecraft 1.21.1 registry.\n"
            f"Parsed {expected[0]:,} function files, {expected[1]:,} lines, {expected[2]} advancement files; rejected {expected[3]}.\n"
            "No game/server, mount, authentication, battle, payout, or play-through.\n")


def build(out,core,jar,java,source):
    require(not out.exists() and not out.is_symlink(),'Expected new output file')
    require(digest(core)==CORE_SHA and digest(jar)==SERVER_SHA256,'Wrong local stock inputs')
    source=inputs(source)
    with TemporaryDirectory(prefix='origins-nine-off-',dir=out.parent) as temp:
        root=Path(temp);(root/'packs').mkdir()
        rebuild_providers(source,root)
        audit_commands(root/'packs')
        packs=sorted((root/'packs').glob('*.zip'))
        r=PINS['officialOfflineParser']
        counts=inspect((core,*packs))
        require(counts==(r['functions'],r['functionTags'],r['references']),'Combined references differ from exact review')
        print(f'Static pack-set: {counts}')
        (root/'OFFLINE-PARSER.txt').write_text(official_parser(packs,root,core,java,jar))
        (root/'REVIEW-ONLY.md').write_bytes((QA/'NINE_DUNGEON_CHALLENGES_REVIEW.md').read_bytes())
        (root/'Review-SHA256.json').write_bytes((QA/'evidence/Nine-Dungeon-Challenges-Pin.json').read_bytes())
        working=root/'combined.zip'
        zip_paths(working,root,['OFFLINE-PARSER.txt','REVIEW-ONLY.md','Review-SHA256.json','Gangboard-Rebuild-Proof.json',
                                *(p.relative_to(root).as_posix() for p in packs)])
        require(digest(working)==OUTER_SHA,'Combined artifact differs from the exact OFF review')
        import os
        os.link(working,out)
    print(f'OFF source review reproduced: {OUTER_SHA}')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('inputs','core','server-jar','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args();build(a.output.absolute(),a.core.resolve(strict=True),a.server_jar.resolve(strict=True),a.java,a.inputs)
