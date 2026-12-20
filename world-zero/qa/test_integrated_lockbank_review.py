"""Source-level scoreboard replay; no fake native authority, inventory or geometry."""
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import unittest

import build_integrated_lockbank_review as v


class LeaseReplay:
    def __init__(self,issuer):
        self.f={k.removeprefix(v.P).removesuffix('.mcfunction'):raw.decode().splitlines()
                for k,raw in v.unpack(issuer).items() if k.startswith(v.P)}
        self.scores=defaultdict(int)
        self.outputs=[]
        self.available=True
        self.set('#lockbank',v.TALLY,1)
        self.run('init','node')

    def set(self,p,k,n):self.scores[p,k]=n
    def sc(self,p,k):return self.scores[p,k]
    def hit(self,p,n):
        self.set('#global','owxg_now',n)
        for line in self.f['node/zapdos'][:2]:
            self.cmd(line,'node')
        self.run('hit/zapdos',p)

    def cmd(self,line,actor,record=False):
        line=line.replace(v.LOCAL,'node')
        if line.startswith('execute as node run '):
            return self.cmd(line.removeprefix('execute as node run '),'node')
        if line.startswith('execute '):
            clauses,child=line[8:].split(' run ',1)
            parts=clauses.split()
            store=None
            while parts:
                if parts[0]=='store':
                    _,mode,score,p,k,*parts=parts
                    assert (mode,score)==('success','score')
                    store=actor if p=='@s' else p,k
                    continue
                check,kind,*parts=parts
                if kind=='function':
                    func,*parts=parts
                    assert func.endswith(':space')
                    yes=self.available
                else:
                    assert kind=='score',(line,parts)
                    a,k,op,*parts=parts
                    a=actor if a=='@s' else a
                    l=self.sc(a,k)
                    if op=='matches':
                        r,*parts=parts
                        if '..' in r:
                            lo,hi=r.split('..');yes=(not lo or l>=int(lo)) and (not hi or l<=int(hi))
                        else:yes=l==int(r)
                    else:
                        b,m,*parts=parts
                        r=self.sc(actor if b=='@s' else b,m)
                        yes={'=':l==r,'<=':l<=r}[op]
                if (check=='if')!=yes:return None
            result=self.cmd(child,actor,record=store is not None)
            if store is not None:
                self.set(*store,int(bool(result)))
                return None
            return result
        if line.startswith('scoreboard players '):
            mode,p,k,*args=line.split()[2:];p=actor if p=='@s' else p
            if mode=='set':self.set(p,k,int(args[0]))
            elif mode=='add':self.set(p,k,self.sc(p,k)+int(args[0]))
            elif mode=='operation':
                op,b,m=args
                r=self.sc(actor if b=='@s' else b,m)
                self.set(p,k,r if op=='=' else self.sc(p,k)-r)
            else:raise AssertionError(line)
            return None
        if line.startswith('function '):
            self.run(line.split(':',1)[1],actor)
        elif line.startswith('return run '):
            self.cmd(line.removeprefix('return run '),actor)
            return 0
        elif line=='return 0':
            return 0
        elif line.startswith('give @s '):
            if not self.available:return 0
            self.outputs.append((actor,line.removeprefix('give @s ')))
            return 1 if record else None
        elif not line.startswith('tellraw '):
            raise AssertionError(line)
        return None

    def run(self,path,actor):
        for ln in self.f[path]:
            n=self.cmd(ln,actor)
            if n is not None:return n
        return None


