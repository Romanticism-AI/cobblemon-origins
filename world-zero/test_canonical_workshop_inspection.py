"""Compile the same three workshop menus as the private pack entry point."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest

from canonical_arrival import REALMS
import canonical_workshops as workshop


def fixture_courts():
    return {
        realm: {
            'code': row[0],
            'anchor': row[4],
            'pad': [(row[4][0], row[4][1]-1, row[4][2], 'stone')],
            'source_sha256': '0'*64,
        }
        for realm,row in REALMS.items()
    }


class WorkshopInspection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.courts=fixture_courts()
        cls.data=json.loads(workshop.recipes.BASE.read_text())
        cls.old=workshop.build(cls.data,cls.courts,moltres_reserve=True)
        cls.new=workshop.build(cls.data,cls.courts,moltres_reserve=True,craft_inspection=True)

    def test_off_default_and_no_input_or_paid_path_changes(self):
        for key,old in self.old.items():
            if not key.startswith(('menu/','player/')):
                self.assertEqual(self.new[key],old,key)
        for sha,reserve in (
            ('8591e3c4bd3e083fc2bcf4ecac76985b61622d73f27701f4e5b8ca865a7a7a03',False),
            ('e2fe5359b43ce6dd19058fb78cf6a271ccb5d3c8ac8eabae01a7598af5cee963',True),
        ):
            with TemporaryDirectory() as temp:
                path=Path(temp)/'workshop.zip'
                files=workshop.build(self.data,self.courts,moltres_reserve=reserve)
                workshop.write(path,self.courts,files)
                self.assertEqual(sha256(path.read_bytes()).hexdigest(),sha)

    def test_every_preview_has_exact_paid_guards_and_single_confirm_click(self):
        count=0
        for rec in self.data['recipes']:
            if rec.get('dormant_source'):
                continue
            for q in (1,2,3):
                path=f"{rec['id']}/{q}"
                draft=self.new[f'craft/check/{path}'].splitlines()
                paid=self.new[f'craft/{path}'].splitlines()
                give=next(i for i,s in enumerate(paid) if ' run give @s ' in s)
                self.assertEqual(draft[:-1],paid[:give],path)
                self.assertEqual([m for line in draft if (m:=re.search(r'\bclear @s .+ (\d+)$',line))
                                  and m.group(1)!='0'],[])
                self.assertNotRegex('\n'.join(draft),r'\brun give\b|item modify|players add')
                self.assertEqual(sum('clickEvent' in s for s in draft),1)
                confirm=json.loads(draft[-1].removeprefix('tellraw @s '))
                self.assertEqual(confirm[1]['text'],'[Craft one]')
                self.assertEqual(confirm[1]['clickEvent']['value'],f"/trigger owrp_input set {rec['code']+q}")
                self.assertIn('Nothing spent.',confirm[0]['text'])
                count+=1
        self.assertEqual(count,15)

    def test_exact_entry_clicks_and_dormant_source_exclusion(self):
        for realm,info in self.courts.items():
            menu=self.new['menu/'+realm]
            dispatch=self.new['player/'+realm].splitlines()
            self.assertNotRegex(menu,r'"text": "\[Q[123]\] ')
            self.assertIn('request/fresh',dispatch[0])
            self.assertEqual(dispatch[-2],'scoreboard players set @s owrp_input 0')
            old_route=self.old['player/'+realm].splitlines()
            old_codes={int(m.group(1)) for line in old_route if (m:=re.search(r'owrp_input matches (\d+) run ',line))}
            all_codes=[]
            for line in dispatch:
                if ':craft/check/' not in line:
                    continue
                x,y,z=info['anchor']
                self.assertIn(f'@s[x={x+.5},y={y},z={z+.5},distance=..3]',line)
                check=int(re.search(r'owrp_input matches (\d+)',line).group(1))
                all_codes.append(check)
                self.assertIn(f'/trigger owrp_input set {check}"',menu)
                self.assertNotIn(check,old_codes)
                self.assertIn(check-workshop.CHECK_OFFSET,old_codes)
            self.assertEqual(len(all_codes),len(set(all_codes)))
            self.assertNotRegex(menu,r'Meltwater Cake|Frostpine Binding')
        previews=[k for k in self.new if k.startswith('craft/check/')]
        self.assertFalse(any('meltwater_cake' in k or 'frostpine_binding' in k for k in previews))

    def test_preview_carries_the_existing_craft_reserves_and_fails_closed_on_mutation(self):
        for q in (1,2,3):
            self.assertIn('safety/stormfern_reserve',self.new[f'craft/check/reedlock_poultice/{q}'])
            self.assertIn('safety/moltres_reserve',self.new[f'craft/check/blackglass_rivet/{q}'])
        for command in ('clear @s minecraft:string 1','function example:unverified','scoreboard players add @s owrp_1_art 1'):
            unsafe=deepcopy(self.old)
            unsafe['craft/frostiron_brace/1']=command+'\n'+unsafe['craft/frostiron_brace/1']
            with self.assertRaisesRegex(ValueError,'Unsafe workshop inspection prefix'):
                workshop.add_craft_inspection(self.data,self.courts,unsafe)


if __name__=='__main__':
    unittest.main()
