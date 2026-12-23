from contextlib import redirect_stdout
import gzip
from io import StringIO
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'platform'))
import instance as s
import save_evidence as ev

def zmake(path,items):
    path.parent.mkdir(exist_ok=True,parents=True)
    with ZipFile(path,'w') as z:
        for k,v in items.items():z.writestr(k,v)

def pack(path,extra=None,*,base=False):
    d={'pack.mcmeta':'{"pack":{"pack_format":48,"description":"fixture"}}'}
    if base:
        for name,text in {
            'worldgen/world_preset/void.json':'{}','function/admin/build.mcfunction':'# example',
            'function/realm/articuno/travel.mcfunction':
            'spawnpoint @s 158 112 116 -108\nteleport @s 158.5 112 116.5 -108 -10',
            'function/realm/zapdos/pick.mcfunction':'# unavailable',
            'function/realm/moltres/pick.mcfunction':'# unavailable',
        }.items():d['data/origins_zero/'+name]=text
    d.update(extra or {})
    zmake(path,d)

def nstr(text):
    data=text.encode('utf-8')
    return struct.pack('>H',len(data))+data

def record(d):
    out=b''
    for key,(typ,val) in d.items():
        out+=bytes([typ])+nstr(key)
        if typ==8:out+=nstr(val)
        elif typ==3:out+=struct.pack('>i',val)
        elif typ==10:out+=record(val)
        elif typ==9:out+=b'\x0a'+struct.pack('>i',len(val))+b''.join(record(x) for x in val)
    return out+b'\x00'

def nfile(file,d):
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_bytes(gzip.compress(b'\x0a\x00\x00'+record(d),mtime=0))

class Platform(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        dep=self.root/'deps'
        manifests=[]
        for f in s.lock()['artifacts']:
            d={**f}
            src=dep/f['file']
            if 'id' in f:
                zmake(src,{'fabric.mod.json':json.dumps({'id':f['id'],'version':f['version']})})
            else:
                zmake(src,{'install.properties':'fabric-loader-version=0.20.1\ngame-version=1.21.1',
                           'META-INF/MANIFEST.MF':'Implementation-Version: 1.1.2\n'})
            d['sha256']=s.digest(src)
            manifests.append(d)
        f=self.root/'test-lock.json'
        f.write_text(json.dumps({**s.lock(),'artifacts':manifests}),encoding='utf-8')
        self.p=patch.object(s,'LOCK',f)
        self.p.start()
        self.addCleanup(self.p.stop)
        self.instance=self.root/'instance'
        self.pack=self.root/'world.zip'
        pack(self.pack,base=True)
    def setup(self,addons=()):
        return s.setup(self.instance,self.pack,self.root/'deps',addons,25577)
    def test_dependency_pin_and_fresh_guard(self):
        state=self.setup()
        self.assertEqual(state['server_port'],25577)
        self.assertFalse((self.instance/'eula.txt').exists())
        self.assertEqual(s.inspect_instance(self.instance),state)
        with self.assertRaisesRegex(s.Invalid,'must not exist'):self.setup()
        (self.instance/'mods/unexpected.jar').write_text('not a mod')
        with self.assertRaisesRegex(s.Invalid,'Unexpected mod'):s.inspect_instance(self.instance)
    def test_private_stock_level_cap_is_exact_integer(self):
        self.setup()
        path=self.instance/'config/cobblemon/main.json'
        cfg=json.loads(path.read_text())
        self.assertEqual(cfg['maxPokemonLevel'],10)
        for wrong in (100,11,10.0,True,'10',None):
            changed=dict(cfg,maxPokemonLevel=wrong)
            path.write_text(json.dumps(changed))
            with self.assertRaisesRegex(s.Invalid,'level cap'):
                s.inspect_instance(self.instance)
        cfg.pop('maxPokemonLevel')
        path.write_text(json.dumps(cfg))
        with self.assertRaisesRegex(s.Invalid,'level cap'):
            s.inspect_instance(self.instance)
        cfg['maxPokemonLevel']=10
        path.write_text(json.dumps(cfg))
        self.assertEqual(s.inspect_instance(self.instance)['scope'],'isolated-loopback-test')
    def test_only_safe_addon_registration(self):
        a=self.root/'combat.zip'
        pack(a,{'data/origins_zero/function/combat/tick.mcfunction':'# module',
                'data/minecraft/tags/function/tick.json':'{"values":["origins_zero:combat/tick"]}'})
        economy=self.root/'economy.zip'
        pack(economy,{'data/stillwing_economy/function/tick.mcfunction':'# addon',
                      'data/minecraft/tags/function/tick.json':'{"values":["stillwing_economy:tick"]}',
                      'origins-frostpine-geometry.json':'{"schema":1}'})
        self.assertEqual(set(self.setup([a,economy])['packs']),{s.PACK,'combat.zip','economy.zip'})
        t=self.root/'combat-tag.zip'
        pack(t,{'data/origins_zero/tags/block/combat_air.json':'{"values":["minecraft:air"]}'})
        self.assertIn('data/origins_zero/tags/block/combat_air.json',s.verified_pack(t,addon=True))
        root=self.root/'bad.zip'
        for path,text in [('data/origins_zero/function/realm/choose.mcfunction','# override'),
            ('data/minecraft/tags/function/tick.json','{"replace":true,"values":[] }'),
            ('data/origins/function/tick.mcfunction','# legacy'),
            ('data/origins_aux/worldgen/biome/fake.json','{}')]:
            pack(root,{path:text})
            with self.subTest(path=path):
                with self.assertRaises(s.Invalid):s.verified_pack(root,addon=True)
    def test_dry_run_not_boot_and_eula_guard(self):
        self.setup()
        with patch.object(s.shutil,'which',return_value='/bin/test-java'),patch.object(s.subprocess,'run',
            return_value=SimpleNamespace(stdout='',stderr='openjdk version "21.0.13"')),patch.object(s.subprocess,'call') as boot:
            report=s.start(self.instance,dry_run=True)
            self.assertFalse(report['eula'])
            self.assertFalse(report['minecraft_server_booted'])
            with self.assertRaisesRegex(s.Invalid,'already accepted EULA'):
                s.start(self.instance)
            boot.assert_not_called()
        self.assertFalse((self.instance/'eula.txt').exists())
    def test_saved_evidence_not_client_verification(self):
        self.setup()
        root=self.instance/'world-zero'
        nfile(root/'level.dat',{'Data':(10,{'DataVersion':(3,3955)})})
        def score(n,o,v):return {'Name':(8,n),'Objective':(8,o),'Score':(3,v)}
        nfile(root/'data/scoreboard.dat',{'data':(10,{'PlayerScores':(9,[score('#build','owz_state',2),
             score('test-fixture','owz_realm',1),score('other-fixture','owz_realm',0)])})})
        nfile(root/'playerdata/test-fixture.dat',{'SpawnX':(3,158),'SpawnY':(3,112),'SpawnZ':(3,116),
              'SpawnDimension':(8,'minecraft:overworld')})
        e=ev.load_evidence(self.instance)
        self.assertEqual(e['saved_build_state'],2)
        self.assertEqual(e['saved_stillwing_spawnpoints'],1)
        self.assertEqual(e['saved_unavailable_realm_selections'],0)
        self.assertFalse(e['proven_live_client_respawn'])
        self.assertEqual(s.inspect_instance(self.instance)['scope'],'isolated-loopback-test')

if __name__=='__main__':unittest.main()