class Claim(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        archive=os.getenv('ORIGINS_LOCKBANK_CANDIDATE')
        v4=os.getenv('ORIGINS_EXACT_V4')
        if not archive or not v4:raise unittest.SkipTest('exact integrated proof inputs required')
        cls.now=v.unpack(Path(archive).read_bytes())
        cls.v4=v.unpack(Path(v4).read_bytes())
        cls.issuer=cls.now['REVIEW_ONLY/'+v.ISSUER]

    def test_actual_competing_actor_lease_and_cooldown(self):
        j=LeaseReplay(self.issuer)
        j.hit('alice',10)
        j.hit('bob',20)
        self.assertEqual((j.sc('node','owxg_hits'),j.sc('node','owxg_lock')),(1,110))
        j.hit('bob',109)
        self.assertEqual(j.sc('node','owxg_hits'),1)
        j.hit('bob',110)
        self.assertEqual((j.sc('node','owxg_hits'),j.sc('node','owxg_lock')),(1,210))
        j.hit('alice',117)
        j.hit('bob',125)
        j.hit('bob',141)
        self.assertEqual((j.sc('node','owxg_due'),j.sc('node','owxg_paid')),(791,1))
        self.assertEqual(len(j.outputs),1)
        self.assertEqual(j.outputs[0][0],'bob')
        self.assertIn('source:"lockbank_silt_clay",realm:2,tier:1,quality:1',j.outputs[0][1])
        j.hit('bob',790);j.hit('alice',790)
        self.assertEqual(len(j.outputs),1)
        self.assertEqual(j.sc('node','owxg_hits'),0)
        j.hit('alice',791)
        self.assertEqual((j.sc('node','owxg_hits'),j.sc('node','owxg_cycle')),(1,2))
        j.hit('alice',800);j.hit('alice',809)
        self.assertEqual(len(j.outputs),2)
        self.assertIn('quality:3',j.outputs[1][1])

    def test_actual_duplicate_marker_and_full_capacity_fail_closed(self):
        j=LeaseReplay(self.issuer)
        j.set('#lockbank',v.TALLY,2)
        for n in (1,10,19):j.hit('alice',n)
        self.assertEqual(j.sc('node','owxg_hits'),0)
        j.set('#lockbank',v.TALLY,1)
        j.hit('alice',20);j.hit('alice',35)
        j.available=False;j.hit('alice',50)
        self.assertEqual((j.sc('node','owxg_hits'),j.sc('node','owxg_due')),(2,0))
        self.assertEqual(j.outputs,[])
        j.available=True;j.hit('alice',65)
        self.assertEqual(len(j.outputs),1)

    def test_exact_cook_programs_unchanged_only_signed_peer_metadata_changes(self):
        old=v.unpack(self.v4['REVIEW_ONLY/'+v.COOK])
        new=v.unpack(self.now['REVIEW_ONLY/'+v.COOK])
        self.assertEqual(set(k for k in old if old[k]!=new[k]),{v.BLOCK,v.COOK_META})
        self.assertEqual(json.loads(new[v.COOK_META])['workshopPeer'],v.FOUNDATION)
        self.assertEqual(json.loads(new[v.BLOCK])['workshopCraftXpSha256'],v.FOUNDATION)

    def test_exact_training_predicate_matches_real_issuer_shape_not_other_grades(self):
        paid=v.unpack(self.now['REVIEW_ONLY/'+v.WORKSHOPS])
        meta=json.loads(paid['origins-zapdos-blacksmith-foundation.json'])
        order=paid[v.training.base.P+v.training.SOURCE+'.mcfunction'].decode()
        clay=meta['exactCosts'][0]
        self.assertIn('run clear @s '+clay+' 1',order)
        j=LeaseReplay(self.issuer)
        j.hit('alice',50);j.hit('alice',65);j.hit('alice',80)
        output=j.outputs[0][1]
        self.assertTrue(output.startswith('minecraft:clay_ball[custom_model_data=423250'))
        self.assertIn('origins_sparse:{source:"lockbank_silt_clay",realm:2,tier:1,quality:1}',output)
        self.assertIn('source:"lockbank_silt_clay",realm:2,tier:1,quality:1',clay)
        self.assertNotIn('quality:2',clay)

    def test_physical_path_is_not_authority(self):
        r=json.loads(self.now['Compatibility-Proof.json'])
        self.assertEqual((r['packCount'],r['unchangedMembers']),(20,17))
        self.assertEqual((r['dryEdgesWorkshopToClay'],r['dryEdgesReedglassToClay'],
                          r['dryEdgesSeamEntryToClay']),(1454,660,125))
        self.assertTrue(r['physicalAccessOnly'] and r['externalStageAndMiningAuthorityStillRequired'])
        f=v.unpack(self.issuer)
        tick=f[v.P+'tick.mcfunction'].decode();node=f[v.P+'node/zapdos.mcfunction'].decode()
        self.assertIn('#lockbank_seam owzs_stage matches 2',tick)
        self.assertIn('#zapdos owxg_gate matches 1',tick)
        self.assertIn('owzc_level=3..,owxg_rank=1..',node)
        self.assertIn('tag=owxg.qual2',node)
        self.assertIn('origins_sparse:{realm:2,tier:1,mining_tool:1b}',node)
        self.assertIn('OnGround:1b',node)
        self.assertNotIn('tag @s add',tick+node)
        self.assertFalse(any(re.search(r'\b(?:setblock|fill|forceload|loot|xp)\b',s.decode())
                           for k,s in f.items() if k.endswith('.mcfunction')))


if __name__=='__main__':
    unittest.main()
