"""Exact full regional peer graph; unrelated code and all native command bytes stay put."""
import json
import os
from pathlib import Path
import unittest

import compose_regional_alchemist as m


ENV=('OLD','CURRENT','SALVE','CHALK','SOOTCAP','FIELD')
@unittest.skipUnless(all(os.getenv('ORIGINS_REGIONAL_'+n) for n in ENV),'exact archived reviewed packs required')
class Full(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args=tuple(Path(os.environ['ORIGINS_REGIONAL_'+n]).read_bytes() for n in ENV)
        cls.base=m.read(cls.args[1],m.CURRENT)
        cls.result=m.build(*cls.args)
        cls.files=m.read(cls.result,m.c.sha(cls.result))
        cls.added={k:cls.files[m.c.REVIEW+n] for k,n in m.NAMES.items()}
        cls.bm=m.c.manifest(cls.base)

    def test_all_23_core_exact_and_only_five_metadata_members_differ_in_four_addons(self):
        self.assertEqual(m.c.sha(self.result),'40ef940ff9c0becfef0f3d19781554313cb164f3d85ef547e94becae3d20c459')
        self.assertEqual(self.result,m.build(*self.args))
        self.assertEqual(m.verify_peer_graph(self.result,self.added,self.bm)['packCount'],27)
        self.assertTrue(all(self.files[m.c.REVIEW+key]==self.base[m.c.REVIEW+key] for key in self.bm))
        for key,i,patch in (('salve',2,{m.SALVE_INFO,m.SALVE_Q2}),('chalk',3,{m.CHALK_INFO}),
                            ('sootcap',4,{m.SOOT_INFO}),('field',5,{m.FIELD_INFO})):
            prior=m.read(self.args[i],m.c.sha(self.args[i]))
            added=m.read(self.added[key],m.c.sha(self.added[key]))
            self.assertEqual(set(prior),set(added))
            self.assertEqual({key for key in prior if prior[key]!=added[key]},patch)

    def test_recomputed_outer_metadata_cannot_mask_stale_nested_peer(self):
        for key,member,path,bad in (
          ('salve',m.SALVE_Q2,('integratedPeerSha256',),m.OLD),
          ('salve',m.SALVE_INFO,('workshopSha256',),m.SALVE),
          ('sootcap',m.SOOT_INFO,('sources','workshop'),m.SALVE),
          ('chalk',m.CHALK_INFO,('sootcapPeerSha256',),m.SOOT),
          ('chalk',m.CHALK_INFO,('economyPeerSha256',),m.OLD),
          ('field',m.FIELD_INFO,('workshopPeerSha256',),m.FIELD)):
            a=dict(self.added); f=dict(self.files)
            rows=m.read(a[key],m.c.sha(a[key]));j=json.loads(rows[member]);v=j
            for k in path[:-1]:v=v[k]
            v[path[-1]]=bad
            rows[member]=m.js(j);a[key]=m.bundle(rows);f[m.c.REVIEW+m.NAMES[key]]=a[key]
            j=json.loads(f['Compatibility-Proof.json']);j['members']=m.c.manifest(f);f['Compatibility-Proof.json']=m.js(j)
            with self.assertRaisesRegex(ValueError,'peers do not resolve'):
                m.verify_peer_graph(m.bundle(f),a,self.bm)

    def test_namespace_and_hook_regressions_and_unverified_inputs_refused(self):
        old=m.read(self.added['field'],m.c.sha(self.added['field']))
        path='data/origins_rushwater_field_poultice/function/load.mcfunction'
        fake=dict(old);fake[path]+=b'scoreboard objectives add owcpx_art_xp dummy\n'
        with self.assertRaisesRegex(ValueError,'namespace collision'):
            m.verify_no_conflicts(self.base,{'field':m.bundle(fake)})
        fake=dict(old);fake[m.FIELDS[0]]=b'{"replace":true,"values":[]}'
        with self.assertRaisesRegex(ValueError,'replaced shared hook'):
            m.verify_no_conflicts(self.base,{'field':m.bundle(fake)})
        for i in range(len(self.args)):
            b=list(self.args);b[i]+=b' '
            with self.assertRaises(ValueError):m.build(*b)


if __name__=='__main__':unittest.main()
