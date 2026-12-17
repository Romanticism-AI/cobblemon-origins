from base64 import b64decode
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,sys,unittest
from functools import lru_cache
from hashlib import sha256
from math import floor
from canonical_rift_ring import MODEL,N,CD,BOND,COURT,CORNERS,FLOOR,build,write
from regional.build_rift_ring_art import build as art, assets

CATALOG=os.getenv('ORIGINS_CANONICAL_CATALOG')

class RiftRing(unittest.TestCase):
    def catalog(self,d,approved=True):
        p=Path(d)/'catalog.json'
        p.write_text(json.dumps({'registry':[dict(id='F007',species='Abra',types=['Psychic'],realms=['Articuno'],**{'class':'Mage'},
                         approval='user_approved' if approved else 'agent_reviewed')],
                 'approvedNotes':['F007: Rift Ring / Blink. Blink 4 bloques, 25 s, sin invulnerabilidad.']}))
        return p

    def test_dormant_and_fails_closed_on_authority_or_collision(self):
        with TemporaryDirectory() as d:
            files=build(self.catalog(d))
            def get(p):return files[f'data/{N}/function/{p}.mcfunction']
            self.assertIn('#armed owrg_gate 0',get('load'))
            self.assertNotIn('owrg_cd',get('operator/disarm'))
            self.assertIn('owzp_class=4',get('scope'))
            self.assertIn(BOND,get('scope'))
            self.assertIn('weapon.offhand minecraft:amethyst_shard[custom_model_data='+str(MODEL),get('scope'))
            self.assertEqual(get('path').count(':body'),17)
            self.assertIn('loaded ~ ~ ~',get('clear_column'))
            self.assertIn('minecraft:air',get('clear_column'))
            self.assertEqual(get('landing').count(':landing'),5)
            q=get('request')
            self.assertLess(q.index(':path'),q.index('run teleport'))
            self.assertLess(q.index('owrg_move matches 1'),q.index(CD+' 500'))
            self.assertNotIn('effect give',''.join(files.values()))
            self.assertNotIn('tag @s add '+BOND,''.join(files.values()))
            self.assertNotIn('give @s',''.join(files.values()))
            with self.assertRaises(ValueError):build(self.catalog(d,False))

    def test_existing_profile_hook_only_reports_read_only_requirement_gaps(self):
        with TemporaryDirectory() as d:
            files=build(self.catalog(d))
            tag=json.loads(files['data/origins_canonical_class/tags/function/profile_details.json'])
            self.assertEqual(tag,{'replace':False,'values':[N+':profile/requirements']})
            get=lambda p:files[f'data/{N}/function/{p}.mcfunction']
            check=get('profile/requirements')
            lines=check.splitlines()
            self.assertEqual(lines[:7],get('scope').splitlines()[:4] + [
                get('scope').splitlines()[4].replace(',tag='+BOND,''),
                get('scope').splitlines()[5],
                'tellraw @s {"text": "Rift Ring · Blink requirements (private trial)."}'])
            self.assertIn(f'unless entity @s[tag={BOND}] run tellraw @s',check)
            self.assertIn('unless items entity @s weapon.offhand minecraft:amethyst_shard',check)
            self.assertIn('no way to acquire the ring and does not add Ring inventory slots',check)
            self.assertIn('if function '+N+':scope run tellraw @s',check)
            for forbidden in ('scoreboard players',' run teleport','item replace','tag @s add','give @','clickEvent'):
                self.assertNotIn(forbidden,check)
            self.assertNotIn(N+':profile/requirements',get('tick')+get('interface')+get('request'))

    def test_art_has_exact_selector_and_editable_matching_geometry(self):
        model,editable,tex,ico=assets()
        self.assertEqual(len(model['elements']),16)
        self.assertEqual(len(editable['outliner']),3)
        self.assertEqual(b64decode(editable['textures'][0]['source'].split(',')[1]),tex)
        for m,e in zip(model['elements'],editable['elements'],strict=True):
            self.assertEqual(m['from'],e['from'])
            self.assertEqual(m['to'],e['to'])
            for face in m['faces']:
                self.assertEqual([4*v for v in m['faces'][face]['uv']],list(e['faces'][face]['uv']))
        from PIL import Image
        im=Image.open(BytesIO(ico))
        self.assertEqual((im.size,im.getextrema()[3]),((32,32),(0,255)))
        with TemporaryDirectory() as d:
            p=Path(d);gear=p/'gear.zip';out=p/'art'
            write(self.catalog(p),gear);art(out,gear)
            with ZipFile(out/'ORIGINS-Rift-Ring-Resource-Pack.zip') as z:
                a=json.loads(z.read('assets/minecraft/models/item/amethyst_shard.json'))
                self.assertEqual([m['predicate']['custom_model_data'] for m in a['overrides']],[MODEL,MODEL+1])
                self.assertTrue(a['overrides'][1]['model'].endswith('/carrier_default'))

    @unittest.skipUnless(os.getenv('ORIGINS_RIFT_GEOMETRY'),'requires exact native map')
    def test_native_court_has_clear_four_block_paths(self):
        sys.path.insert(0,str(Path(__file__).parent/'wildlife'))
        from audit_counterpart_habitats import chunk_payload
        from offline_anvil import parse_chunk
        path=Path(os.environ['ORIGINS_RIFT_GEOMETRY'])
        proof=json.loads((path.parent/'Region-Preview-Verification.json').read_text())
        self.assertIs(proof['native_minecraft_decode'],True)
        self.assertEqual(proof['sha256'],sha256(path.read_bytes()).hexdigest())
        x,y,z=COURT
        with ZipFile(path) as a:
            @lru_cache(maxsize=8)
            def chunk(cx,cz):
                p=a.read(f'region/r.{cx//32}.{cz//32}.mca')
                return parse_chunk(chunk_payload(p,cx,cz),cx,cz)
            def block(x,h,z):
                u,v=floor(x),floor(z)
                return chunk(u//16,v//16).get((u%16,h,v%16),'minecraft:air')
            offsets=((0,0),*CORNERS)
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                for i in range(17):
                    for ox,oz in offsets:
                        for h in (y,y+1):
                            self.assertEqual(block(x+.5+dx*i/4+ox,h,z+.5+dz*i/4+oz),'minecraft:air')
                for ox,oz in offsets:
                    self.assertIn(block(x+.5+dx*4+ox,y-1,z+.5+dz*4+oz),{'minecraft:'+f for f in FLOOR})

    @unittest.skipUnless(CATALOG,'set ORIGINS_CANONICAL_CATALOG to the exact approved catalogue')
    def test_real_reviewed_lineage(self):
        files=build(Path(CATALOG))
        doc=json.loads(files['origins-rift-ring.json'])
        self.assertEqual((doc['family'],doc['blink_blocks'],doc['active_ticks_cooldown']),('F007',4,500))
        self.assertFalse(doc['native_bond_provider_included'] or doc['gear_issuance_included'] or doc['player_tested'])

if __name__=='__main__':unittest.main()
