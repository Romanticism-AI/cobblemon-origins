"""One owned, empty, authenticated-mode Fabric alpha onboarding preflight."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from queue import Empty, Queue
import re
import shutil
import socket
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic, sleep
from zipfile import ZipFile

from check_reedglass_headless import exact, properties
from run_reedglass_headless import BOOTSTRAP_CACHE, EXPECTED, extract, stage_bootstrap_cache

ARCHIVE = 'edf83174c81ecc372ed3e0a6c9a34b5420af8883395c769edaf7422c8fac02cf'
HOSTED_ARCHIVE = '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
REVIEWED_ARCHIVES = {ARCHIVE, HOSTED_ARCHIVE}
CACHE = '8eda8b5a8d6e297e2d2658640cad4e0842a6c3fed32e71d92a1d935a472ca9e3'
WORLD = 'ORIGINS-Private-Rehearsal'
REALMS = dict(articuno=1, zapdos=2, moltres=3)
CLOSED = (
    ('#armed','ocs_ctl'), ('#geometry','ocs_ctl'), ('#armed','osa_state'),
    ('#private','owio_gate'), ('#armed','owad_gate'), ('#baked','owad_gate'),
    ('#armed','owfs_gate'), ('#survey','owsuv_gate'), ('#talents','owtal_gate'),
    ('#armed','owrg_gate'), ('#skinning','owrp_gate'),
    *((f'#room_{site}','ocs_ctl') for site in
      ('moraine','reedglass','cinderline','iceglass','fulgar','blackglass','whiteout','thunderhead','ashencrown'))
)
ENTRY = tuple(('#armed',g) for g in ('owca_gate','owpa_gate','owxt_gate','owdsc_gate'))
SKILLS = tuple(('#armed',g) for g in ('owxft_gate','owxk_gate','owxsf_gate','owxb_gate'))
LOCAL = tuple((f'#{r}',o) for r in REALMS for o in ('owrp_gate','owxw_gate'))
ONBOARD = ('#onboard','owxw_xp_gate')
ABSENT_OBJECTIVE = {('#armed','osa_state')}
ABSENT_SCORE = {('#skinning','owrp_gate')}
ALL = (*ENTRY,*SKILLS,*LOCAL,ONBOARD,*CLOSED)
ENTRY_NS = 'origins_canonical_discovery:entry/'
FROST = 'origins_canonical_frostpine:'
STORM = 'origins_canonical_stormfern:'
COPPER = 'origins_canonical_blackglass:'
KIT = 'origins_canonical_repair_kit:'
SERVICE = 'origins_canonical_contract:'
PROF = 'origins_professions:'
PACK_NAMES = ('Arrival','Class','Tools','Workshops','Frostpine','Stormfern','Blackglass-Copper',
              'Starter-Service','Repair-Kit','Discovery','Solo-Admission')
SHAPES = {FROST+'shape/': ('shoulder','kettle','outwash'), STORM+'shape/': ('shelf','clay','bank'),
          COPPER+'ore/': ('basalt_shoulder','calcite_rib','dry_fan')}
PAD = 'origins_canonical_arrival:'
OFFLINE = {'authenticationVerified':False,'playerIsolationVerified':False,'playerRewardsVerified':False,
           'nativeBattleVerified':False,'optionalContentEnabled':False}


def need(test, label):
    if not test:
        raise ValueError(label)


def reviewed_source(archive):
    need(archive.is_file() and not archive.is_symlink(), 'missing exact rehearsal input')
    digest = sha256(archive.read_bytes()).hexdigest()
    need(digest in REVIEWED_ARCHIVES, 'exact rehearsal digest mismatch')
    return digest


def audit(archive):
    """Read the exact installed text to distinguish real selectors from console assertions."""
    reviewed_source(archive)
    functions={}
    with ZipFile(archive) as world:
        for name in PACK_NAMES:
            path=f'{WORLD}/datapacks/ORIGINS-Canonical-{name}-OFF.zip'
            with ZipFile(BytesIO(world.read(path))) as pack:
                for n in pack.namelist():
                    m=re.fullmatch(r'data/([a-z0-9_]+)/function/([a-z0-9_/]+)\.mcfunction',n)
                    if not m:
                        continue
                    f=':'.join(m.groups())
                    need(f not in functions,'duplicate audited function')
                    functions[f]=pack.read(n).decode()
    for f in ('load','operator/arm','operator/bootstrap'):
        need(functions['origins_solo:'+f].splitlines()[0]=='return 0',
             'exact optional Solo adapter must stay inert')
    need(functions['origins_professions:bridge/skinning'].strip()=='return 0',
         'exact optional Skinning bridge must stay inert')
    for ns,gate in ((PROF,'owrp_gate'),(SERVICE,'owxw_gate')):
        dispatch=[l for l in functions[ns+'tick'].splitlines() if ' run function '+ns+'player/' in l]
        need(len(dispatch)==3,'unknown realm dispatch')
        for r,code in REALMS.items():
            own=[l for l in dispatch if l.endswith(' run function '+ns+'player/'+r)]
            need(len(own)==1 and f'#{r} {gate} matches 1' in own[0] and
                 f'owz_realm={code}' in own[0] and 'gamemode=adventure' in own[0],
                 'missing realm/Adventure gate '+r)
    for ns,code in ((FROST,1),(STORM,2),(COPPER,3)):
        tick = functions[ns+'tick']
        summons = [l for l in tick.splitlines() if 'run summon minecraft:interaction' in l]
        need(len(summons)==3 and all(f'owz_realm={code}' in l and 'gamemode=adventure' in l for l in summons),
             'harvest marker must need matching realm, not an empty-world spawn')
    for r,code in REALMS.items():
        for step in (1,2,3):
            body=functions[f'{SERVICE}onboarding/{r}/{step}']
            need(all(s in body for s in (f'type=minecraft:player,gamemode=adventure',
                 f'owz_realm={code}', f'owpa_home matches {code}', f'#{r} owxw_gate matches 1')),
                 'earned progress must require a real matching realm and bound home')
    # Derive loaded columns from exact validated venue predicates. Footing
    # includes @s (only real players); re-check *geometry clauses* from console.
    coords=set()
    for k in [*(PAD+'pad/'+r for r in REALMS),PAD+'archive/valid',
              *(PROF+'court/'+r for r in REALMS),*(ns+k for ns,keys in SHAPES.items() for k in keys)]:
        for x,y,z in re.findall(r'(?:loaded|block) (-?\d+) (-?\d+) (-?\d+)',functions[k]):
            coords.add((int(x)//16*16,int(z)//16*16))
    # Frostpine uses if loaded ~ ~ ~ at the actual marker stance.
    footing={}
    for r in REALMS:
        for step in (1,2,3):
            k=f'{SERVICE}onboarding/footing/{r}/{step}'
            first=functions[k].splitlines()[0]
            tail=re.search(r'(if loaded (-?\d+) (-?\d+) (-?\d+)(?: if block -?\d+ -?\d+ -?\d+ minecraft:[a-z_]+){3}) run return 1$',first)
            need(tail,'unrecognized exact footing '+k)
            footing[f'{r}_{step}']=tail[1]
            coords.add((int(tail[2])//16*16,int(tail[4])//16*16))
    return sorted(coords),footing


def stage_exact_cache(cache, root):
    receipt=cache/'fabric-cache-receipt.json'
    exact(receipt,CACHE)
    doc=json.loads(receipt.read_text())
    sources=doc['sources']
    platform={a['file']:a['sha256'] for a in EXPECTED}
    need(all(sources[f]['sha256']==h for f,h in platform.items()),'pinned Fabric artifacts changed')
    bootstrap={'.fabric/server/'+k:v for k,v in BOOTSTRAP_CACHE.items()}
    need(all(sources[f]['sha256']==h for f,h in bootstrap.items()),'pinned bootstrap files changed')
    for name,row in sources.items():
        if name in bootstrap:
            continue
        need(name in platform or re.fullmatch(r'libraries/(?:net/fabricmc|org/ow2/asm)/[A-Za-z0-9./+-]+\.jar',name),
             'unexpected cache path')
        src=cache/name
        need(src.resolve()==cache.resolve()/name,'cache input is not a plain owned-tree file')
        exact(src,row['sha256'])
        dst=root/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dst)
    need(stage_bootstrap_cache(cache,root),'verified bootstrap cache is mandatory')
    return len(sources)


class Console:
    def __init__(self, proc):
        self.proc=proc
        self.queue=Queue()
        self.lines=[]
        self.serial=0
        self.deadline=monotonic()+240
        self.reader=Thread(target=self._pump,daemon=True)
        self.reader.start()

    def _pump(self):
        for line in self.proc.stdout:
            self.lines.append(line)
            self.queue.put(line)
        self.queue.put(None)

    def wait(self, match, label, timeout=12):
        deadline=min(monotonic()+timeout,self.deadline)
        while monotonic()<deadline:
            try:
                line=self.queue.get(timeout=max(.02,deadline-monotonic()))
            except Empty:
                break
            if line is None:
                raise RuntimeError('Fabric process exited before '+label)
            if match(line):
                return line
        raise TimeoutError(label)

    def send(self, cmd):
        need('\n' not in cmd and self.proc.poll() is None,'owned console unavailable')
        self.proc.stdin.write(cmd+'\n')
        self.proc.stdin.flush()

    def function(self, name, *, tolerate_false=False):
        self.send('execute in minecraft:overworld run function '+name)
        line=self.wait(lambda l:f'Function {name} returned ' in l,name)
        ok=line.rstrip().endswith(' returned 1')
        if not tolerate_false:
            need(ok,'function refused: '+name)
        return ok

    def retry(self, name):
        for _ in range(14):
            if self.function(name,tolerate_false=True):
                return
            sleep(.25)
        raise ValueError('reviewed venue remains unloaded or mismatched: '+name)

    def score(self, holder, obj):
        key=re.compile(re.escape(holder)+r' has (-?\d+) \['+re.escape(obj)+r'\]')
        self.send(f'scoreboard players get {holder} {obj}')
        unknown=f"Unknown scoreboard objective '{obj}'"
        missing=f"Can't get value of {obj} for {holder}"
        line=self.wait(lambda l:key.search(l) or unknown in l or missing in l,f'{holder}/{obj}')
        m=key.search(line)
        if ((unknown in line and (holder,obj) in ABSENT_OBJECTIVE) or
            (missing in line and (holder,obj) in ABSENT_SCORE)):
            return None
        need(m is not None,'gate objective or score missing: '+f'{holder}/{obj}')
        return int(m[1])

    def gates(self, on):
        actual={f'{who}/{obj}':self.score(who,obj) for who,obj in ALL}
        expected={f'{who}/{obj}':None if (who,obj) in (ABSENT_OBJECTIVE|ABSENT_SCORE) else int((who,obj) in on)
                  for who,obj in ALL}
        need(actual==expected,'gate matrix mismatch: '+','.join(k for k in actual if actual[k]!=expected[k]))
        return actual

    def assert_when(self, clauses, *, label='empty-world guard', wait_for_chunk=False):
        # Force-load tickets are asynchronous in Minecraft. A false first
        # evaluation never counts as a failed block or a success; re-query
        # actual clauses after the server publishes the chunk.
        for _ in range(18 if wait_for_chunk else 1):
            self.serial+=1
            tag=f'ORIGINS_PREFLIGHT_{self.serial:03d}'
            self.send(f'execute in minecraft:overworld {clauses} run say {tag}')
            try:
                self.wait(lambda line:line.rstrip().endswith('[Server] '+tag),label,.5 if wait_for_chunk else 7)
                return
            except TimeoutError:
                if not wait_for_chunk:
                    raise
        raise ValueError(f'real geometry guard failed after chunk load: {label}: {clauses}')

    def empty(self):
        self.send('list')
        self.wait(lambda l:bool(re.search(r'There are 0 of a max of \d+ players online',l)), 'zero players')
        self.assert_when('unless entity @a unless entity @e[type=minecraft:item] '
                         'unless entity @e[type=cobblemon:pokemon] '
                         'unless entity @e[type=minecraft:interaction]')

    def forced(self):
        self.send('execute in minecraft:overworld run forceload query')
        msg=self.wait(lambda l:'force loaded chunks' in l or 'force loaded chunk' in l,'force loaded chunk ownership')
        return {tuple(map(int,p)) for p in re.findall(r'\[(-?\d+), (-?\d+)\]',msg)}


def placement(console, chunks, footing, extras):
    # Archive and sanctuary tickets belong to the arrival coordinator. Add
    # only the non-overlapping field/auxiliary chunks to our own ticket list.
    original=console.forced()
    for x,z in chunks:
        if (x//16,z//16) not in original:
            console.send(f'execute in minecraft:overworld run forceload add {x} {z}')
            extras.append((x,z))
    expected=original|{(x//16,z//16) for x,z in extras}
    need(console.forced()==expected,'reviewed preflight chunk tickets missing')
    console.retry(ENTRY_NS+'verify')
    for r in REALMS:
        console.retry(PROF+'court/'+r)
    for key,check in footing.items():
        console.assert_when(check,label='starter footing '+key,wait_for_chunk=True)


def cleanup(console, aux):
    # Only the modules owned by this run, and only individually recorded
    # temporary force-loads. Released tickets are checked, not presumed.
    for who,obj in LOCAL:
        console.send(f'scoreboard players set {who} {obj} 0')
    for fn in (SERVICE+'operator/disarm_onboarding', KIT+'operator/disarm',
               FROST+'operator/disarm', STORM+'operator/disarm', COPPER+'operator/disarm',
               ENTRY_NS+'stop'):
        console.send('execute in minecraft:overworld run function '+fn)
    for x,z in aux:
        console.send(f'execute in minecraft:overworld run forceload remove {x} {z}')
    closed=console.gates(set())
    need(not console.forced(),'arrival or diagnostic tickets leaked after disarm')
    console.empty()
    return closed


def scenario(console, chunks, footing):
    console.empty()
    need(not console.forced(),'fresh save already contains operator force-loaded chunks')
    console.send('datapack list enabled')
    packs=console.wait(lambda l:'data pack(s) enabled' in l or 'data packs enabled' in l,
                       'actual enabled datapack list')
    need(all(f'file/ORIGINS-Canonical-{name}-OFF.zip' in packs for name in PACK_NAMES),
         'canonical Fabric pack missing')
    before=console.gates(set())
    owned=[]
    try:
        console.retry(ENTRY_NS+'prepare')
        # Capture individual ownership in the caller as they are obtained,
        # so a partial venue preparation still has exact rollback targets.
        placement(console,chunks,footing,owned)
        console.retry(ENTRY_NS+'arm')
        console.function(ENTRY_NS+'ready')
        # No packed workflow is activated for the two terrain hosts; these
        # authored placeholders may be filled only by their existing empty-server operators.
        console.retry(STORM+'operator/plant')
        console.retry(COPPER+'operator/place_hosts')
        for ns,keys in SHAPES.items():
            for ident in keys:
                if ns==FROST+'shape/':
                    # Its relative loaded test needs a real site executor, not active player.
                    # Fixed site columns have already been loaded and audited, so retain
                    # the absolute geometry checks but supply one absolute exec position.
                    x,y,z = {'shoulder':(-1253,107,-434),'kettle':(-1294,102,-421),
                             'outwash':(-1251,101,-377)}[ident]
                    console.assert_when(f'positioned {x} {y} {z} if function {ns}{ident}',label='Frostpine '+ident,wait_for_chunk=True)
                else:
                    console.retry(ns+ident)
        for fn in (FROST+'operator/arm',KIT+'operator/arm',STORM+'operator/arm',
                   COPPER+'operator/arm',SERVICE+'operator/arm_onboarding'):
            console.function(fn)
        expected=set((*ENTRY,*SKILLS,ONBOARD))
        console.gates(expected)
        matrix={}
        for r in REALMS:
            for obj in ('owrp_gate','owxw_gate'):
                holder='#'+r
                console.send(f'scoreboard players set {holder} {obj} 1')
                expected.add((holder,obj))
            # Independent re-check of every global, optional and other
            # realm-local gate, while increasing the admitted baseline set.
            matrix[r]=console.gates(expected)
        console.function(ENTRY_NS+'ready')
        console.empty()
        for r in REALMS:
            console.function(PROF+'court/'+r)
        console.assert_when('unless entity @a unless entity @e[type=minecraft:item]')
        return dict(gatesDefaultOff=before, cumulativeRealmGateMatrix=matrix,
                    numberedVenueWitnesses={'arrivalPads':4,'workshopCourts':3,
                                            'starterFootingSites':len(footing),'professionHosts':9},
                    noVisibleEntitiesOrDropsInLoadedOverworld=True,
                    realmDispatchAuditedFromExactCompiledPacks=True, gatesDisarmed=cleanup(console,owned))
    except BaseException:
        if console.proc.poll() is None:
            # Always make an independent disarm attempt and keep the original failure.
            try:
                cleanup(console,owned)
            except (OSError,ValueError,RuntimeError,TimeoutError):
                pass
        raise


def run(archive, cache):
    source_digest=reviewed_source(archive)
    chunks,footing=audit(archive)
    with TemporaryDirectory(prefix='origins-alpha-no-client-') as temp:
        root=Path(temp)
        extract(archive,root)
        cached=stage_exact_cache(cache,root)
        with socket.socket() as s:
            s.bind(('127.0.0.1',0))
            port=s.getsockname()[1]
        props = root/'server.properties'
        old = properties(props)
        policy={'server-ip':'127.0.0.1','online-mode':'true','white-list':'true','enforce-whitelist':'true',
                'enforce-secure-profile':'true','enable-query':'false','enable-rcon':'false',
                'enable-command-block':'false','level-name':WORLD}
        need(all(old.get(k)==v for k,v in policy.items()),'the rehearsal is not private online policy')
        need(old['server-port']=='25565','unexpected rehearsal port')
        props.write_text(props.read_text().replace('server-port=25565\n',f'server-port={port}\n'))
        ops=root/'ops.json'
        ops.write_text('[]\n')
        eula=root/'eula.txt'
        with eula.open('x') as f:
            f.write('eula=true\n')
        try:
            with subprocess.Popen(['java','-Xmx3200m','-jar','fabric-server.jar','nogui'],
                 cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                 text=True,bufsize=1) as proc:
                console=Console(proc)
                try:
                    console.wait(lambda l:bool(re.search(r'\bDone \([\d.]+s\)!',l)),
                                 'Minecraft 1.21.1 Fabric ready',150)
                    need(any('Loading Minecraft 1.21.1 with Fabric Loader 0.20.1' in l for l in console.lines)
                         and any(re.search(r'- cobblemon 1\.8\.4\b',l) for l in console.lines),
                         'pinned Fabric/Cobblemon startup not observed')
                    need(not any(('Failed to load function' in l or
                                   'Failed to parse function' in l) for l in console.lines),
                         'native datapack load failed')
                    checks=scenario(console,chunks,footing)
                    console.send('save-all flush')
                    console.wait(lambda l:'Saved the game' in l,'clean save flush')
                finally:
                    if proc.poll() is None:
                        try:
                            console.send('stop')
                            proc.wait(timeout=25)
                        except (OSError,ValueError,subprocess.TimeoutExpired):
                            if proc.poll() is None:
                                proc.kill()
                                proc.wait(timeout=10)
                    console.reader.join(timeout=3)
                need(proc.returncode==0 and any('All dimensions are saved' in l for l in console.lines),
                     'clean Fabric shutdown not observed')
                need(not any('joined the game' in l for l in console.lines),'unexpected client joined')
        finally:
            eula.unlink(missing_ok=True)
        playerdir=root/WORLD/'playerdata'
        need(not playerdir.exists() or not any(playerdir.iterdir()),'unexpected player records')
        need(all(json.loads((root/n).read_text())==[] for n in ('whitelist.json','ops.json')),
             'allowlist policy changed')
        current=properties(props)
        need(all(current.get(k)==v for k,v in policy.items()),'network or authentication policy changed')
        return {'schema':'origins/headless-alpha-onboarding/1','sourceZipSha256':source_digest,
                'fabricBootstrapCacheSha256':CACHE,'verifiedCacheFiles':cached,
                'onlineModeAndEnforcedEmptyWhitelist':True,'zeroPlayers':True,
                'authServiceWarning':any('Failed to request yggdrasil public key' in l for l in console.lines),
                'noPlayerProfilesCreated':True,
                'cleanStop':True,'passes':True,**OFFLINE,**checks}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('archive','cache','output'):
        p.add_argument(name,type=Path)
    p.add_argument('--accept-eula-for-this-fixture',action='store_true')
    p.add_argument('--audit-only',action='store_true',help='check source selectors with no Java startup')
    a=p.parse_args()
    if a.audit_only==a.accept_eula_for_this_fixture:
        p.error('choose either offline audit or authorize EULA specifically for this temporary fixture')
    try:
        if a.audit_only:
            chunks,footing=audit(a.archive)
            report={'archiveExact':True,'realmDispatchAudited':True,'uniqueWitnessChunks':len(chunks),
                    'starterFootingSites':len(footing),'serverStarted':False}
        else:
            report=run(a.archive,a.cache)
    except (OSError,ValueError,RuntimeError) as e:
        a.output.write_text(json.dumps({'schema':'origins/headless-alpha-onboarding/1','passes':False,
                                       'reason':str(e)},indent=2)+'\n')
        raise
    a.output.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    raise SystemExit(main())
