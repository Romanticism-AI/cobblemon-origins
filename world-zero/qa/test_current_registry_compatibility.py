"""Synthetic boundary controls; actual archive proof is a separate required CLI."""
from hashlib import sha256
from io import BytesIO
from unittest.mock import patch
from zipfile import ZipFile
import json, unittest
import verify_current_registry_compatibility as v


def zip_bytes(members):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for n,b in members.items():z.writestr(n,b)
    return out.getvalue()


def fixture(room=b'room',extra=b'provider',armed=False,wrong_hash=False,unknown=False,proof_note=None):
    name=v.ROOM.split('/',1)[1];packs=[name]+[f'Other-{n}.zip' for n in range(17)]
    rows={f'datapacks/{p}':room if p==name else extra for p in packs}
    checkpoint={p:sha256(rows[f'datapacks/{p}']).hexdigest() for p in packs}
    if wrong_hash:checkpoint[packs[1]]='0'*64
    report={'schema':'origins/private-runtime-trial/1','verified_native_parser':True,'live_server':False,
            'live_client':False,'all_default_gates_unarmed':not armed,'unverified':['auth'],
            'packs':packs,'pack_sha256':checkpoint,'scope':'stock'}
    if proof_note:report['unverified']=[proof_note]
    rows.update({v.PROOF:json.dumps(report).encode(),'READ-ROOM-AUTHORITY.md':room,
                 'READ-DROP-TABLES.md':b'old text','client-assets/stock.zip':b'stock'})
    if unknown:rows['unapproved.txt']=b'added'
    return zip_bytes(rows)


class CurrentBoundary(unittest.TestCase):
    def setUp(self):
        self.pin=patch.object(v,'CLIENT_PINS',{'client-assets/stock.zip':sha256(b'stock').hexdigest()})
        self.pin.start();self.addCleanup(self.pin.stop)
        self.old=fixture()

    def test_expected_room_change_preserves_every_other_provider(self):
        changed, report=v.compare(self.old,fixture(room=b'updated room'))
        self.assertEqual(set(changed),{v.ROOM,v.PROOF,'READ-ROOM-AUTHORITY.md'})
        self.assertEqual(len(report['packs']),18)

    def test_no_silent_provider_or_scope_substitution(self):
        for bad in (fixture(room=b'new',extra=b'new other'),fixture(room=b'new',armed=True),
                    fixture(room=b'new',wrong_hash=True),fixture(room=b'new',unknown=True),
                    fixture(room=b'new',proof_note='verified auth'),self.old):
            with self.subTest(value=sha256(bad).hexdigest()),self.assertRaises(ValueError):v.compare(self.old,bad)

    def test_historical_authority_is_never_inferred(self):
        with self.assertRaisesRegex(ValueError,'exact historical'):
            v.verify(b'catalog',self.old,fixture(room=b'new'))

if __name__=='__main__':unittest.main()
