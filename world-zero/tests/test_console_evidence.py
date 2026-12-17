"""Synthetic log records rather than private server logs."""
import gzip
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'platform'))
import console_evidence as ev

INFO='[01:00:00] [Server thread/INFO]: '
def log(*msg):
    return '\n'.join(INFO+x for x in msg)
START=('Starting minecraft server version 1.21.1','Starting Minecraft server on 127.0.0.1:25565',
       'Done (0.687s)! For help, type "help"')
PACK='There are 5 data pack(s) enabled: '+', '.join('[file/'+name+' (world)]' for name in sorted(ev.PACKS))
BUILD=('#build has 0 [owz_state]','#build has 1 [owz_state]')
PLACED=('#build has 2 [owz_state]','#probe_errors has 0 [owz_state]',
        'A force loaded chunk was found in minecraft:overworld at: [9, 7]',
        '[Not Secure] [Server] ORIGINS_QA_PAD_CHUNK_LOADED','[Not Secure] [Server] ORIGINS_QA_ARTICUNO_PAD_PASS')
SMOKE=('Swinub has the following entity data: {Species: "cobblemon:swinub", PokemonData: ["uncatchable"]}',
       "Added tag 'owzc.smoke_private' to Swinub",'[Not Secure] [Server] ORIGINS_QA_COBBLEMON_SELECTOR_PASS',
       'Killed Swinub','Unmarked chunk [25, 25] in minecraft:overworld for force loading')
STOP=('Stopping server','Saving players','Saving worlds','ThreadedAnvilChunkStorage: All dimensions are saved')
AUTH='[01:00:00] [Yggdrasil Key Fetcher/ERROR]: Failed to request yggdrasil public key'
def inp(txt):return ev.sha256(txt.encode()),txt

class ConsoleEvidenceTests(unittest.TestCase):
    def test_actual_style_full_evidence_and_auth_separation(self):
        out=ev.inspect(log(*START,PACK,*BUILD,*PLACED,*SMOKE,*STOP)+'\n'+AUTH)
        for k in ('server_done','all_required_packs_enabled','fresh_build_transition_observed',
                  'articuno_geometry_verified','articuno_anchor_chunk_observed','articuno_pad_probe_pass',
                  'clean_stop_logged','auth_services_key_fetch_failure_logged'):
            self.assertTrue(out[k],k)
        self.assertTrue(out['controlled_cobblemon_smoke']['passed'])
        self.assertFalse(out['session_login_failure_logged'])
        self.assertFalse(out['client_gameplay_verified'])

    def test_exact_server_messages_and_state_order(self):
        out=ev.inspect(log(*START,PACK,*BUILD,*PLACED,'#build has 3 [owz_state]',
                           '#stormlee has 1 [owzm_stage]','#emberwell has 2 [owzm_stage]'))
        self.assertFalse(out['articuno_geometry_verified'])
        self.assertFalse(out['districts']['stormlee']['geometry_verified'])
        self.assertTrue(out['districts']['emberwell']['geometry_verified'])
        self.assertFalse(out['districts']['emberwell']['realm_activation_verified'])
        self.assertFalse(ev.inspect(log(*START,PACK,PLACED[1],PLACED[0]))['articuno_geometry_verified'])

    def test_false_smoke_and_chat_does_not_count(self):
        for lines in (SMOKE[:-1],SMOKE[1:],(SMOKE[0].replace('PokemonData:','PokemonOwnerId: [I; 1,2,3,4], PokemonData:'),*SMOKE[1:])):
            self.assertFalse(ev.inspect(log(*START,*lines))['controlled_cobblemon_smoke']['passed'])
        fake=(*PLACED[:-1],'[Not Secure] <some-player> ORIGINS_QA_ARTICUNO_PAD_PASS')
        self.assertFalse(ev.inspect(log(*START,*fake))['articuno_pad_probe_pass'])

    def test_clean_restart_without_rebuild_required(self):
        first=inp(log(*START,PACK,*BUILD,*PLACED,'#stormlee has 2 [owzm_stage]',*STOP))
        next_args=(*START,PACK,*PLACED,'#stormlee has 2 [owzm_stage]')
        after=inp(log(*next_args))
        yes=ev.report([first,after])
        self.assertTrue(yes['articuno_restart_persistence_console_pass'])
        self.assertTrue(yes['district_restart_stage_persistence_console_pass']['stormlee'])
        self.assertFalse(yes['district_restart_stage_persistence_console_pass']['emberwell'])
        rebuilt=inp(log(*next_args,'Running function origins_zero:admin/build'))
        self.assertFalse(ev.report([first,rebuilt])['articuno_restart_persistence_console_pass'])
        incomplete=inp(log(*START,PACK,*BUILD,*PLACED))
        self.assertFalse(ev.report([incomplete,after])['articuno_restart_persistence_console_pass'])
        with self.assertRaises(ValueError):ev.report([first,first])

    def test_attestation_freshness_never_invented(self):
        first=inp(log(*START,PACK,*BUILD,*PLACED))
        self.assertIsNone(ev.report([first])['fresh_world_preboot_operator_attested'])
        record={'schema':ev.SCHEMA,'first_boot_log_sha256':first[0],'instance_created_for_test':True,
                'before_first_boot':dict(level_dat_absent=True,level_dat_old_absent=True,
                                         legacy_world_absent=True,eula_absent=True)}
        self.assertTrue(ev.report([first],record)['fresh_world_preboot_operator_attested'])
        record['first_boot_log_sha256']='other'
        with self.assertRaises(ValueError):ev.report([first],record)

    def test_gzip_and_multi_session_fail_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'prev.log.gz'
            txt=log(*START)
            with gzip.open(p,'wb') as f:f.write(txt.encode())
            self.assertEqual(ev.read_log(p),inp(txt))
        with self.assertRaises(ValueError):ev.inspect(log(*START,*START))

    def test_client_login_receipt_does_not_prove_gameplay(self):
        result=ev.inspect(log(*START,'fake-user logged in with entity id 4 at (0,0,0)','Failed to verify username!'))
        self.assertTrue(result['server_login_receipt_observed'])
        self.assertTrue(result['session_login_failure_logged'])
        self.assertFalse(result['auth_services_key_fetch_failure_logged'])
        self.assertFalse(result['client_gameplay_verified'])
        self.assertNotIn('fake-user',str(result))

if __name__=='__main__':unittest.main()
