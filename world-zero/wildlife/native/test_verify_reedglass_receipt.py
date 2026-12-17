"""These static cryptographic fixtures are never native battle evidence."""
import hashlib
import hmac
from pathlib import Path
import tempfile
import unittest

from verify_reedglass_receipt import inspect, verify

RUN = "01" * 16
PLAYER = "00000000-0000-0000-0000-000000000001"
ENTITY = "00000000-0000-0000-0000-000000000002"
POKEMON = "00000000-0000-0000-0000-000000000003"
BATTLE = "00000000-0000-0000-0000-000000000004"
KEY = bytes(range(32))
BINDING = f"""format=origins-guardian-private-v1
mode=canonical_starter
run={RUN}
world=minecraft:overworld
firstPlayer={PLAYER}
expiresAt=4600
entity={ENTITY}
pokemon={POKEMON}
ticket=21
group=8
realm=2
site=2
minimumLevel=3
minX=1493
minY=68
minZ=670
maxX=1505
maxY=73
maxZ=678
""".encode()
BODY = "\n".join(("ORIGINS-GUARDIAN-1", RUN, "minecraft:overworld", ENTITY, POKEMON,
                  f"cobblemon:{BATTLE}", "1010", PLAYER, PLAYER)).encode()


def fixture(body):
    return body.hex().encode() + b":" + hmac.digest(KEY, body, "sha256").hex().encode() + b"\n"


class VerificationTests(unittest.TestCase):
    def test_canonical_and_tampering(self):
        wire = fixture(BODY)
        self.assertEqual(verify(wire, BINDING, KEY, 1000, 1100), hashlib.sha256(BODY).hexdigest())
        for row, key in ((wire[:-2]+b"X\n", KEY), (wire[:-2]+b"0\n", KEY), (wire, b"n"*32),
                         (wire + b"\n", KEY), (wire.upper(), KEY), (wire, b"short")):
            with self.subTest(row=row[-12:], key=key), self.assertRaises(ValueError):
                verify(row, BINDING, key, 1000, 1100)

    def test_correctly_signed_wrong_scope(self):
        for a, b in ((ENTITY.encode(), BATTLE.encode()), (RUN.encode(), b"a"*32),
                     (b"cobblemon:", b"console:"), (b"1010", b"999"), (b"1010", b"4600"),
                     (b"1010", b"1101"), (b"minecraft:overworld", b"minecraft:the_nether")):
            with self.subTest(a=a,b=b), self.assertRaises(ValueError):
                verify(fixture(BODY.replace(a,b)), BINDING, KEY, 1000, 5000 if b==b"4600" else 1100)
        with self.assertRaises(ValueError):
            verify(fixture(BODY + b"," + ENTITY.encode()), BINDING, KEY, 1000, 1100)

    def test_binding_mismatch_and_bad_metadata(self):
        for binding in (BINDING+b"run="+RUN.encode()+b"\n", BINDING.replace(b"minX=1493",b"minX=1480"),
                        BINDING+b"secondPlayer="+ENTITY.encode()+b"\n", BINDING.replace(b"ticket=21",b"ticket=0"),
                        BINDING.replace(b"expiresAt=4600",b"expiresAt=4601"), BINDING.replace(b"site=2",b"site=1"),
                        BINDING.replace(b"mode=canonical_starter",b"mode=duo_lab")):
            with self.subTest(binding=binding), self.assertRaises(ValueError):
                verify(fixture(BODY), binding, KEY, 1000, 1100)

    def test_private_read_only_file_contract(self):
        with tempfile.TemporaryDirectory() as location:
            root = Path(location)
            inbox = root / "inbox"
            inbox.mkdir(mode=0o700)
            binding, key, receipt = root/"binding.properties", root/"receipt.key", inbox/(RUN+".receipt")
            for path, data in ((binding, BINDING), (key, KEY), (receipt, fixture(BODY))):
                path.write_bytes(data)
                path.chmod(0o600)
            snapshots = {p: p.read_bytes() for p in (binding,key,receipt)}
            self.assertEqual(inspect(root, RUN, 1000, 1100), hashlib.sha256(BODY).hexdigest())
            self.assertEqual(snapshots, {p:p.read_bytes() for p in snapshots})
            receipt.chmod(0o644)
            with self.assertRaises(ValueError):
                inspect(root, RUN, 1000, 1100)
            receipt.unlink()
            receipt.symlink_to(binding)
            with self.assertRaises(OSError):
                inspect(root, RUN, 1000, 1100)


if __name__ == "__main__":
    unittest.main()
