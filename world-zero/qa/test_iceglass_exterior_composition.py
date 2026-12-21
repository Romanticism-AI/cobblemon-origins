"""Native Anvil fixture tests for Iceglass V4 merge guards.

These are synthetic byte-encoded chunks, not the actual campaign terrain.
The separately pinned Needlewind / Emberwell review archives are required
to reproduce the authored map.
"""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import compose_iceglass_exterior_review as m
from replay_iceglass_exterior_review import preflight,replay
from offline_anvil import chunk_nbt,SECTOR
from zapdos_ecological_surface import encode,rebuild_region


def packet(i,cells):
    cx,cz=-3*32+i%32,-4*32+i//32
    return encode(chunk_nbt(cx,cz,cells,persistent_spruce=True,wetland_plants=True))


def make_packets():
    before={};after={}
    column_number=0
    for num,i in enumerate(sorted(m.CHANGED)):
        count=79 if num<15 else 78
        coords=[(x,z) for z in range(16) for x in range(16)][:count]
        old={(x,64,z):'minecraft:stone' for x,z in coords}
        new=dict(old)
        for x,z in coords:
            height=20 if column_number<827 else 19
            for y in range(65,65+height):
                new[x,y,z]='minecraft:tuff'
            column_number+=1
        before[i]=packet(i,old);after[i]=packet(i,new)
    for i in m.NEEDLEWIND:
        before[i]=after[i]=packet(i,{(0,64,0):'minecraft:stone'})
    return before,after


class IceglassComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before,cls.after=make_packets()
        cls.original=rebuild_region(bytes(2*SECTOR),cls.before)
        cls.candidate=rebuild_region(cls.original,cls.after)

    def test_exact_native_additions_and_disjoint_ids(self):
        self.assertEqual(m.compare_regions(self.original,self.candidate),(20,30752,1575))
        self.assertTrue(all(m.records(self.original)[i]==m.records(self.candidate)[i] for i in m.NEEDLEWIND))

    def test_reject_changed_needlewind_even_if_native_packet_valid(self):
        bad=dict(self.after);i=next(iter(m.NEEDLEWIND))
        bad[i]=packet(i,{(0,64,0):'minecraft:stone',(0,65,0):'minecraft:tuff'})
        with self.assertRaisesRegex(ValueError,'Needlewind packet changed'):
            m.compare_regions(self.original,rebuild_region(self.candidate,bad))

    def test_reject_compensated_packet_substitution(self):
        bad=dict(self.after);i=next(iter(m.CHANGED));bad[i]=self.before[i]
        with self.assertRaisesRegex(ValueError,'packet IDs'):
            m.compare_regions(self.original,rebuild_region(self.candidate,bad))

    def test_reject_subtle_existing_material_change(self):
        bad=dict(self.after);i=sorted(m.CHANGED)[0]
        cx,cz=-3*32+i%32,-4*32+i//32
        cells=m.parse_chunk(m.payload(bad[i]),cx,cz,persistent_spruce=True,wetland_plants=True)
        cells[0,64,0]='minecraft:andesite'
        bad[i]=packet(i,cells)
        with self.assertRaisesRegex(ValueError,'old material'):
            m.compare_regions(self.original,rebuild_region(self.candidate,bad))

    def test_reject_single_missing_addition(self):
        bad=dict(self.after);i=sorted(m.CHANGED)[0]
        cx,cz=-3*32+i%32,-4*32+i//32
        cells=m.parse_chunk(m.payload(bad[i]),cx,cz,persistent_spruce=True,wetland_plants=True)
        del cells[0,65,0]
        bad[i]=packet(i,cells)
        with self.assertRaisesRegex(ValueError,'exact additive'):
            m.compare_regions(self.original,rebuild_region(self.candidate,bad))

    def test_reject_missing_chunk_or_timestamp_mutation(self):
        bad=dict(self.after);del bad[next(iter(m.CHANGED))]
        with self.assertRaisesRegex(ValueError,'old chunks'):
            m.compare_regions(self.original,rebuild_region(self.candidate,bad))
        tampered=bytearray(self.candidate);tampered[4096]=1
        with self.assertRaisesRegex(ValueError,'timestamp'):
            m.compare_regions(self.original,bytes(tampered))

    def test_replay_input_preflight_reports_all_missing_pins(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            inputs={k:folder/k for k in ('needlewind','ownership_mask','base','signed_routes','server_jar')}
            with self.assertRaisesRegex(ValueError,'Iceglass replay inputs') as fail:
                preflight(inputs)
            for key in inputs:self.assertIn(key+': missing',str(fail.exception))
            self.assertIn(m.BASE,str(fail.exception))
            with self.assertRaises(ValueError):replay(**inputs,out=folder/'review')
            self.assertFalse((folder/'review').exists())
            inputs['base'].write_bytes(b'wrong archive')
            with self.assertRaisesRegex(ValueError,'base: hash'):
                preflight(inputs)

    def test_composition_preserves_all_unrelated_native_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);base=folder/'base.zip';local=folder/'local.zip';out=folder/'output.zip'
            other='region/r.0.0.mca'
            # This valid native packet belongs to an entirely unrelated region.
            payload=encode(chunk_nbt(0,0,{(0,64,0):'minecraft:stone'}))
            preserved=rebuild_region(bytes(2*SECTOR),{0:payload})
            def write_bundle(path,data,total):
                rows={m.REGION:{'sha256':m.sha(data),'chunks':len(self.before),'dry_blocks':total},
                      other:{'sha256':m.sha(preserved),'chunks':1,'dry_blocks':1}}
                receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1',
                         'terrain_chunks':len(self.before)+1,'dry_blocks':total+1,'regions':rows}
                with ZipFile(path,'x') as z:
                    m.zip_item(z,m.REGION,data);m.zip_item(z,other,preserved)
                    m.zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
                    m.zip_item(z,'README.txt',b'Synthetic test fixture, not campaign terrain.')
            original_total=1575+len(m.NEEDLEWIND)
            write_bundle(base,self.original,original_total)
            write_bundle(local,self.candidate,original_total+30752)
            with patch.multiple(m,BASE=m.sha(base.read_bytes()),LOCAL=m.sha(local.read_bytes()),
                                PARENT_REGION=m.sha(self.original),LOCAL_REGION=m.sha(self.candidate)):
                data=m.compose(base,local,out)
                self.assertEqual((data['changedPackets'],data['newColumns'],data['newPackets']),(20,1575,0))
                self.assertFalse(data['runtimeVerified']);self.assertFalse(data['visualApproval'])
                with ZipFile(out) as z:
                    self.assertEqual(z.read(other),preserved)
                    self.assertEqual(z.read(m.REGION),self.candidate)
                    receipt=json.loads(z.read('geometry-receipt.json'))
                    self.assertEqual(receipt['dry_blocks'],original_total+30752+1)
                second=folder/'second.zip'
                m.compose(base,local,second)
                self.assertEqual(out.read_bytes(),second.read_bytes())


if __name__=='__main__':unittest.main()
