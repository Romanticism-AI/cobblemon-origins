from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from articuno_guardian_seats import PROPOSALS, SEAT_SHA, canonical, make_seat, sha, verify_loaded_seat

F=Path(os.environ['ORIGINS_ARTICUNO_SEAT_FIXTURES'])
INPUTS={
 'whiteout':(F/'stage20-865e.zip',F/'dungeons/whiteout/Whiteout-Roost-L10-Proof.json'),
 'iceglass':(F/'recovered-exact-triple/ORIGINS-Private-Reviewed-Terrain-Triple-Rehearsal.zip',
    F/'dungeons/iceglass/Iceglass-Relay-Geometry-Proof.json'),
}

class SeatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs={k:json.loads(canonical(make_seat(k,*args))) for k,args in INPUTS.items()}
    def test_exact_static_seats_and_independent_retreats(self):
        for room,doc in self.docs.items():
            self.assertEqual(sha(canonical(doc)),SEAT_SHA[room])
            self.assertEqual(doc['terrainChanges'],0)
            self.assertFalse(doc['activation'])
            self.assertEqual(doc['independentRetreat'][-1],doc['originalReturn'])
            self.assertNotIn(doc['blockedPrimaryMouth'],doc['independentRetreat'])
            self.assertEqual(len(doc['guardianEnvelope']),9)
            self.assertEqual(len(doc['packSha256']),18)
            self.assertFalse(set(map(tuple,doc['guardianEnvelope']))&set(map(tuple,doc['independentRetreat'])))
        self.assertEqual([len(self.docs[k]['independentRetreat'])-1 for k in self.docs],[178,86])
        self.assertIsNone(self.docs['iceglass']['egg'])
        self.assertIsNotNone(self.docs['whiteout']['egg'])
    def test_refuses_wrong_source_or_proof(self):
        for room,other in [('whiteout','iceglass'),('iceglass','whiteout')]:
            with self.assertRaises(ValueError):
                make_seat(room,INPUTS[other][0],INPUTS[room][1])
            with self.assertRaises(ValueError):
                make_seat(room,INPUTS[room][0],INPUTS[other][1])
    def test_local_snapshot_positive_wrong_tier_occupied_wrong_block_unloaded(self):
        for room,doc in self.docs.items():
            get={(a,b,c):m for a,b,c,m in doc['localWitnesses']}.get
            tier=PROPOSALS[room]['tier']
            self.assertTrue(verify_loaded_seat(doc,room,tier,get,lambda _:0))
            for count in (1,None,False):
                with self.assertRaisesRegex(ValueError,'unknown or occupied'):
                    verify_loaded_seat(doc,room,tier,get,lambda _:count)
            with self.assertRaisesRegex(ValueError,'room and tier'):
                verify_loaded_seat(doc,room,tier-1,get,lambda _:0)
            guardian=tuple(doc['guardian'])
            for fault in (None,'minecraft:stone'):
                with self.assertRaisesRegex(ValueError,'occupied, or unloaded'):
                    verify_loaded_seat(doc,room,tier,lambda p: fault if p==guardian else get(p),lambda _:0)
            trans=deepcopy(doc)
            trans['localWitnesses'].pop()
            with self.assertRaisesRegex(ValueError,'exact signed seat'):
                verify_loaded_seat(trans,room,tier,get,lambda _:0)
    def test_runner_rejects_wrong_snapshot_and_retained_receipt(self):
        room='whiteout'; doc=self.docs[room]
        with tempfile.TemporaryDirectory() as temp:
            rec=Path(temp)/'seat.json'; rec.write_bytes(canonical(doc))
            snap=Path(temp)/'snap.json'
            wire=dict(room=room,tier=doc['tier'],blocks=doc['localWitnesses'],occupiedEntities=0)
            def run():
                snap.write_bytes(canonical(wire))
                return subprocess.run([sys.executable,'articuno_guardian_seats.py',room,
                    *map(str,INPUTS[room]),str(rec),'--verify','--snapshot',str(snap)],capture_output=True,text=True)
            good=run(); self.assertEqual(good.returncode,0,good.stderr)
            self.assertIn('no game server',good.stdout)
            wire['occupiedEntities']=1
            self.assertNotEqual(run().returncode,0)
            wire['occupiedEntities']=0
            rec.write_text('{}')
            self.assertNotEqual(run().returncode,0)
