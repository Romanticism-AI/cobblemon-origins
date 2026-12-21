import unittest
import os
from pathlib import Path

from regional_cook_conservation_model import *

class Conservation(unittest.TestCase):
    def complete(self,sim,realm,site,p,start):
        rule=RULES[realm];self.assertEqual(sim.hit(realm,site,p,start),'claim')
        t=start+rule.window[0]
        if realm==3:
            self.assertEqual(sim.hit(realm,site,p,t),'intermediate');t+=rule.window[0]
        self.assertEqual(sim.hit(realm,site,p,t),len(rule.xp));return t
    def test_reciprocal_old_new_claim_and_shared_pool(self):
        for realm,rule in RULES.items():
            sim=Simulation();a,b=Player(1),Player(2);old,new=rule.pools[:2]
            self.assertEqual(sim.hit(realm,old,a,100),'claim')
            self.assertIsNone(sim.hit(realm,new,a,101))
            self.assertEqual(sim.hit(realm,new,b,102),'claim')
            t=110
            if realm==3:
                self.assertEqual(sim.hit(realm,old,a,t),'intermediate')
                self.assertEqual(sim.hit(realm,new,b,t),'intermediate');t+=8
            self.assertEqual(sim.hit(realm,old,a,t),len(rule.xp))
            self.assertEqual(sim.hit(realm,new,b,t+1),len(rule.xp))
            self.assertIsNone(sim.hit(realm,old,b,t+2)) # same shared node on cooldown
            self.assertEqual(sum(a.raw.values()),1);self.assertEqual(sum(b.raw.values()),1)
            sim.advance(t+rule.cooldown+1)
            self.assertEqual(sim.hit(realm,new,a,sim.now),'claim')
            self.assertIsNone(sim.hit(realm,old,a,sim.now)) # reciprocal new→original fence
    def test_full_inventory_leave_reload_and_attack_replay(self):
        for realm,rule in RULES.items():
            sim=Simulation();a=Player(7);site=rule.pools[1]
            self.assertIsNone(sim.hit(realm,site,a,5,event_tick=3))
            self.assertIsNone(sim.hit(realm,site,a,6,marker_count=2))
            self.assertEqual(sim.hit(realm,site,a,10),'claim')
            a.leave+=1 # next current event starts new lease, no carried partial
            self.assertEqual(sim.hit(realm,site,a,20),'claim')
            t=20+rule.window[0]
            if realm==3:self.assertEqual(sim.hit(realm,site,a,t),'intermediate');t+=rule.window[0]
            self.assertIsNone(sim.hit(realm,site,a,t,full=True))
            self.assertEqual(sim.pools[realm][site].ready,0);self.assertEqual(a.raw,{})
            self.assertIsNotNone(sim.hit(realm,site,a,t+1))
            ready=sim.pools[realm][site].ready
            sim.reload();self.assertEqual(sim.pools[realm][site].ready,ready)
            self.assertIsNone(sim.hit(realm,site,a,ready-1))
            self.assertEqual(sim.hit(realm,site,a,ready),'claim')
    def test_successful_paid_recipes_only_xp_and_no_raw_creation(self):
        for realm,rule in RULES.items():
            sim=Simulation();p=Player(1);tick=100
            for cycle in range(rule.cost*2):
                k=rule.pools[cycle%len(rule.pools)]
                tick=self.complete(sim,realm,k,p,tick)+rule.cooldown
            q=len(rule.xp);key=realm,q
            self.assertEqual(p.raw[key],rule.cost*2);self.assertEqual(p.xp,0)
            self.assertEqual(sim.cook(realm,q,p,full=True),0)
            self.assertEqual(sim.cook(realm,q,p,fresh=False),0)
            self.assertEqual(p.raw[key],rule.cost*2)
            self.assertEqual(sim.cook(realm,q,p),rule.xp[q-1]+rule.bonus)
            self.assertEqual(sim.cook(realm,q,p),rule.xp[q-1])
            self.assertEqual(sim.cook(realm,q,p),0);self.assertEqual(p.raw[key],0);self.assertEqual(p.prepared[key],2)
            self.assertEqual(p.practice[realm],2)
    def test_global_cook_cap_and_first_paid_bonus_only_once(self):
        sim=Simulation();p=Player(9);t=100
        for _ in range(4):
            t=self.complete(sim,2,RULES[2].pools[0],p,t)+RULES[2].cooldown
        self.assertEqual(p.xp,0)
        p.xp=570 # existing native account XP, not from collection
        self.assertEqual(sim.cook(2,2,p),6);self.assertEqual(p.xp,576)
        self.assertEqual(sim.cook(2,2,p),0);self.assertEqual(p.raw[2,2],0)
        self.assertEqual(p.practice[2],2)
        self.assertEqual(p.first,{2})

    def test_per_site_cooldown_conservation_under_competition(self):
        for realm,rule in RULES.items():
            sim=Simulation();ps=[Player(i) for i in range(1,4)];tick=100
            for cycle in range(3):
                for i,site in enumerate(rule.pools):
                    tick=self.complete(sim,realm,site,ps[i%len(ps)],tick)+1
                tick+=rule.cooldown
            for node in sim.pools[realm].values():
                self.assertEqual(len(node.successes),3)
                self.assertTrue(all(b[0]-a[0]>=rule.cooldown for a,b in zip(node.successes,node.successes[1:])))
            self.assertEqual(sum(sum(p.raw.values()) for p in ps),len(rule.pools)*3)

@unittest.skipUnless(os.getenv('ORIGINS_COOK_LINKED_REVIEW') and os.getenv('ORIGINS_COOK_ORIGINALS'),'exact recovered linked peers required')
class Exact(unittest.TestCase):
    def test_real_linked_peer_payout_and_xp(self):
        raw=Path(os.environ['ORIGINS_COOK_LINKED_REVIEW']).read_bytes()
        d=Path(os.environ['ORIGINS_COOK_ORIGINALS'])
        report=audit_linked(raw,{r:(d/f'original-{r}.zip').read_bytes() for r in RULES})
        self.assertEqual(report['2']['xpByGrade'],(6,8));self.assertEqual(report['3']['xpByGrade'],(8,10,12))
        # Simulate an entire paid order across the *actually audited* pool roster and grade formula.
        for realm,rule in RULES.items():
            sim=Simulation();p=Player(77);sites=report[str(realm)]['pools'];tick=100
            for i in range(rule.cost):
                site=sites[i%len(sites)];self.assertEqual(sim.hit(realm,site,p,tick),'claim')
                t=tick+rule.window[0]
                if realm==3:self.assertEqual(sim.hit(realm,site,p,t),'intermediate');t+=rule.window[0]
                self.assertEqual(sim.hit(realm,site,p,t),len(rule.xp));tick=t+1
            self.assertEqual(p.raw[realm,len(rule.xp)],rule.cost)
            self.assertEqual(sim.cook(realm,len(rule.xp),p),rule.xp[-1]+rule.bonus)
            self.assertEqual(p.raw[realm,len(rule.xp)],0);self.assertEqual(p.prepared[realm,len(rule.xp)],1)

if __name__=='__main__':unittest.main()
