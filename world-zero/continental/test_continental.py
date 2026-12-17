"""Measure the planning area, fair travel curves, and exact sparse mask encoding."""
from collections import deque
from pathlib import Path
import json
import unittest

import continental as c


def contact(a,b,dx,dz):
    if dx==1:return any((x&0x8000) and (y&1) for x,y in zip(a,b))
    if dx==-1:return any((x&1) and (y&0x8000) for x,y in zip(a,b))
    if dz==1:return a[-1]&b[0]
    return a[0]&b[-1]


class ContinentalChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads(c.PLAN.read_text())
        cls.rows,cls.overlap=c.ownership(cls.plan)
        cls.mask,cls.exact=c.masks(cls.rows)
        cls.meta=c.analyze(cls.plan,cls.rows,cls.exact)

    def test_masks_real_area_irregular_and_disjoint(self):
        masks=self.mask
        self.assertEqual(masks['chunk_size'],16)
        self.assertEqual(self.overlap,0)
        all_chunks={}
        for key,r in masks['realms'].items():
            n=0;p={}
            for chunk in r['chunks']:
                k=chunk['cx'],chunk['cz']
                self.assertNotIn(k,p)
                bits=[int(x,16) for x in chunk['rows']]
                self.assertEqual(len(bits),16)
                self.assertTrue(any(bits))
                self.assertNotIn(True,[bool(a&b) for a,b in zip(bits,all_chunks.get(k,[0]*16))])
                all_chunks[k]=[a|b for a,b in zip(bits,all_chunks.get(k,[0]*16))]
                p[k]=bits;n+=sum(b.bit_count() for b in bits)
            self.assertEqual(n,self.exact[key])
            xs=[x for x,z in p];zs=[z for x,z in p]
            self.assertLess(n/((max(xs)-min(xs)+1)*(max(zs)-min(zs)+1)*256),.8)
            self.assertTrue(any(x<0 or z<0 for x,z in p))
            seed=next(iter(p))
            seen={seed};q=deque([seed])
            while q:
                x,z=q.popleft()
                for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
                    v=x+dx,z+dz
                    if v not in p or v in seen or not contact(p[x,z],p[v],dx,dz):continue
                    seen.add(v);q.append(v)
            self.assertEqual(len(seen),len(p))
        m=[self.exact[k] for k in c.REALMS]
        self.assertGreaterEqual(min(m)/max(m),.90)

    def test_similar_scale_but_distinct_routes(self):
        caps=[];dry=[];connectors=[]
        for k in c.REALMS:
            r=self.meta['realms'][k]
            a=r['milestones']
            self.assertEqual([x['level'] for x in a],[1,3,6,10])
            times=[x['cumulative_walk_s'] for x in a]
            self.assertGreaterEqual(times[1],345)
            self.assertLessEqual(times[1],425)
            self.assertGreaterEqual(times[2],690)
            self.assertLessEqual(times[2],835)
            self.assertGreaterEqual(times[3],1100)
            self.assertLessEqual(times[3],1300)
            self.assertGreater(len(r['raster_material_samples']),2)
            for i,p in enumerate(r['required']):
                self.assertEqual((p['from_feet'],p['to_feet']),(a[i]['feet'],a[i+1]['feet']))
            self.assertEqual(r['optional'][0]['from_feet'],a[1]['feet'])
            self.assertEqual(r['optional'][0]['to_feet'],a[2]['feet'])
            self.assertLess(r['optional'][0]['modeled_walk_s'],r['required'][1]['modeled_walk_s'])
            link=r['neutral_connector']
            self.assertEqual(link['from_feet'],a[0]['feet'])
            self.assertEqual(link['to_feet'],self.meta['central']['candidate_meeting_hub'])
            connectors.append(link['modeled_walk_s'])
            caps.append(times[3]);dry.append(r['approximate_grade_screened_dry_columns'])
        self.assertGreater(min(caps)/max(caps),.90)
        self.assertGreater(min(dry)/max(dry),.85)
        self.assertGreater(min(connectors)/max(connectors),.77)
        self.assertEqual(self.meta['status'],'reserve_only_not_a_built_or_playable_continent')

    def test_routes_do_not_cross_other_kingdoms_at_fine_resolution(self):
        for k in c.REALMS:
            area=self.plan[k]
            for seq in area['legs']+[area['alt'],area['join']]:
                allowed={k,'central'} if seq is area['join'] else {k}
                self.assertTrue(all(c.realm_at(self.rows,x,z) in allowed for x,z,dist in c.sample(seq,res=1)))
        self.assertGreater(sum(len(p['crossings']) for p in self.meta['realms']['zapdos']['required']),0)
        self.assertEqual(c.realm_at(self.rows,-4_000,-4_000),None)


if __name__=='__main__':unittest.main(verbosity=2)
