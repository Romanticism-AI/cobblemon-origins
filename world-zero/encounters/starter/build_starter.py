"""Private ordinary starter controller. Generates vanilla commands, never installs a pack."""
import argparse
from collections import deque
from hashlib import sha256
import json
from pathlib import Path

NS='origins_starter'
# Site code is not a realm code above L3. Do not compare them directly.
SITES={'moraine':(1,1,3),'reedglass':(2,2,3),'cinderline':(3,3,3),
       'iceglass':(4,1,6),'fulgar':(5,2,6),'blackglass':(6,3,6),
       'whiteout':(7,1,10),'thunderhead':(8,2,10),'ashencrown':(9,3,10)}
STAGES=('start','prepare','test','combine')
STATION_RADIUS=2.7
REVIEWED={
'moraine':{'proof':'4fbfebe8fa75cf8df6319f8632ade6673d6f60bc6e4956090d04b5c26876029a',
 'jobs':['53ee2fb251c29a3e66b4646288777c667cecab1778e277ed32e1dda4101c205f',
         'bc4313e59afcca39f144a9523f58fb0af18e209fa2cfa1e362b5390105cc7858'],
 'anchorPaths':{'start':'threshold','prepare':'control_stances.Screen Lever','test':'control_stances.Settling Gauge',
                'combine':'control_stances.Runner Ledge','guardian':'chambers.Runner Vault.feet','return':'return_socket'}},
'reedglass':{'proof':'f84913de5014ad7353e5ac52df0128f4145d3215f817902438584b444d8a3abf',
 'jobs':['6abdbc57c1f85cb05fb67781926e1d405f042b91f54b2161c4a8d3d16357df34']},
'cinderline':{'proof':'466db0dc52ab3bdd6c97005944033a2e9f5d94990d62ea301abc12fb3130b792',
 'jobs':['5482f1b6e34b3b245aa9a4005da1dd748ed697c891db950323504e3a55c58c49']},
'iceglass':{'proof':'0cb2908b10c2b3ed6546925ca53ad78fe22efce0a1f7d2807ba05ebf6c2af687',
 'jobs':['bbc2ad11fd68b11dd99b5233a27e52d2f6cc13072c7e5b163acc426f5392f193'],
 'anchorPaths':{'start':'front_threshold','prepare':'chambers.Prism Landing.feet',
                'test':'chambers.Split Lens Gallery.feet','combine':'chambers.High Relay.feet',
                'return':'return_socket'}},
'fulgar':{'proof':'4e993e54ff8fe0072200daec1a1d264b01e23a77c98128b9a87f5ea5ddc914e8',
 'jobs':['d85c95e09a53891ed865f377b99f46b4fb8b54002b15417f4f0fbe9afbaae3d5']},
'blackglass':{'proof':'7b070bfac69f031ba27451c3e00e6a31722465d952e7607261e43c4e3b866319',
 'jobs':['f4d457d061970182bdc846b06f7aeb2e22eb7c6814b00c01e4e24ab7b4c2b620']},
'whiteout':{'proof':'53af2cf00e3904aa8d2d4823ebd813305c16ea498c060587ac611c6cd741062c',
 'jobs':['7563e36ddc34edc8cab97eead7137edb4c7175124d1eb4b5ecf0a2b963502051',
         'fc72133cab076ed6d3132593a8276a4d97bc66d094438e7c766e79a9daa6870c'],
 'anchorPaths':{'start':'entry','prepare':'rooms.Glacier Register','test':'rooms.Lens Gallery',
                'combine':'rooms.Crown Perch','return':'return'}},
'thunderhead':{'proof':'c3959864b00aa8c58aa249a477f169b4beda8d3fe1a561ae3f5c2cd4252b484a',
 'jobs':['ca076a661c89788f526bb9a7265171bf37518f5f44a963d943af635913182f24']},
'ashencrown':{'proof':'14f347f164f0d43a47c2ed7117b3f36e49993674a654767351e42d2c39dbd6ca',
 'jobs':['f5fc6643384b52db4c73a3fdca46068ef43262f1faf9d970df6f892678af8718']}}

HINT={
'moraine':('Lee el agua desde el abrigo.','Compara la marca de agua desde el descanso seco.',
            'Únete en el borde protegido; el guardián real requiere un vínculo de combate aparte.'),
'reedglass':('Lee el caudal desde la pasarela seca.','Comprueba ambos ramales desde el alivio.',
              'Reúnete en la ribera seca antes de cualquier combate.'),
'cinderline':('Revisa la cantera desde el primer abrigo.','Comprueba fractura y ventilación.',
              'Reúnete junto al frente estable; no se concede victoria por inspeccionar.'),
'iceglass':('Sube por Prism Landing. Las lentes pertenecen a una actividad independiente.',
             'Toma el descansillo central de Split Lens Gallery.',
             'Reúnete en High Relay. Esto no activa las lentes ni invoca un guardián.'),
'fulgar':('Sigue el eje seco hacia Load Bay.','Sube al descansillo de Conductor Court.',
           'Reúnete antes de Runworks Chamber. El retorno sigue abierto.'),
'blackglass':('Lee la jaula de carga desde el piso seco.','Avanza al banco inferior por la galería.',
               'Reúnete frente al banco estable. La balanza independiente no cambia aquí.'),
'whiteout':('Baja a Glacier Register por el paso seco.','Toma Lens Gallery y mira el camino de retorno.',
               'Crown Perch es sólo reconocimiento; no hay guardián ni rito aquí.'),
'thunderhead':('Lee la carta en el paso protegido.','Asciende a la veleta por el rumbo alto.',
                    'Verifica el acceso al arreglo, no el combate. Regreso por el refugio de la cresta.'),
'ashencrown':('Lee el terreno desde Crown Survey.','Cruza Feather Vault por el suelo seco.',
                  'Confirma el acceso al observatorio. La ceremonia del huevo queda separada.') }
