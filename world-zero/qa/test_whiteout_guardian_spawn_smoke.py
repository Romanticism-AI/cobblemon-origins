import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from whiteout_guardian_spawn_smoke import (G, GEO, NS, SEAT, pack, preflight, seat_input, spawn_command)

F=Path(os.environ['ORIGINS_WHITEOUT_SMOKE_FIXTURES'])
CACHE=Path(os.environ['ORIGINS_WHITEOUT_SMOKE_CACHE'])
STAGED=F/'nine-fields-fabric/staged-dry'
SEAT_FILE=F/'articuno-guardian-seats/Whiteout-Guardian-Seat-OFF-v2.json'

class WhiteoutSpawnSmoke(unittest.TestCase):
    def test_exact_final_world_and_roost_off_proposal(self):
        stage,seat,payload,r=preflight(STAGED,CACHE,SEAT_FILE)
        self.assertEqual(r['seat'],SEAT)
        self.assertEqual(r['guardian'],G)
        self.assertEqual(r['finalGeometry'],GEO)
        self.assertEqual(r['localBlocks'],64)
        self.assertEqual(r['checkedHistoricalBlocks'],1018)
        self.assertEqual(r['canonicalPacks'],18)
        for n in ('started','eulaAccepted','occupancyVerified','reward','battle','specimenIsApproved','alphaMechanicProven'):
            self.assertFalse(r[n])
        self.assertEqual(payload,pack(seat))
        self.assertFalse((STAGED/'eula.txt').exists())
        self.assertFalse((STAGED/'logs').exists())
    def test_macro_allowed_hardcoded_species_only_without_hooks_or_awards(self):
        with ZipFile(io.BytesIO(pack(seat_input(SEAT_FILE)))) as z:
            macro=f'data/{NS}/function/native_spawn.mcfunction'
            self.assertEqual(set(z.namelist()),{'pack.mcmeta',macro})
            body=z.read(macro).decode()
            self.assertEqual(body.count('spawnpokemon '),1)
            self.assertIn('run spawnpokemon sneasel level=10 uncatchable',body)
            self.assertIn('if loaded -611 162 -2253',body)
            self.assertIn('unless entity @a',body)
            self.assertIn('if score #room_whiteout ocs_ctl matches 0',body)
            self.assertIn('consent:"$(exact_species)"',body)
            self.assertIn('nbt={Pos:[-610.5d, 162.0d, -2252.5d]}',body)
            for n in ('give ','loot give','xp add','teleport','battle ','kill ','fill ','setblock ','advancement grant','tag @'):
                self.assertNotIn(n,body)
            self.assertIn('exact_species:"sneasel"',spawn_command())
            self.assertIn('exact_species:"poliwag"',spawn_command(negative=True))
    def test_wrong_receipt_room_or_staged_scope_fails(self):
        with self.assertRaises(ValueError): preflight(STAGED,CACHE,F/'articuno-guardian-seats/Iceglass-Guardian-Seat-OFF.json')
        with self.assertRaises((OSError,ValueError)): preflight(F/'six-fields-fabric/staged-dry',CACHE,SEAT_FILE)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'altered.json'
            doc=json.loads(SEAT_FILE.read_bytes());doc['guardian'][0]+=1
            p.write_text(json.dumps(doc))
            with self.assertRaises(ValueError):preflight(STAGED,CACHE,p)

    def test_ownership_witness_requires_exact_native_uuid_not_a_chat_sender(self):
        from whiteout_guardian_spawn_smoke import confirm_unowned
        exact='[I; 847437967, -111785623, -1474674826, 1220191647]'
        expected='Sneasel has the following entity data: '+exact
        class Console:
            def send(self,cmd):
                self.cmd=cmd
            def wait(self,accept,label):
                assert not accept('[Server] ORIGINS_PREFLIGHT_013')
                assert not accept('[Sneasel] ORIGINS_PREFLIGHT_013')
                assert not accept('Sneasel has the following entity data: [I; 1, 1, 1, 1]')
                assert accept(expected)
        c=Console()
        confirm_unowned(c,'type=cobblemon:pokemon,nbt={UUID:'+exact+'}',exact)
        for key in ('PokemonOwnerId','Pokemon.PokemonOriginalTrainer','BattleId','"PLAYER"','"NPC"'):
            self.assertIn(key,c.cmd)
        self.assertTrue(c.cmd.endswith('run data get entity @s UUID'))
