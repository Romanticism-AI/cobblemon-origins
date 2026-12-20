from hashlib import sha256
from math import floor
from os import environ
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ashford_haul_journal import BASE,REVIEW,APRON_FACE,APRON_STANDS,NS,STATIONS,apron_proof,build,inspect,manifests,read


class HaulJournal(unittest.TestCase):
    def test_foreign_bundle_cannot_build_a_pack(self):
        with TemporaryDirectory() as tmp:
            src=Path(tmp)/'source.zip'
            out=Path(tmp)/'off.zip'
            src.write_bytes(b'not authorized geometry')
            with self.assertRaisesRegex(ValueError,'Unreviewed'):
                build(src,out)
            self.assertFalse(out.exists())


@unittest.skipUnless(environ.get('ORIGINS_GEOMETRY'), 'exact geometry bundle not supplied')
class ExactHaulJournal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=Path(environ['ORIGINS_GEOMETRY'])
        cls.blocks,_=read(cls.bundle)
        cls.files,cls.proof=manifests(cls.bundle)

    def test_old_route_kept_and_optional_shelf_reads_required(self):
        p=self.proof
        self.assertEqual(list(p['reciprocalDrySteps'].values()),[38,96,54,455])
        self.assertEqual(p['protectedCanonicalStances'],820)
        self.assertFalse(p['geometryWrites'])
        self.assertFalse(p['gatesDungeon'])
        self.assertFalse(p['grantsXP'])
        self.assertFalse(p['activeByDefault'])

    def test_wrong_surface_or_occlusion_refused(self):
        p,t,_=STATIONS['lower']
        eye=(p[0]+.5,p[1]+1.62,p[2]+.5)
        blocked=tuple(floor(a+(b+.5-a)*.5) for a,b in zip(eye,t))
        self.assertNotIn(blocked,self.blocks)
        for altered in (self.blocks|{blocked:'blackstone'},self.blocks|{t:'tuff'}):
            with self.assertRaisesRegex(ValueError,'first-visible'):
                inspect(altered)

    def test_lease_invalidates_before_actions_and_never_rewires_progress(self):
        def fn(path):
            return self.files[f'data/{NS}/function/{path}.mcfunction'].decode()
        self.assertIn('operator/disarm',fn('load'))
        self.assertIn('matches 1',fn('operator/arm'))
        self.assertIn('owzp_class=1..6',fn('tick'))
        self.assertIn('nbt=!{Health:0.0f}',fn('tick'))
        self.assertLess(fn('tick').index('expire'),fn('tick').index('actor'))
        for token in ('oahj_leaves','oahj_deaths','minecraft:overworld','oahj_ttl 1',
                      'oahj_ttl matches 0'):
            self.assertIn(token,fn('expire'))
        self.assertIn('scoreboard players remove @s oahj_ttl 1',fn('expire'))
        self.assertIn('oahj_stage matches 1',fn('read'))
        self.assertIn('oahj_stage matches 2',fn('read'))
        finish=fn('finish')
        self.assertLess(finish.index('oahj_stage matches 3'),finish.index('oahj_done 1'))
        self.assertLess(finish.index('OnGround:1b'),finish.index('oahj_done 1'))
        self.assertNotIn('oahj_done',fn('invalidate'))
        for code in self.files.values():
            if code.endswith(b'\n'):
                for denied in ('setblock ', 'forceload ', 'give @s', 'experience add', 'xp add',
                               'scoreboard players set @s owzp_', 'set @s owca_'):
                    self.assertNotIn(denied.encode(),code)

    def test_optional_apron_notice_keeps_old_archive_and_native_seat_proof(self):
        with TemporaryDirectory() as tmp:
            original=Path(tmp)/'original.zip'
            build(self.bundle,original)
            # Archive provenance is embedded in the manifest: raw geometry and
            # the exact review save differ only in that source identity.
            unchanged={
                BASE:'0685bfb9634d38eab60d87eca3c09810fbffa5af3cfd19e06b82bbe93c290533',
                REVIEW:'08b859ee5800c3674394fff8ed7bd86c9e4966d0cf6e0543196fe06dba3cba48',
            }
            self.assertEqual(sha256(original.read_bytes()).hexdigest(),unchanged[self.proof['sourceSHA256']])
        files,p=manifests(self.bundle,apron_wayfinding=True)
        cue=p['outdoorApronCue']
        self.assertFalse(cue['drawsWorldGeometry'])
        self.assertFalse(cue['scheduledEntityPlacement'])
        self.assertEqual(cue['existingCalciteFace'],APRON_FACE)
        self.assertEqual([s['feet'] for s in cue['standingEyes']],[q for q,m in APRON_STANDS])
        self.assertEqual(sum(s['westFaceSamples'] for s in cue['standingEyes']),45)
        actors=files[f'data/{NS}/function/actor.mcfunction'].decode()
        self.assertIn('if score @s oahj_stage matches 3 if score @s oahj_ttl matches 1.. unless score @s oahj_notice matches 1',actors)
        checks=files[f'data/{NS}/function/apron/notice.mcfunction'].decode()
        self.assertLess(checks.index('minecraft:calcite'),checks.index('apron/check/0'))
        for i in range(len(APRON_STANDS)):
            for kind,score in (('check','oahj_notice'),('file','oahj_done')):
                f=files[f'data/{NS}/function/apron/{kind}/{i}.mcfunction'].decode()
                self.assertLess(f.index('OnGround:1b'),f.index(score+' 1'))
                self.assertIn('minecraft:air',f)
        self.assertIn('reset @s oahj_notice',files[f'data/{NS}/function/invalidate.mcfunction'].decode())

    def test_apron_cue_rejects_missing_wrong_or_occluded_backing(self):
        for edited in (self.blocks|{APRON_FACE:'tuff'},self.blocks|{(-1787,91,1254):'stone'}):
            with self.assertRaisesRegex(ValueError,'west face'):
                apron_proof(edited)

    def test_identical_archives_and_no_hooks_outside_own_entry(self):
        with TemporaryDirectory() as tmp:
            first=Path(tmp)/'a.zip';second=Path(tmp)/'b.zip'
            build(self.bundle,first);build(self.bundle,second)
            self.assertEqual(sha256(first.read_bytes()).hexdigest(),sha256(second.read_bytes()).hexdigest())
        self.assertEqual({p for p in self.files if p.startswith('data/minecraft/')},
                         {'data/minecraft/tags/function/load.json','data/minecraft/tags/function/tick.json'})


if __name__=='__main__':
    unittest.main()