UNSAFE={'water','lava','magma_block','powder_snow','fire','soul_fire','air','cave_air','void_air'}
AIR={'air','cave_air','void_air'}

def digest(p):return sha256(p.read_bytes()).hexdigest()

def dry_positions(job,anchors,late=False):
    blocks={}
    for chunk in job['chunks']:
        for x,z,y0,y1,m in chunk['columns']:
            for y in range(y0,y1+1):blocks[chunk['cx']*16+x,y,chunk['cz']*16+z]=m
    def dry(x,y,z):
        return (blocks.get((x,y-1,z),'air') not in UNSAFE
                and blocks.get((x,y,z),'air') in AIR
                and blocks.get((x,y+1,z),'air') in AIR)
    def walk(start,targets,blocked=()):
        if not dry(*start):raise ValueError(('not supported',start))
        seen={start};q=deque([start])
        while q and not targets.issubset(seen):
            x,y,z=q.popleft()
            for i,j in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                for h in (y,y-1,y+1):
                    loc=(i,h,j)
                    if loc in seen or loc in blocked or not dry(*loc):continue
                    if h>y and blocks.get((x,h+1,z),'air') not in AIR:continue
                    if h<y and blocks.get((i,y+1,j),'air') not in AIR:continue
                    seen.add(loc);q.append(loc)
        if not targets.issubset(seen):raise ValueError(('no dry link',targets-seen))
    for p in anchors.values():walk(p,set(anchors.values()))
    if late:
        # Stronger for the L10 compiler: independent in-job retreat even
        # when the entry column is deliberately removed from the walk graph.
        x,y,z=anchors['start']
        blocked={(x,k,z) for k in range(y-2,y+3)}
        for k in ('prepare','test','combine'):
            walk(anchors[k],{anchors['return']},blocked)
            walk(anchors['return'],{anchors[k]},blocked)
    return {k:blocks[(x,y-1,z)] for k,(x,y,z) in anchors.items()}

def load_manifest(path):
    manifest=json.loads(path.read_text())
    if manifest.get('schema')!='origins/canonical-starter-room-contract/1' or not set(manifest['rooms']) or set(manifest['rooms'])-set(SITES):
        raise ValueError('requires named canonical starter room jobs')
    for name,room in manifest['rooms'].items():
        if room['publicActivation'] is not False or room['reviewedGeometry'] is not True:
            raise ValueError('not an inactive reviewed room')
        review=REVIEWED[name]
        expected=set(review.get('anchorPaths',(*STAGES,'return','guardian')))
        if set(room['anchors'])!=expected:raise ValueError('incomplete or invented placements')
        site,realm,min_level=SITES[name]
        if room.get('minimumLevel',min_level)!=min_level:raise ValueError('level policy mismatch')
        room.update(siteCode=site,realmCode=realm,minimumLevel=min_level,
                    guardianStatus='candidate_unbound' if 'guardian' in expected else 'unassigned')
        a={k:tuple(v) for k,v in room['anchors'].items()}
        if (len(set(a.values()))!=len(a) or any(len(p)!=3 or any(type(x)!=int for x in p) for p in a.values())):
            raise ValueError('ambiguous anchor')
        job_names=room['job'] if isinstance(room['job'],list) else [room['job']]
        hashes=room['jobSha256'] if isinstance(room['jobSha256'],list) else [room['jobSha256']]
        proof=path.parent/room['proof']
        published=REVIEWED[name]
        if hashes!=published['jobs'] or room['proofSha256']!=published['proof']:
            raise ValueError('not one of the source-reviewed canonical room contracts')
        jobs=[path.parent/file for file in job_names]
        if [digest(j) for j in jobs]!=hashes or digest(proof)!=published['proof']:
            raise ValueError('content changed from placement review')
        data=[json.loads(job.read_text()) for job in jobs];p=json.loads(proof.read_text())
        if (any(part.get('schema')!='origins.world-zero.sparse-job.v1' for part in data) or
                any(p.get(k,False) is not False for k in ('new_runtime','installed','runtime_installed','live_mechanics','live_runtime','guardian_installed','realm_activated','client_verified'))):
            raise ValueError('unexpected geometry proof')
        names=published.get('anchorPaths',{k:'anchors.'+('entry' if k=='start' else k) for k in a})
        def read_location(path):
            node=p
            for field in path.split('.'):node=node[field]
            return tuple(node)
        if set(names)!=set(a) or any(read_location(v)!=a[k] for k,v in names.items()):
            raise ValueError('anchor mismatch against room proof')
        room['supports']=dry_positions({'chunks':[chunk for part in data for chunk in part['chunks']]},
                                       a,late=min_level==10)
        room['entryBlockedDryRetreat']=min_level==10
        room['nativeVictory']=False
        room['eggRitual']=False
        room['anchors']=a
    return manifest['rooms']

