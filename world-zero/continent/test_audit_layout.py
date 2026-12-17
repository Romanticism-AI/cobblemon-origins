from copy import deepcopy
import unittest
from audit_layout import SCHEMA, audit, measure_mask, touches


def chunk(x,z,bits):
    return {'cx':x,'cz':z,'rows':[bits]*16}


def fixture():
    nodes=[];edges=[];realms={}
    for realm,cx in [('Articuno',-4),('Zapdos',-1),('Moltres',2)]:
        prefix=realm.lower()
        name=lambda k:f'{prefix}_{k}'
        for i,role in enumerate(('sanctuary','dungeon','dungeon','dungeon')):
            nodes.append({'id':name(i),'realm':realm,'kind':role,'xz':[16*cx,4*i]})
            if i:edges.append({'a':name(i-1),'b':name(i),'steps':5})
        realms[realm]={'chunks':[chunk(cx,0,'0fff')],'start':name(0),
                      'milestones':{'3':name(1),'6':name(2),'10':name(3)}}
        edges.append({'a':name(0),'b':'crossroads','steps':max(5,abs(cx*16)+16)})
    nodes.append({'id':'crossroads','realm':'Neutral','kind':'junction','xz':[0,16]})
    return {'schema':SCHEMA,'status':'trial','realms':realms,'neutral':{'chunks':[chunk(0,1,'00ff')]},
            'route_graph':{'nodes':nodes,'edges':edges}}


class ContinentalAudit(unittest.TestCase):
    def test_per_realm_area_route_and_scope(self):
        m=audit(fixture())
        self.assertEqual(m['owned_area_ratio'],1)
        self.assertEqual(m['territory']['Articuno']['cells'],12*16)
        self.assertEqual(m['territory']['Articuno']['bounds'],[-64,0,-53,15])
        self.assertEqual(m['route']['Moltres']['modeled_shortest_steps'],{3:5.,6:10.,10:15.})
        self.assertEqual(m['generated_blocks'],0)
        self.assertEqual(m['runtime_realms_enabled'],[])
        self.assertFalse(m['player_route_verified'])
        self.assertTrue(any('3,000' in text for text in m['design_warnings']))

    def test_touch_checks_edges_not_chunks_or_single_corners(self):
        county,m=measure_mask([chunk(-2,0,'8000'),chunk(-1,0,'0001')])
        self.assertTrue(touches(county[-2,0],county[-1,0],1,0))
        self.assertEqual(m['shared_chunk_edge_components'],1)
        _,m=measure_mask([chunk(-2,0,'0001'),chunk(-1,0,'0001')])
        self.assertEqual(m['shared_chunk_edge_components'],2)

    def test_runtime_overlap_disconnected_and_teleport_reject(self):
        for kind in ('active','overlap','detached','teleport','same_dungeon'):
            with self.subTest(kind=kind):
                f=deepcopy(fixture())
                if kind=='active':f['status']='live'
                if kind=='overlap':f['realms']['Moltres']['chunks']=f['realms']['Articuno']['chunks']
                if kind=='detached':f['route_graph']['edges']=[e for e in f['route_graph']['edges'] if e['a']!='moltres_0' or e['b']!='crossroads']
                if kind=='teleport':f['route_graph']['edges'][0]['steps']=1
                if kind=='same_dungeon':f['realms']['Zapdos']['milestones']['6']='zapdos_1'
                with self.assertRaises(ValueError):audit(f)


if __name__=='__main__':unittest.main()
