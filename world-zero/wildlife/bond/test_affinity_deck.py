from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID
import json,os,unittest
from affinity_deck import AffinityDeck,ROSTER

KEY=bytes(range(32))

class Affinity(unittest.TestCase):
    def test_one_perfect_by_player_and_the_secret_stays_out_of_repr(self):
        deck=AffinityDeck(KEY,71,'a'*64)
        perfect=set()
        for i in range(1,35):
            p=UUID(int=i)
            caps=[deck.cap_for_verified_family(p,f) for f in ROSTER]
            self.assertEqual(caps.count(100),1)
            self.assertTrue(all(71<=n<=100 for n in caps))
            self.assertEqual(caps,[deck.cap_for_verified_family(p,f) for f in ROSTER])
            perfect.add(caps.index(100))
        self.assertGreater(len(perfect),10)
        self.assertNotIn(repr(KEY),repr(deck))
        self.assertNotEqual(deck.cap_for_verified_family(UUID(int=4),'F004'),
                            AffinityDeck(KEY[::-1],71,'a'*64).cap_for_verified_family(UUID(int=4),'F004'))

    def test_no_zeros_or_evolution_aliases_and_exact_shape(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'catalog.json'
            path.write_text(json.dumps(dict(registry=[{'id':f} for f in ROSTER[::-1]])))
            deck=AffinityDeck.from_catalog(KEY,55,path)
            p=UUID(int=42)
            r=[deck.cap_for_verified_family(p,f) for f in ROSTER]
            self.assertEqual(r,[AffinityDeck(KEY,55,'b'*64).cap_for_verified_family(p,f) for f in ROSTER])
            for ident in ('Kadabra','F091','f004','F004:stage2'):
                with self.assertRaises(ValueError):deck.cap_for_verified_family(p,ident)
            with self.assertRaises(ValueError):deck.cap_for_verified_family(UUID(int=0),'F004')
            for invalid in (b'\0'*32,KEY[:31]):
                with self.assertRaises(ValueError):AffinityDeck(invalid,55,'a'*64)
            with self.assertRaises(ValueError):AffinityDeck(KEY,100,'a'*64)
            path.write_text(json.dumps(dict(registry=[{'id':f} for f in ROSTER[:-1]])))
            with self.assertRaises(ValueError):AffinityDeck.from_catalog(KEY,55,path)

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_CATALOG'),'exact catalogue required')
    def test_real_base_catalogue(self):
        deck=AffinityDeck.from_catalog(KEY,61,Path(os.environ['ORIGINS_CANONICAL_CATALOG']))
        self.assertEqual(1,sum(deck.cap_for_verified_family(UUID(int=7),f)==100 for f in ROSTER))

if __name__=='__main__':unittest.main()
