"""Exact paid Articuno command sequencing, with a narrow emitted award interpreter."""
import os
from pathlib import Path
import re
import unittest

import stillwing_kit_artisan as m


class Award:
    def __init__(self,files):
        self.files=files
        self.score={('#armed','owcpx_gate'):1,('#articuno','owxw_gate'):1,('#articuno','owrp_gate'):1,
                    ('@s','owxw_r1'):4,('@s','owxk_paid'):2,('@s','owxk_slot'):1}
        self.ground=True
        self.dead=False
        self.court=True

    def predicate(self,cond):
        if cond.startswith('function '):
            assert cond=='function '+m.NS+':court'
            return self.court
        if cond.startswith('entity '):
            return {'entity @s[nbt={OnGround:1b,DeathTime:0s}]':self.ground,
                    'entity @s[nbt={Health:0.0f}]':self.dead}[cond]
        who,key,range_=re.fullmatch(r'score (\S+) (\S+) matches (\S+)',cond).groups()
        value=self.score.get((who,key))
        if value is None:return False
        if '..' not in range_:return value==int(range_)
        a,b=range_.split('..')
        return (not a or int(a)<=value) and (not b or value<=int(b))

    def line(self,row):
        if row.startswith('execute '):
            mode,cond,action=re.fullmatch(r'execute (if|unless) (.*) run (.*)',row).groups()
            if self.predicate(cond)==(mode=='if'):return self.line(action)
        elif row.startswith('scoreboard players '):
            _,_,verb,who,key,*rest=row.split()
            if verb=='reset':self.score.pop((who,key),None)
            elif verb=='set':self.score[who,key]=int(rest[0])
            elif verb=='add':self.score[who,key]=self.score.get((who,key),0)+int(rest[0])
            else:raise AssertionError(row)
        elif row=='return 0':return 0
        elif row=='return run function origins_professions:craft_profession/commit/art':
            # The exact pinned Workshop owns this shared cap and derivation.
            self.score['@s','owcpx_art_xp']=min(576,self.score['@s','owcpx_art_xp']+self.score['@s','owcpx_gain'])
            return 1
        else:raise AssertionError(row)

    def award(self,paid=False):
        if paid:self.score['@s',m.PULSE]=1
        for row in self.files[m.K+'artisan/award.mcfunction'].decode().splitlines():
            flag=self.line(row)
            if flag is not None:return flag
        raise AssertionError('award failed to return')


@unittest.skipUnless(os.getenv('ORIGINS_KIT_ARTISAN_PACKS'),'exact V7 required')
class Stillwing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(os.environ['ORIGINS_KIT_ARTISAN_PACKS'])
        cls.kit,cls.peer=((p/name).read_bytes() for name in (
            'ORIGINS-Canonical-Repair-Kit-OFF.zip','ORIGINS-Canonical-Workshops-OFF.zip'))
        cls.old=m.read(cls.kit,m.KIT)
        output=m.build(cls.kit,cls.peer)
        cls.new=m.read(output,m.sha256(output).hexdigest())

    def test_paid_not_provisionally_placed_checkpoint_and_no_alternative_arm(self):
        self.assertNotIn(m.K+'artisan/award.mcfunction',self.old)
        self.assertEqual({k for k in self.old if self.old[k]!=self.new[k]},
                         {m.K+'craft.mcfunction',m.K+'load.mcfunction',m.K+'menu.mcfunction'})
        old=self.old[m.K+'craft.mcfunction'].decode().splitlines()
        new=self.new[m.K+'craft.mcfunction'].decode().splitlines()
        self.assertEqual([row for row in new if m.PULSE not in row and ':artisan/award' not in row],old)
        idx=next(i for i,row in enumerate(new) if ':artisan/award' in row)
        self.assertEqual(new[idx-2], 'execute unless score @s owxk_paid matches 2 run return run function '+m.NS+':rollback')
        self.assertTrue(all(':artisan/award' not in v.decode() for k,v in self.new.items()
                            if k!=m.K+'craft.mcfunction'))
        self.assertIn(f'scoreboard players reset * {m.PULSE}'.encode(),self.new[m.K+'load.mcfunction'])

    def test_no_practice_before_paid_after_replay_or_outside_completed_service(self):
        x=Award(self.new)
        self.assertEqual(0,x.award())
        for key,value in ((('@s','owxk_paid'),1),(('@s','owxk_slot'),0),(('@s','owxw_r1'),3),
                          (('#armed','owcpx_gate'),0),(('#articuno','owxw_gate'),0),(('#articuno','owrp_gate'),0)):
            x=Award(self.new);x.score[key]=value
            self.assertEqual(0,x.award(True))
            self.assertNotIn(('@s',m.PULSE),x.score)
        for key,value in (('ground',False),('dead',True),('court',False)):
            x=Award(self.new);setattr(x,key,value)
            self.assertEqual(0,x.award(True))
        x=Award(self.new);self.assertEqual(1,x.award(True))
        self.assertEqual(12,x.score['@s','owcpx_art_xp'])
        self.assertEqual(0,x.award())
        self.assertEqual(1,x.award(True))
        self.assertEqual(18,x.score['@s','owcpx_art_xp'])
        x.score['@s','owcpx_art_xp']=574
        self.assertEqual(1,x.award(True))
        self.assertEqual(576,x.score['@s','owcpx_art_xp'])

    def test_pin_mutation_refuses_both_archives_and_recipe_identity_is_unchanged(self):
        for args in ((self.kit+b' ',self.peer),(self.kit,self.peer+b' ')):
            with self.assertRaises(ValueError):m.build(*args)
        before={k for k,v in self.old.items() if b'custom_model_data=423212' in v}
        self.assertEqual(before,{k for k,v in self.new.items() if b'custom_model_data=423212' in v})


if __name__=='__main__':unittest.main()
