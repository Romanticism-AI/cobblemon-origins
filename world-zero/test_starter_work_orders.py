from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json
import sys
import unittest

from realm_harvest import build as harvest
from starter_work_orders import SCOPE, build

PACK=Path(sys.argv.pop(1)) if len(sys.argv)>1 else None


class ReferenceOrders:
    # Pure accounting projection of the generated per-player/per-realm scores,
    # not a claim of native two-client gameplay.
    def __init__(self):
        self.phase={};self.stock=Counter();self.wear={};self.completed=set()
    def apply(self,p,current,order,event):
        k=(p,order)
        if current!=order:return False
        phase=self.phase.get(k,0)
        if event=='start' and phase==0 and self.stock[k]>0:
            self.phase[k]=1;return True
        if event=='way' and phase==1:
            self.phase[k]=2;return True
        if event=='end' and phase==2 and self.stock[k]>0 and self.wear.get(k,12)<12:
            self.stock[k]-=1;self.wear[k]=min(12,self.wear[k]+SCOPE[order][-1]);self.phase[k]=0
            self.completed.add(k);return True
        return False


class StarterWorks(unittest.TestCase):
    def test_inactive_by_default(self):
        f=build()
        self.assertEqual(set(f),{'load','tick'})
        self.assertEqual(f['tick'],'return 0\n')
        for realm in SCOPE:
            self.assertIn(f'add #{realm} owsr_gate 0',f['load'])

    def test_no_free_goods_or_cross_realm_progress(self):
        f=build({k:{'points':[(i*64,70,1),(i*64,70,25),(i*64,70,43)],
                    'labels':['test-home','test-way','test-end']}
                 for i,k in enumerate(SCOPE)})
        self.assertNotRegex('\n'.join(f.values()),r'\b(?:tp|give|summon|loot|experience)\b')
        for realm,(r,_,_,_,_,cargo,tool,wear,repair) in SCOPE.items():
            player=f['player/'+realm];finish=f['finish/'+realm]
            self.assertIn(f'owz_realm={r}',f['tick'])
            self.assertIn(f'owsr_s{r} matches 1',player)
            self.assertIn('if entity @s[x=',player)
            self.assertIn(f'score @s owsr_s{r} matches 2',finish)
            self.assertIn(f'weapon.mainhand minecraft:{tool}',finish)
            self.assertLess(finish.index(f'owsr_s{r} matches 2'),
                            finish.index(f'clear @s minecraft:{cargo}'))
            self.assertIn(f'clear @s minecraft:{cargo} 1',finish)
            self.assertIn(f'owsr_done{r}',finish)
            self.assertIn(f'set @s owsr_s{r} 0',finish)
            self.assertNotIn('tag @s add',f['start/'+realm])

    def test_two_simultaneous_orders_and_realm_token_isolation(self):
        ledger=ReferenceOrders()
        a,b=('A','zapdos'),('B','zapdos')
        ledger.stock.update({a:1,b:1,('A','moltres'):1})
        ledger.wear.update({a:2,b:3,('A','moltres'):2})
        self.assertTrue(ledger.apply('A','zapdos','zapdos','start'))
        self.assertTrue(ledger.apply('B','zapdos','zapdos','start'))
        self.assertFalse(ledger.apply('A','moltres','zapdos','way'))
        self.assertFalse(ledger.apply('B','zapdos','zapdos','end'))
        self.assertTrue(ledger.apply('A','zapdos','zapdos','way'))
        self.assertTrue(ledger.apply('B','zapdos','zapdos','way'))
        self.assertTrue(ledger.apply('B','zapdos','zapdos','end'))
        self.assertFalse(ledger.apply('B','zapdos','zapdos','end'))
        self.assertEqual(ledger.phase[a],2)
        self.assertEqual(ledger.stock[a],1)
        self.assertTrue(ledger.apply('A','zapdos','zapdos','end'))
        self.assertEqual((ledger.wear[a],ledger.wear[b]),(10,11))
        self.assertEqual(ledger.stock[('A','moltres')],1)
        self.assertEqual(ledger.completed,{a,b})

    def test_shears_wear_off_while_orders_disabled(self):
        data=harvest([('zapdos',(1,70,1),[((20,70,1),(19,70,1))])])
        self.assertIn('if score #zapdos owsr_gate matches 1 run scoreboard players remove @s owrh_uses2 1',data['hit/zapdos'])
        self.assertNotIn('remove @s owrh_uses3 1',data['hit/zapdos'])

    @unittest.skipIf(PACK is None,'Private audited artifact not supplied')
    def test_physically_bound_artifact(self):
        with ZipFile(PACK) as z:
            sites=json.loads(z.read('origins-starter-work-sites.json'))
            self.assertEqual(set(sites),set(SCOPE))
            self.assertEqual(sites['zapdos']['labels'][1:],['Reedlock Causeway','Tollreed Exchange'])
            self.assertEqual(sites['moltres']['labels'][1:],['Ashford Rise','Blackglass Cut'])
            self.assertEqual(sites['articuno']['labels'][1:],['Shelterwood Pass','Frostpine Hollow'])
            for site in sites.values():
                self.assertEqual(len(site['sha256']),64)
                self.assertEqual(len(set(map(tuple,site['points']))),3)


if __name__=='__main__':unittest.main()
