"""Build corrected OFF 9-puzzle overlay, bound to exact Stage33 geometry review.
It is not an active stage or a repin. The old 33-pack stage remains immutable.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,os,re,sys,subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'encounters'),str(ROOT/'continental'),str(ROOT/'platform'),str(ROOT/'encounters/starter'),str(ROOT/'qa')]
from check_stage33_guardian_witnesses import STAGE,GEOMETRY,PACKSET
from audit_stage33_nine_puzzles import PUZZLE_GEOMETRY,COMPARISON,require,digest
from build_starter import build as build_controller,load_manifest
from offline_anvil import zip_item
from check_pack_set import inspect
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
import moraine_clarifier as mo
import reedglass_load_trial as re_load
import reedglass_gangboard as ga
import cinderline_tram_detour as ci
import iceglass_cross_lens as ic
import fulgar_conductor_loop as fu
import blackglass_balance as bl
import whiteout_compass as wh
import thunderhead_shunt as th
import ashen_vows as ash
CORE='53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f'
BASE_ROOM='6cf40329b99f921d0281f193812ab430c2332bddd990df5f898c8757a0c450ac'
CURRENT_ROOM='5f33822a0b0ccebede37c25e7386c94fbdcd7f079846ca1da2022477f2cc7c06'
OVERLAY_ONLY_SHA='0e73c8c0df4bd06af686533d073ee28b5a217e1d63dd0d48ed4aac6b66a11027'
MANIFEST='8248567b5f18330f741b940238ed431077861e26b2ce8b4c31de552d077dcb56'
ROOM='ORIGINS-Canonical-Room-Authority-OFF.zip'
FLAGS=dict(moraine_clarifier=True,reedglass_load=True,cinderline_tram_detour=True,iceglass_cross_lens=True,
           fulgar_loop=True,blackglass_balance=True,whiteout_compass=True,thunderhead_shunt=True,ashen_vows=True)
GATES={'moraine':('combine','omc_ctl'),'reedglass':('test','orl_ctl'),'cinderline':('test','otr_ctl'),'iceglass':('test','oir_ctl'),
       'fulgar':('combine','ofl_ctl'),'blackglass':('combine','obhb_gate'),'whiteout':('combine','owq_ctl'),'thunderhead':('combine','ots_ctl'),'ashencrown':('combine','oav_ctl')}
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()+b'\n'
def room_zip(path,tree):
    with ZipFile(path,'x') as z:
        for f in sorted(tree.rglob('*')):
            if f.is_file():zip_item(z,f.relative_to(tree).as_posix(),f.read_bytes())
def old_zip(path,files,date=(2024,1,1,0,0,0)):
    with ZipFile(path,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,date),v,ZIP_DEFLATED,compresslevel=9)
def audit_controller(base,replacement):
    prefix='data/origins_starter/function/'
    with ZipFile(base) as b,ZipFile(replacement) as z:
        require(set(b.namelist())==set(z.namelist()),'changed canonical controller member inventory')
        old=b.read(prefix+'check.mcfunction').decode();now=z.read(prefix+'check.mcfunction').decode().splitlines()
        for site,(phase,gate) in GATES.items():
            term=f'score #armed {gate} matches 1'
            require(term not in old,'old canonical controller unexpectedly already has puzzle guard')
            # Correct feedback branches also check the armed gate and return
            # tellraw, not progression. Require exact selected step/pair calls.
            selected=[l for l in now if term in l and ('run return run function origins_starter:step/'+site+'/'+phase in l or
                       'run return run function origins_starter:pair/'+site+'/'+phase in l)]
            require(len(selected)==2 and all('owzp_lv' in l and '#room_'+site+' ocs_ctl' in l for l in selected),'missing exact current solo/duo puzzle guard')
            peer=z.read(prefix+'pair/'+site+'/'+phase+'.mcfunction').decode()
            require(term in peer and 'execute at @s as @a[distance=..3.3' in peer and 'owzp_lv matches 1..10' in peer and
                    'positioned ' in peer and 'if entity @s[distance=..2.7]' in peer,'missing current independent peer physical/level guard')
        load=z.read(prefix+'load.mcfunction').decode();require('scoreboard players set #armed ocs_ctl 0' in load and 'scoreboard players set #geometry ocs_ctl 0' in load,'unexpected controller arming')
    return dict(soloAndDuoPuzzleGuards=18,independentPeerPuzzleGuards=9,oldControllerByteExact=True,actualLevelAndStationGuards=True)
def stage_packs():
    raw=(Path(__file__).with_name('stage33-guardian-witness-comparison.json')).read_bytes();require(digest(raw)==COMPARISON,'wrong stage33 pack table')
    values=json.loads(raw)['stagePacks'];require(len(values)==33 and sha256(canonical(values)[:-1]).hexdigest()==PACKSET and values[ROOM]==BASE_ROOM,'old stage33 pack composition disagreement')
    return values
def providers(source,out):
    manifest=source/'Starter-Placement-Manifest.json';require(digest(manifest.read_bytes())==MANIFEST,'wrong exact canonical placement manifest')
    geometry_file=Path(__file__).with_name('stage33-nine-puzzle-geometry-review.json');raw=geometry_file.read_bytes()
    require(digest(raw)==PUZZLE_GEOMETRY,'wrong exact Stage33 puzzle proof')
    proof=json.loads(raw);require(proof['allNineCompatible'] and len(proof['rows'])==9 and proof['approval'] is proof['activation'] is False,'incomplete geometry compatibility')
    rows={r['site']:r for r in proof['rows']};require(set(rows)==set(GATES) and all(r['status']=='compatible' for r in rows.values()),'incomplete nine-room review')
    rooms=load_manifest(manifest);base_tree=out/'room-base';fresh_tree=out/'room-nine';build_controller(base_tree,rooms,verified=True,hooks=True)
    build_controller(fresh_tree,rooms,verified=True,hooks=True,**FLAGS)
    base=out/'original-room.zip';packs=out/'packs';packs.mkdir();new=packs/ROOM
    room_zip(base,base_tree);room_zip(new,fresh_tree)
    require(digest(base.read_bytes())==BASE_ROOM and digest(new.read_bytes())==CURRENT_ROOM,'wrong exact canonical old/fresh controller')
    controller=audit_controller(base,new)
    mo.export(packs/'Moraine-Clarifier-OFF.zip')
    tracks={k:tuple(map(tuple,rows['reedglass']['details']['tracks'][k])) for k in ga.LANES}
    re_load.export(packs/'Reedglass-Load-OFF.zip',re_load.build(tracks))
    ci.export(packs/'Cinderline-Tram-OFF.zip');ic.export(packs/'Iceglass-Cross-Lens-OFF.zip')
    f=rows['fulgar']['details'];planned={k:tuple(map(tuple,v)) for k,v in f['planned'].items()};tracks={k:tuple(map(tuple,v)) for k,v in f['tracks'].items()}
    supports={(x,y,z):m for x,y,z,m in f['supports']}
    fu.export(packs/'Fulgar-Loop-OFF.zip',fu.build(planned,tracks,supports))
    blackglass=rows['blackglass']['details']
    evidence=bl.verify(source/'blackglass/Blackglass-Hoist-L6-Sparse-Job.json',source/'blackglass/Blackglass-Hoist-L6-Proof.json')
    require(canonical(evidence)==canonical(blackglass['base']),'wrong independently reviewed original Blackglass evidence')
    shared=blackglass['shared'];pose_order=(*bl.STANDS,'basket','eastBrake','southBrake','return')
    evidence['sharedCounterweight']={'poses':{k:shared['poses'][k] for k in pose_order},'dryReciprocalEdges':shared['dryReciprocalEdges'],
        'worldWrites':False,'reward':False,'active':False}
    old_zip(packs/'Blackglass-Shared-Lever-OFF.zip',bl._pack_verified(evidence,True),date=(2026,1,1,0,0,0))
    wh.export(packs/'Whiteout-Compass-OFF.zip');th.export(packs/'Thunderhead-Shunt-OFF.zip');ash.export(packs/'Ashen-Vows-OFF.zip')
    g=rows['reedglass']['details']
    evidence=dict(schema='origins/stage33-reedglass-gangboard-candidate/1',mapGeometrySha256=GEOMETRY,stageArchiveSha256=STAGE,puzzleGeometryProofSha256=PUZZLE_GEOMETRY,
        job_sha256=ga.JOB,proof_sha256=ga.PROOF,source_regions=rows['reedglass']['regions'],winch=ga.WINCH,states=g['gangboardStates'],
        mutation_air_cells=g['mutatedAirCells'],reserved_guardian=g['guardian'],standard_route_and_return_open=True,no_water_or_hydraulics=True,
        no_rewards_or_authority=True,active_by_default=False,native_execution_verified=False)
    files,_=ga._build_verified(evidence,stage33=True);old_zip(packs/'Reedglass-Gangboard-Stage33-Review-OFF.zip',files)
    # Exact old provider names/pins remain useful evidence. A rebuilt byte
    # mismatch is never treated as identical; strict current source review
    # and official parser can be independently inspected instead.
    historical=json.loads((ROOT/'qa/evidence/Nine-Dungeon-Challenges-Pin.json').read_bytes())
    old_by_room={r['file']:r['sha256'] for r in historical['rooms']}
    new_pins={p.name:digest(p.read_bytes()) for p in packs.glob('*.zip')}
    require(len(new_pins)==11,'wrong overlay provider count')
    for f in packs.glob('*.zip'):
        with ZipFile(f) as z:
            tags=json.loads(z.read('data/minecraft/tags/function/load.json'))['values'];require(len(tags)==1,'multiple provider load callbacks')
            ns,func=tags[0].split(':');body=z.read(f'data/{ns}/function/{func}.mcfunction').decode()
            require('operator/arm' not in body,'provider load unexpectedly arms '+f.name)
    require(set(old_by_room)<=set(new_pins),'not exactly nine named historical mechanic providers')
    historical_comparison={name:{'prior':pin,'current':new_pins[name],'unchanged':new_pins[name]==pin} for name,pin in old_by_room.items()}
    require(all(r['unchanged'] for r in historical_comparison.values()),'historical nine mechanic provider bytes changed: '+str(historical_comparison))
    return packs,new_pins,controller,historical_comparison
def official(core,packs,mojang,java,work):
    require(digest(core.read_bytes())==CORE and digest(mojang.read_bytes())==SERVER_SHA256,'wrong exact official parser inputs')
    cp=[]
    with ZipFile(mojang) as z:
        for entry in z.infolist():
            if JAR_PATH.fullmatch(entry.filename) and '..' not in Path(entry.filename).parts:cp.append(z.extract(entry,work/'official'))
    require(cp,'empty official server bundle');classpath=os.pathsep.join(cp)
    source=work/'VanillaPackAudit.java';source.write_text('package origins.parsercheck;\n'+(ROOT/'qa/VanillaPackAudit.java').read_text())
    classes=work/'classes';classes.mkdir()
    subprocess.run([java,'-Xmx75m','-XX:ActiveProcessorCount=1','-XX:+UseSerialGC','-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-cp',classpath,'-d',str(classes),str(source)],check=True,timeout=40)
    result=subprocess.run([java,'-Xmx512m','-XX:ActiveProcessorCount=1','-XX:+UseSerialGC','-Xss320k','-cp',str(classes)+os.pathsep+classpath,
        'origins.parsercheck.VanillaPackAudit',str(core),*map(str,packs)],text=True,check=False,capture_output=True,timeout=210)
    require(result.returncode==0,'official parser failure: '+result.stdout[-4000:]+result.stderr[-4000:])
    m=re.search(r'Parsed (\d+) function files, (\d+) lines, (\d+) advancement files; rejected (\d+)',result.stdout)
    require(m and int(m[4])==0 and 'World preset decoded' in result.stdout,'native official parser did not verify candidate')
    return dict(functions=int(m[1]),lines=int(m[2]),advancements=int(m[3]),rejected=0,serverBundleSha256=SERVER_SHA256,launched=False)
def parser_only_field_signs(path,work):
    require(digest(path.read_bytes())=='96f9e2c407d6f2f16304f0325079f60a2a12f98e568cc5836694b35e5be87c6f','exact field signs provider required')
    target=work/'Field-Signs-PARSER-DO-NOT-INSTALL.zip'
    changes=[]
    with ZipFile(path) as src,ZipFile(target,'x') as dst:
        for n in src.namelist():
            raw=src.read(n)
            if b'type=cobblemon:pokemon' in raw:
                require(n in {f'data/origins_field_signs/function/{r}/presence.mcfunction' for r in ('articuno','zapdos','moltres')} and raw.count(b'type=cobblemon:pokemon')==1,'unexpected unregistered entity selector')
                raw=raw.replace(b'type=cobblemon:pokemon',b'type=minecraft:husk');changes.append(n)
            zip_item(dst,n,raw)
    require(len(changes)==3,'expected exactly three parser-only entity selector substitutions')
    return target,sorted(changes)

def build(source,core,mojang,java,out,*,current=None):
    prior=stage_packs()
    with TemporaryDirectory(prefix='origins-stage33-nine-puzzle-review-') as t:
        work=Path(t);packs,new,controller,historical=providers(source,work)
        candidate={**prior,**new};require(len(candidate)==43 and set(new)&set(prior)=={ROOM},'incorrect exclusive controller replacement or provider alias')
        parser_packs=sorted(packs.glob('*.zip'));full=False
        if current is not None:
            require(current.is_dir() and {p.name for p in current.glob('*.zip')}==set(prior),'exact current 33 providers directory required')
            for p in current.glob('*.zip'):require(digest(p.read_bytes())==prior[p.name],'wrong exact current provider '+p.name)
            parser_packs+=sorted(p for p in current.glob('*.zip') if p.name!=ROOM);full=True
        counts=inspect((core,*parser_packs))
        syntax_packs=list(parser_packs);substitutions=[]
        if full:
            original=next(p for p in syntax_packs if p.name=='ORIGINS-Field-Signs-OFF.zip');fixture,substitutions=parser_only_field_signs(original,work)
            syntax_packs=[fixture if p==original else p for p in syntax_packs]
        parser=official(core,syntax_packs,mojang,java,work)
        if full:parser['parserOnlyCobblemonSelectorSubstitutions']=substitutions;parser['nativeCobblemonEntitySelectorValidated']=False
        proof=dict(schema='origins/stage33-corrected-nine-dungeon-puzzle-overlay/1',stageArchiveSha256=STAGE,mapGeometrySha256=GEOMETRY,priorPacksetSha256=PACKSET,
            sourcePuzzleGeometrySha256=PUZZLE_GEOMETRY,controller=controller,oldRoomProvider=BASE_ROOM,replacementRoomProvider=CURRENT_ROOM,
            overlayMembers=new,unchangedPriorMembers=32,expectedCandidate43Members=candidate,expectedCandidate43PacksetSha256=sha256(canonical(candidate)[:-1]).hexdigest(),
            full43CompositionAudited=full,staticReferenceAudit=dict(functions=counts[0],functionTags=counts[1],references=counts[2]),officialOfflineParser=parser,
            historicalProviderComparison=historical,active=False,installed=False,serverStarted=False,nativePlayed=False,stage33Repinned=False)
        readme=b'OFF review only. Replace the existing exact Room Authority; never stack controller variants. Ten additional distinct puzzle providers. No mount, runtime grant, native guardian or egg, faction reward, or alpha release. Expected 43-member digest table does not itself authorize or build an installed stage.\n'
        with ZipFile(out,'x') as z:
            for p in sorted(packs.glob('*.zip')):zip_item(z,'REVIEW_ONLY/'+p.name,p.read_bytes())
            zip_item(z,'Stage33-Nine-Puzzle-Geometry.json',(Path(__file__).with_name('stage33-nine-puzzle-geometry-review.json')).read_bytes())
            zip_item(z,'Compatibility-Proof.json',canonical(proof));zip_item(z,'README.txt',readme)
        if current is None:require(digest(out.read_bytes())==OVERLAY_ONLY_SHA,'exact overlay-only reviewed archive drift')
        return proof
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('dungeons','core','mojang','out'):p.add_argument(k,type=Path)
    p.add_argument('--java',default='java');p.add_argument('--current-providers',type=Path);a=p.parse_args()
    proof=build(a.dungeons,a.core,a.mojang,a.java,a.out,current=a.current_providers)
    print(json.dumps({'archive':digest(a.out.read_bytes()),**proof},sort_keys=True))