def fixture_rooms():
    # Syntax fixture only. Never eligible for hooks or admission.
    return {n:{'anchors':{k:(1000*code+5*i,80,1000*code) for i,k in
                          enumerate(REVIEWED[n].get('anchorPaths',(*STAGES,'return','guardian')))},
               'siteCode':code,'realmCode':realm,'minimumLevel':level}
            for n,(code,realm,level) in SITES.items()}

def build(out,rooms,*,verified=False,hooks=False,archive_presentation=False,archive_pair_origin=False,archive_challenge_feedback=False,archive_earned_level=False,blackglass_balance=False,iceglass_cross_lens=False,cinderline_tram_detour=False,thunderhead_shunt=False,moraine_clarifier=False,ashen_vows=False,fulgar_loop=False,whiteout_compass=False,reedglass_load=False):
    if blackglass_balance and (archive_presentation or not verified or not hooks or 'blackglass' not in rooms):
        raise ValueError('Blackglass balance requires a separate exact private hooked room build')
    if iceglass_cross_lens and (archive_presentation or not verified or not hooks or 'iceglass' not in rooms):
        raise ValueError('Iceglass cross-lens requires a separate exact private hooked room build')
    if cinderline_tram_detour and (archive_presentation or not verified or not hooks or 'cinderline' not in rooms):
        raise ValueError('Cinderline median detour requires a separate exact private hooked room build')
    if thunderhead_shunt and (archive_presentation or not verified or not hooks or 'thunderhead' not in rooms):
        raise ValueError('Thunderhead shunt requires a separate exact private hooked room build')
    if moraine_clarifier and (archive_presentation or not verified or not hooks or 'moraine' not in rooms):
        raise ValueError('Moraine clarifier requires a separate exact private hooked room build')
    if ashen_vows and (archive_presentation or not verified or not hooks or 'ashencrown' not in rooms):
        raise ValueError('Ashen vows require a separate exact private hooked room build')
    if fulgar_loop and (archive_presentation or not verified or not hooks or 'fulgar' not in rooms):
        raise ValueError('Fulgar loop requires a separate exact private hooked room build')
    if whiteout_compass and (archive_presentation or not verified or not hooks or 'whiteout' not in rooms):
        raise ValueError('Whiteout compass requires a separate exact private hooked room build')
    if reedglass_load and (archive_presentation or not verified or not hooks or 'reedglass' not in rooms):
        raise ValueError('Reedglass load trial requires a separate exact private hooked room build')
    # The exact 865e gameplay rehearsal must remain reproducible. This
    # changes presentation only, not any state guard, cost or return rule.
    if hooks and not verified:raise ValueError('fixtures cannot enable private hooks')
    def put(p,s):
        fn=out/p;fn.parent.mkdir(parents=True,exist_ok=True);fn.write_text(s+'\n')
    def js(p,o):put(p,json.dumps(o,ensure_ascii=False,indent=2))
    def fn(p,s):put(f'data/{NS}/function/'+p+'.mcfunction',s)
    def tell(s,color='aqua'):
        return 'title @s actionbar '+json.dumps({'text':s,'color':color},ensure_ascii=False)
    def chat(s,color='aqua'):
        return 'tellraw @s '+json.dumps({'text':s,'color':color},ensure_ascii=False)
    def cue(label, action, *, request='ocs_request'):
        return 'tellraw @s '+json.dumps([
            {'text':'Survey · ','color':'gray'},
            {'text':label,'color':'gold','underlined':True,
             'clickEvent':{'action':'run_command','value':f'/trigger {request} set {action}'}}],
             ensure_ascii=False)
    def journal_objective(site):
        return 'ocj_'+site
    names=dict(moraine='Moraine Intake',reedglass='Reedglass Sluice',cinderline='Cinderline Quarry',
               iceglass='Iceglass Relay',fulgar='Fulgar Runworks',blackglass='Blackglass Hoist',
               whiteout='Whiteout Roost',thunderhead='Thunderhead Array',ashencrown='Ashen Crown')
    realm_names={1:'Articuno',2:'Zapdos',3:'Moltres'}
    journal_gate=('if score #armed owca_gate matches 1 if score #armed owpa_gate matches 1 '
                  'if score #armed ocs_ctl matches 1 if score #geometry ocs_ctl matches 1 '
                  'if score #journal ocs_ctl matches 1')
    journal_players='@a[gamemode=adventure,scores={owz_realm=1..3,owpa_home=1..3,owzp_class=1..6,owzp_lv=1..10,owz_entry_safe=..0}]'
    js('pack.mcmeta',{'pack':{'pack_format':48,'description':'ORIGINS canonical physical room readiness L3/L6/L10, dormant'}})
    js('room-contract.json',{'verifiedGeometry':verified,'privateHooks':hooks,
                                'liveAuthority':False,'nativeVictory':False,'rooms':rooms})
    for n in ('load','tick'):js(f'data/minecraft/tags/function/{n}.json',{'values':[f'{NS}:{n}'] if hooks else []})
    objs=('ctl','clock','nonce','group','size','site','role','level','exp','stage','seen',
          'bg','bz','bs','br','bw','min','dm','live','exit','ret')
    fn('load','\n'.join([*(f'scoreboard objectives add ocs_{s} dummy' for s in objs),
            'scoreboard objectives add ocs_request trigger','scoreboard objectives add ocs_journal trigger',
            'scoreboard objectives add ocs_deaths deathCount',
            f'scoreboard players set #journal ocs_ctl {int(hooks)}',
            *(f'scoreboard objectives add {journal_objective(k)} dummy' for k in rooms),
            'scoreboard players set #armed ocs_ctl 0','scoreboard players set #geometry ocs_ctl 0',*(f'scoreboard players set #room_{k} ocs_ctl 0' for k in rooms)]))
    fn('tick',f'''execute store result score #now ocs_clock run time query gametime
execute as @a[scores={{ocs_nonce=1..,ocs_stage=0..4}}] run function {NS}:reconcile
execute as @a[scores={{ocs_request=1..5}}] at @s run function {NS}:request
scoreboard players reset @a ocs_request
scoreboard players enable @a[scores={{ocs_nonce=1..,ocs_stage=0..4}}] ocs_request
execute {journal_gate} as {journal_players} at @s if dimension minecraft:overworld if score @s owpa_home = @s owz_realm run function {NS}:journal/request
scoreboard players reset @a[scores={{ocs_journal=1..}}] ocs_journal
scoreboard players reset @a[scores={{ocs_journal=..-1}}] ocs_journal''')
    snapshot='data remove storage origins_starter:tmp nonce\nexecute store result storage origins_starter:tmp nonce int 1 run scoreboard players get @s ocs_nonce'
    fn('authority/read',snapshot+f'\nscoreboard players set #alive ocs_ctl 0\nfunction {NS}:macro/read with storage origins_starter:tmp')
    fn('macro/read','$execute if score #r$(nonce) ocs_live matches 1 run scoreboard players set #alive ocs_ctl 1')
    fn('macro/admit','$execute unless score #r$(nonce) ocs_live matches 0..1 run scoreboard players set #r$(nonce) ocs_live 1')
    fn('macro/cancel','''$scoreboard players set #r$(nonce) ocs_live 0
$scoreboard players reset #r$(nonce)_1 ocs_ret
$scoreboard players reset #r$(nonce)_2 ocs_ret''')
    fn('macro/retire_pair_seat','''$execute if score @s ocs_role matches 1 run scoreboard players set #r$(nonce)_1 ocs_ret 1
$execute if score @s ocs_role matches 2 run scoreboard players set #r$(nonce)_2 ocs_ret 1
$execute if score #r$(nonce)_1 ocs_ret matches 1 if score #r$(nonce)_2 ocs_ret matches 1 run return 1
return 0''')
    fn('request',f'''execute if score @s ocs_request matches 3 if score @s ocs_stage matches 0..4 if score @s ocs_nonce = @s ocs_seen run return run function {NS}:leave
execute if score @s ocs_request matches 4 if score @s ocs_stage matches 0..4 run function {NS}:status
execute if score @s ocs_request matches 5 if score @s ocs_stage matches 4 run function {NS}:verify_return
execute if score @s ocs_request matches 1..2 if score @s ocs_nonce matches 1.. run function {NS}:check''')
    # Untrusted players can only send a request, never issue a ticket. Nonce
    # lifetime is persisted as its own scoreboard holder for offline revocation.
    fn('close',snapshot+f'\nfunction {NS}:macro/cancel with storage origins_starter:tmp\nfunction {NS}:drop')
    fn('clear_seat','\n'.join(f'scoreboard players reset @s ocs_{k}' for k in
                             ('nonce','group','size','site','role','level','exp','stage','bg','bz','bs','br','bw','min','dm')))
    fn('drop',f'function {NS}:clear_seat\n'+tell('Intento cerrado. El camino de regreso sigue libre.','yellow'))
    # Health can reach zero before the native DeathTime/death scoreboard update.
    alive_nbt='if entity @s[nbt={DeathTime:0s}] unless entity @s[nbt={Health:0.0f}]'
    reject_dead=('execute unless entity @s[nbt={DeathTime:0s}] run return 0\n'
                 'execute if entity @s[nbt={Health:0.0f}] run return 0')
    if archive_presentation:
        fn('status','\n'.join([f'execute if score @s ocs_stage matches {i} run '+tell(s) for i,s in enumerate((
            '0: comienza en el refugio con /trigger ocs_request set 1.',
            '1: preparación. Usa /trigger ocs_request set 2 en el control.',
            '2: prueba. Confirma el siguiente control.',
            '3: combinación. Reúnete si vas en dupla.',
            '4: confirma tu salida con /trigger ocs_request set 5. Luego usa 3 para cerrar tu turno.'))]))
    else:
        fn('status',reject_dead+'\n'+f'function {NS}:authority/read\n'
           'execute unless score #alive ocs_ctl matches 1 run return 0\n'
           'execute unless score @s ocs_nonce = @s ocs_seen run return 0\n'
           f'function {NS}:prompt/current')
        fn('prompt/current','\n'.join(f'execute if score @s ocs_stage matches {i} run return run function {NS}:prompt/{i}'
                                      for i in range(5)))
        for stage,label in enumerate(('Start at the entrance','Check the preparation station',
                                      'Check the test station','Confirm at the meeting point')):
            active=2 if stage==2 else 1
            fn(f'prompt/{stage}','\n'.join((
                f'execute if score @s ocs_size matches 2 unless score @s ocs_role matches {active} run return run '+
                chat('En el siguiente control, confirma tu compañero. Permanece a su lado.','gray'),
                cue(f'[{label}]',1 if stage==0 else 2))))
        fn('prompt/4','\n'.join((
            'execute if score @s ocs_exit = @s ocs_nonce run return run '+cue('[End my survey]',3),
            chat('Sigue la salida señalada. Confirma tu salida cuando estés de pie en el punto de retorno.','aqua'),
            cue('[Confirm my exit]',5))))
    # A ticket certifies the admission level, not future entitlement. The
    # canonical expedition score remains authoritative for the floor, and a
    # missing/reset/corrupt score must not authorize a stale room ticket.
    # Historical independently signed artifacts reproduce their old commands.
    enforce_level=not (archive_presentation or archive_earned_level)
    live_level_guard=(' if score @s owzp_lv matches 1..10 if score @s owzp_lv >= @s ocs_min'
                      if enforce_level else '')
    live_level_reconcile=(f'\nexecute unless score @s owzp_lv matches 1..10 run return run function {NS}:close'
                          f'\nexecute unless score @s owzp_lv >= @s ocs_min run return run function {NS}:close'
                          if enforce_level else '')
    fn('reconcile',f'''execute unless score @s ocs_nonce = @s ocs_seen run return run function {NS}:drop
function {NS}:authority/read
execute if score #alive ocs_ctl matches 0 run return run function {NS}:drop
execute unless entity @s[nbt={{DeathTime:0s}}] run return run function {NS}:close
execute if entity @s[nbt={{Health:0.0f}}] run return run function {NS}:close
execute unless score #now ocs_clock matches 0.. run return run function {NS}:close
execute unless score @s ocs_exp > #now ocs_clock run return run function {NS}:close
execute unless score @s owz_realm = @s ocs_bw run return run function {NS}:close
execute unless score @s ocs_level >= @s ocs_min run return run function {NS}:close{live_level_reconcile}
execute unless score @s ocs_deaths = @s ocs_dm run return run function {NS}:close''')
    guards=alive_nbt+' if score @s ocs_nonce = @s ocs_seen if score @s ocs_group = @s ocs_bg if score @s ocs_size = @s ocs_bz if score @s ocs_role = @s ocs_br if score @s ocs_site = @s ocs_bs if score @s owz_realm = @s ocs_bw if score @s ocs_level >= @s ocs_min if score @s ocs_exp > #now ocs_clock if score @s ocs_deaths = @s ocs_dm'+live_level_guard
    fn('leave',f'''execute if score @s ocs_stage matches 4 if score @s ocs_size matches 2 if score @s ocs_role matches 1..2 if score @s ocs_exit = @s ocs_nonce {guards} run return run function {NS}:release_pair_seat
execute if score @s ocs_stage matches 4 if score @s ocs_size matches 2 run return run {tell('En pareja, confirma primero tu propia salida con /trigger ocs_request set 5.','yellow')}
function {NS}:close''')
    fn('release_pair_seat',f'''function {NS}:authority/read
execute unless score #alive ocs_ctl matches 1 run return run function {NS}:drop
scoreboard players set #retired ocs_ctl 0
execute store result score #retired ocs_ctl run function {NS}:macro/retire_pair_seat with storage origins_starter:tmp
execute if score #retired ocs_ctl matches 1 run return run function {NS}:close
function {NS}:clear_seat
'''+tell('Tu salida quedó registrada. El otro integrante conserva su turno para confirmar la suya.'))
    # Physical progress starts at admission, not only at the final return.
    # In paired checks, independently bind both participants to grounded
    # Adventure Mode; the acting player's input is not evidence for a peer.
    physical=('gamemode=!spectator' if archive_presentation else 'gamemode=adventure,nbt={OnGround:1b}')
    peer_hint=('Tu compañero inscrito debe estar presente en este control.' if archive_presentation else
               'Tu compañero inscrito debe estar de pie cerca del control en modo aventura.')
    common='if score #armed owca_gate matches 1 if score #armed ocs_ctl matches 1 if score #now ocs_clock matches 0..'
    verified_guard='if score #geometry ocs_ctl matches 1'
    recovery={
        'moraine':'Meltwater Clarifier: screen out grit, settle the silt, then finish testing two clear measures at Runner Ledge.',
        'reedglass':'Gangboard Load Trial: witness and cross both decks north to south. In a duo, keep the winch operator in place.',
        'cinderline':'Split Tram: inspect the west face of the basalt median, then mark and signal the south detour.',
        'iceglass':'Split Lens Gallery: charge West Lens, fire East Lens, then regroup. Solo transfer expires after 9 seconds.',
        'fulgar':'Conductor Split: take High Walk out and Low Walk back alone; as a duo, each maintain your assigned dry walk.',
        'blackglass':'Blackglass: test a balanced counterweight at the brake before confirming the survey.',
        'whiteout':'Crown Compass: set intake North and outlet East, then check alignment together at Crown Perch.',
        'thunderhead':'Branch Shunt: mark the feed at Weather Chart, leave exactly one feed live, and test at Array Threshold.',
        'ashencrown':'Three Pledges: read Crown Survey and Feather Vault, then invoke the three standards in the pledged order.',
    }
    fns=[]; admissions=[]; returns=[]
    for site in rooms:
        code,realm_code,min_level=SITES[site]
        anchors=rooms[site]['anchors']
        def pos(pos):x,y,z=pos;return f'{x+.5} {y} {z+.5}'
        siteguard=f'{common} {verified_guard} if score #room_{site} ocs_ctl matches 1'
        def footprint(label):
            x,y,z=anchors[label];material=rooms[site].get('supports',{}).get(label,'stone')
            mat=material if ':' in material else 'minecraft:'+material
            return f'if block {x} {y-1} {z} {mat} if block {x} {y} {z} minecraft:air if block {x} {y+1} {z} minecraft:air'
        realm=f'owz_realm={realm_code},ocs_site={code}'
        earned_admission=f',owzp_lv={min_level}..10' if enforce_level else ''
        admissions.append(f'execute at @s if dimension minecraft:overworld positioned {pos(anchors["start"])} {siteguard} {footprint("start")} if entity @s[distance=..5,{physical},scores={{{realm},ocs_level={min_level}..,ocs_nonce=1..,ocs_group=1..,ocs_size=1..2,ocs_role=1..2{earned_admission}}}] if score @s ocs_role <= @s ocs_size if score @s ocs_exp > #now ocs_clock run function {NS}:authority/admit_verified/{site}')
        exit_pos=pos(anchors['return'])
        returns.append(f'execute at @s if dimension minecraft:overworld positioned {exit_pos} {siteguard} {footprint("return")} if entity @s[distance=..2,gamemode=adventure,nbt={{OnGround:1b}},scores={{{realm},ocs_stage=4,ocs_nonce=1..}}] {guards} run return run function {NS}:record_return')
        for n,label in enumerate(STAGES):
            point=pos(anchors[label]);requested=1 if n==0 else 2
            a=2 if n==2 else 1;b=3-a
            guard=f'execute at @s if dimension minecraft:overworld positioned {point} {siteguard} {footprint(label)} if entity @s[distance=..{STATION_RADIUS},{physical},scores={{{realm},ocs_stage={n},ocs_request={requested},ocs_level={min_level}..}}] {guards}'
            counterweight=(' if score #armed obhb_gate matches 1 if score @s obhb_done = @s ocs_nonce'
                           ' if score @s obhb_seen = @s obhb_left'
                           if blackglass_balance and site=='blackglass' and label=='combine' else '')
            cross_lens=(' if score #armed oir_ctl matches 1 if score @s oir_done = @s ocs_nonce'
                        if iceglass_cross_lens and site=='iceglass' and label=='test' else '')
            tram=(' if score #armed otr_ctl matches 1 if score @s otr_done = @s ocs_nonce'
                  ' if score @s otr_stamp = @s otr_leave'
                  if cinderline_tram_detour and site=='cinderline' and label=='test' else '')
            shunt=(' if score #armed ots_ctl matches 1 if score @s ots_done = @s ocs_nonce'
                   ' if score @s ots_stamp = @s ots_leave'
                   if thunderhead_shunt and site=='thunderhead' and label=='combine' else '')
            clarify=(' if score #armed omc_ctl matches 1 if score @s omc_done = @s ocs_nonce'
                     ' if score @s omc_stamp = @s omc_leave'
                     if moraine_clarifier and site=='moraine' and label=='combine' else '')
            vows=(' if score #armed oav_ctl matches 1 if score @s oav_done = @s ocs_nonce'
                  ' if score @s oav_stamp = @s oav_leave'
                  if ashen_vows and site=='ashencrown' and label=='combine' else '')
            fulgar_trace=(' if score #armed ofl_ctl matches 1 if score @s ofl_done = @s ocs_nonce'
                          ' if score @s ofl_stamp = @s ofl_leave'
                          if fulgar_loop and site=='fulgar' and label=='combine' else '')
            compass=(' if score #armed owq_ctl matches 1 if score @s owq_done = @s ocs_nonce'
                     ' if score @s owq_stamp = @s owq_leave'
                     if whiteout_compass and site=='whiteout' and label=='combine' else '')
            load_trial=(' if score #armed orl_ctl matches 1 if score #armed owrg_ctl matches 1'
                        ' if score @s orl_done = @s ocs_nonce if score @s orl_stamp = @s orl_leave'
                        if reedglass_load and site=='reedglass' and label=='test' else '')
            challenge=counterweight+cross_lens+tram+shunt+clarify+vows+fulgar_trace+compass+load_trial
            active=[f' if score @s ocs_size matches {size} if score @s ocs_role matches {role}'
                    for size,role in ((1,1),(2,a))]
            for seat,action in zip(active,('step','pair')):
                fns.append(f'{guard}{challenge}{seat} run return run function {NS}:{action}/{site}/{label}')
            if challenge and not archive_challenge_feedback:
                # Valid, grounded active seats at this exact checkpoint get
                # specific guidance. All normal progress branches above
                # retain both provenance checks and both required roles.
                armed=''.join(' if score #armed '+token.split(' ',1)[0]+' matches 1'
                              for token in challenge.split(' if score #armed ')[1:])
                for seat in active:
                    fns.append(f'{guard}{seat}{armed} run return run '+chat(recovery[site],'yellow'))
                    fns.append(f'{guard}{seat} run return run '+chat(
                        'This room’s challenge controls are unavailable. The physical exit is still open.','yellow'))
            msg=(HINT[site][n] if n<3 else
                 'Lectura del recorrido registrada; no hay victoria, huevo ni bono.' if min_level==10
                 else 'Ruta de control confirmada, sin guardianes ni pago.')
            if iceglass_cross_lens and site=='iceglass' and label=='prepare':
                msg=('Split Lens Gallery: solo, charge West Lens and cross to East in 9 seconds. '
                     'In a duo, role 1 holds West; role 2 fires East. Regroup after alignment.')
            if cinderline_tram_detour and site=='cinderline' and label=='prepare':
                msg=('Split Tram: check the basalt median at its west face, then mark the south detour. '
                     'In a duo, role 1 inspects and meets at the marker; role 2 walks the detour and signals.')
            if thunderhead_shunt and site=='thunderhead' and label=='test':
                msg=('Thunderhead: record a feed at Weather Chart; set both the exposed Vane and sheltered Lee. '
                     'Only the selected feed may be live. Test at Array Threshold before you confirm.')
            if moraine_clarifier and site=='moraine' and label=='start':
                msg=('Moraine Intake: draw fresh at the copper screen, remove grit, then settle the silt. '
                     'The Runner needs both clear measures. In a duo, role 1 screens and role 2 settles.')
            if ashen_vows and site=='ashencrown' and label=='start':
                msg=('Ashen Crown: read a Crown Survey fragment and the Feather Vault inscription. '
                     'Use both to order the three standards in the Observatory. '
                     'In a duo, role 1 reads the Survey, role 2 reads the Vault.')
            if fulgar_loop and site=='fulgar' and label=='prepare':
                msg=('Conductor Split: duo role 1 traces High Walk, role 2 traces Low Walk. '
                     'Solo, trace High Walk outward and follow Low Walk back. The center freight path does not count.')
            if whiteout_compass and site=='whiteout' and label=='test':
                msg=('At Crown Perch, align intake North and outlet East. The drive wheel advances both; '
                     'the trim wheel only adjusts outlet. In a duo, role 1 drives and role 2 trims.')
            if reedglass_load and site=='reedglass' and label=='prepare':
                msg=('Diversion Gallery: lower and witness each physical gangboard deck, then cross both north to south. '
                     'In a duo, role 1 supervises at the winch and role 2 crosses.')
            fn(f'step/{site}/{label}',f'scoreboard players add @s ocs_stage 1\n'+tell(msg)+(f'\nfunction {NS}:prompt/current' if not archive_presentation else ''))
            late_hint=('Both normal seats must file the two physical gangboard loads before this survey.' if load_trial else
                       'Both original compass operators must finish alignment at Crown Perch.' if compass else
                       'Both original seats must finish their assigned dry conductor traces.' if fulgar_trace else
                       'Both original readers must record the three pledges before this survey control.' if vows else
                       'Test two clear measures at Runner Ledge with both original roles.' if clarify else
                       'Both seats must test the single selected feed at Array Threshold.' if shunt else
                       'Inspect the basalt median and certify both south shoulders first.' if tram else
                       'Both players must align the West and East Lenses, then regroup here.' if cross_lens else
                       'Tu compañero debe estar aquí y calibrar su propio contrapeso.' if counterweight else peer_hint)
            peers=f'@a[distance=..3.3,{physical},scores={{{realm},ocs_stage={n},ocs_role={b},ocs_size=2,ocs_level={min_level}..}}]'
            # check dispatches from the signed station. Recenter explicitly
            # on the actor before evaluating pair distance, then bound the
            # peer independently to that same signed station.
            # Historical reproducibility opts into the old command context.
            actor_origin='' if archive_presentation or archive_pair_origin else 'at @s '
            peer_station=('' if archive_presentation else
                          f' positioned {point} if entity @s[distance=..{STATION_RADIUS}]')
            fn(f'pair/{site}/{label}',f'''tag @a[tag=ocs_actor] remove ocs_actor
tag @a[tag=ocs_peer] remove ocs_peer
tag @s add ocs_actor
scoreboard players set #matches ocs_ctl 0
execute {actor_origin}as {peers} at @s if dimension minecraft:overworld{peer_station} {guards}{counterweight}{cross_lens}{tram}{shunt}{clarify}{vows}{fulgar_trace}{compass}{load_trial} if score @s ocs_group = @a[tag=ocs_actor,limit=1] ocs_group if score @s ocs_nonce = @a[tag=ocs_actor,limit=1] ocs_nonce run function {NS}:mark
execute if score #matches ocs_ctl matches 1 run function {NS}:accept/{site}/{label}
execute unless score #matches ocs_ctl matches 1 run {tell(late_hint,'yellow')}
tag @a[tag=ocs_actor] remove ocs_actor
tag @a[tag=ocs_peer] remove ocs_peer''')
            fn(f'accept/{site}/{label}',f'''scoreboard players add @a[tag=ocs_peer,limit=1] ocs_stage 1
function {NS}:step/{site}/{label}'''
               +(f'\nexecute as @a[tag=ocs_peer,limit=1] run function {NS}:prompt/current' if not archive_presentation else ''))
    fn('verify_return',reject_dead+f'\nfunction {NS}:authority/read\nexecute unless score #alive ocs_ctl matches 1 run return 0\n'
       +'\n'.join(returns)+'\n'+tell('Busca la salida física señalada.','yellow'))
    fn('record_return','execute if score @s ocs_exit = @s ocs_nonce run return 0\n'
       'scoreboard players operation @s ocs_exit = @s ocs_nonce\n'
       +'\n'.join(f'execute if score @s ocs_site matches {SITES[site][0]} run scoreboard players set @s {journal_objective(site)} 1\n' for site in rooms)
       +(tell('Salida física registrada. Consulta /trigger ocs_journal set 1. No certifica una victoria.')
         if archive_presentation else tell('Salida física registrada. No certifica una victoria.')
         +'\n'+cue('[Open survey journal]',1,request='ocs_journal')
         +f'\nfunction {NS}:prompt/current'))
    journal_rooms=[]
    for realm,title in realm_names.items():
        realm_sites=sorted((site for site in rooms if SITES[site][1]==realm),key=lambda site:SITES[site][2])
        if not realm_sites:continue
        journal_rooms.append(f'execute if score @s owz_realm matches {realm} run function {NS}:journal/{realm}')
        lines=[chat(f'{title} · registro de recorridos físicos. No registra victorias.')]
        for site in realm_sites:
            score=journal_objective(site)
            label=f'{names[site]} (nivel {SITES[site][2]})'
            lines.extend([
                f'execute if score @s {score} matches 1 run '+chat(f'{label}: salida registrada.','green'),
                f'execute unless score @s {score} matches 1 run '+chat(f'{label}: sin salida registrada.','gray')
            ])
        fn(f'journal/{realm}','\n'.join(lines))
    fn('journal/request',reject_dead+f'\nexecute if score @s ocs_journal matches 1 run function {NS}:journal/read'
       +'\nscoreboard players set @s ocs_journal 0\nscoreboard players enable @s ocs_journal')
    fn('journal/read','\n'.join(journal_rooms))
    fn('authority/admit',reject_dead+'\n'+'\n'.join(admissions))
    for site in rooms:
        _,bound_realm,required_level=SITES[site]
        fn('authority/admit_verified/'+site,f'''execute unless score @s ocs_seen matches 0.. run scoreboard players set @s ocs_seen 0
execute if score @s ocs_nonce > @s ocs_seen run function {NS}:authority/bind/{site}''')
        fn('authority/bind/'+site,f'''scoreboard players set @s ocs_bw {bound_realm}
scoreboard players set @s ocs_min {required_level}
function {NS}:authority/bind''')
    fn('authority/bind',snapshot+f'''\nfunction {NS}:macro/admit with storage origins_starter:tmp
function {NS}:authority/read
execute unless score #alive ocs_ctl matches 1 run return 0
scoreboard players operation @s ocs_seen = @s ocs_nonce
scoreboard players operation @s ocs_bg = @s ocs_group
scoreboard players operation @s ocs_bz = @s ocs_size
scoreboard players operation @s ocs_bs = @s ocs_site
scoreboard players operation @s ocs_br = @s ocs_role
scoreboard players add @s ocs_deaths 0
scoreboard players operation @s ocs_dm = @s ocs_deaths
scoreboard players set @s ocs_stage 0''')
    fn('check',reject_dead+f'\nfunction {NS}:authority/read\nexecute unless score #alive ocs_ctl matches 1 run return 0\n'
       +'\n'.join(fns)+('' if archive_presentation else '\n'+
           tell('Ponte de pie junto al control indicado en modo aventura, o consulta el estado.','yellow')))
    fn('mark','tag @s add ocs_peer\nscoreboard players add #matches ocs_ctl 1')
    # A reviewed package sets no flags on its own. Authority must provision
    # both group identity and explicit realm geometry verification each boot.
    if verified:
        fn('geometry/verified','execute unless score #armed owca_gate matches 1 run return 0\nscoreboard players set #geometry ocs_ctl 1')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path);p.add_argument('--manifest',type=Path)
    p.add_argument('--private-hooks',action='store_true')
    p.add_argument('--archive-challenge-feedback',action='store_true',help='Preserve historical failure prompts')
    p.add_argument('--archive-earned-level',action='store_true',help='Reproduce historical ticket-only level checks, never current assembly')
    p.add_argument('--archive-pair-origin',action='store_true',help='Reproduce historical station-centered witness commands only')
    p.add_argument('--blackglass-balance',action='store_true')
    p.add_argument('--iceglass-cross-lens',action='store_true')
    p.add_argument('--cinderline-tram-detour',action='store_true')
    p.add_argument('--thunderhead-shunt',action='store_true')
    p.add_argument('--moraine-clarifier',action='store_true')
    p.add_argument('--ashen-vows',action='store_true')
    p.add_argument('--fulgar-loop',action='store_true')
    p.add_argument('--whiteout-compass',action='store_true')
    p.add_argument('--reedglass-load',action='store_true')
    a=p.parse_args()
    if a.private_hooks and not a.manifest:p.error('provide verified canonical room artifacts')
    build(a.output,load_manifest(a.manifest) if a.manifest else fixture_rooms(),
          verified=bool(a.manifest),hooks=a.private_hooks,archive_pair_origin=a.archive_pair_origin,archive_challenge_feedback=a.archive_challenge_feedback,archive_earned_level=a.archive_earned_level,blackglass_balance=a.blackglass_balance,iceglass_cross_lens=a.iceglass_cross_lens,cinderline_tram_detour=a.cinderline_tram_detour,thunderhead_shunt=a.thunderhead_shunt,moraine_clarifier=a.moraine_clarifier,ashen_vows=a.ashen_vows,fulgar_loop=a.fulgar_loop,whiteout_compass=a.whiteout_compass,reedglass_load=a.reedglass_load)
