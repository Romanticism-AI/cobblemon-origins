"""Smoke-checker fixtures simulate log grammar, never a native player or win."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

import check_reedglass_headless as probe


class HeadlessEvidence(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root / "owned-console.log"
        self.config = self.root/"config"/"origins-guardian-private"
        self.config.mkdir(mode=0o700, parents=True)
        (self.config/"inbox").mkdir(mode=0o700)
        key=self.config/"receipt.key"
        key.write_bytes(bytes(32))
        key.chmod(0o600)
        self.mods=self.root/"mods"
        self.mods.mkdir()
        props="""server-ip=127.0.0.1
online-mode=true
white-list=true
enforce-whitelist=true
enforce-secure-profile=true
query.port=25565
rcon.port=25575
rcon.password=
enable-query=false
enable-rcon=false
enable-command-block=false
level-name=private
resource-pack-sha1=
"""
        (self.root/"server.properties").write_text(props)
        for f in ("whitelist.json","ops.json"):
            (self.root/f).write_text("[]")
        (self.root/"private"/"playerdata").mkdir(parents=True)
        (self.mods/probe.COBBLEMON_NAME).write_bytes(b"fake cobblemon verifier fixture only")
        (self.mods/probe.SIDECAR).write_bytes(b"fake sidecar verifier fixture only")
        self.sidecar = sha256((self.mods/probe.SIDECAR).read_bytes()).hexdigest()
        p = mock.patch.multiple(probe, COBBLEMON=sha256((self.mods/probe.COBBLEMON_NAME).read_bytes()).hexdigest(),
                                PROOF={n: sha256(n.encode()).hexdigest() for n in probe.PROOF})
        p.start()
        self.addCleanup(p.stop)
        for name in probe.PROOF:
            (self.config/name).write_bytes(name.encode())
        self.good = "\n".join(("Done (0.432s)! For help, type \"help\"",probe.READY,probe.FIRST,
                                 "There are 0 of a max of 2 players online:",
                                 *(f"#armed has 0 [{g}]" for g in probe.GATES),probe.LAST,
                                 "Saved the game","Stopping server"))

    def audit(self,text):
        self.log.write_text(text)
        return probe.inspect(self.root,self.log,self.sidecar)

    def test_smoke_never_claims_battle(self):
        result=self.audit(self.good)
        self.assertTrue(result["fabric_listener_registered"])
        self.assertFalse(result["authentication_verified"])
        self.assertFalse(result["native_battle_verified"])
        self.assertFalse(result["debrief_verified"])
        self.assertTrue(self.audit(self.good+"\nFailed to request yggdrasil public key")["auth_service_warning"])

    def test_positive_listener_marker_and_real_off_gates_required(self):
        for bad in (self.good.replace(probe.READY,"sidecar mod loaded"),
                    self.good.replace(probe.FIRST,probe.LAST),
                    self.good.replace("has 0 [owca","has 1 [owca"),
                    self.good.replace("are 0 of a","are 1 of a"),
                    self.good+"\nSomePlayer joined the game",
                    self.good+"\nGuardian handoff disabled or receipt refused"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.audit(bad)

    def test_false_ready_whitelist_binding_and_receipts(self):
        self.assertRaises(ValueError,self.audit,self.good.replace("Saved the game",""))
        for file in (self.config/"binding.properties", self.config/"inbox"/"fake.receipt",
                     self.root/"private"/"playerdata"/"fake.dat",self.root/"eula.txt"):
            file.touch()
            try:
                self.assertRaises(ValueError,self.audit,self.good)
            finally:
                file.unlink()
        (self.root/"whitelist.json").write_text('["someone"]')
        self.assertRaises(ValueError,self.audit,self.good)

    def test_unsafe_or_mutated_config(self):
        for file in (self.mods/probe.SIDECAR,self.mods/probe.COBBLEMON_NAME,
                     *(self.config/n for n in probe.PROOF)):
            original=file.read_bytes()
            file.write_bytes(original+b" modified")
            try:
                self.assertRaises(ValueError,self.audit,self.good)
            finally:
                file.write_bytes(original)
        props=self.root/"server.properties"
        baseline=props.read_text()
        for invalid in ("server-ip=0.0.0.0","online-mode=false","enforce-secure-profile=false","enable-rcon=true"):
            name=invalid.split("=")[0]
            props.write_text("\n".join(invalid if l.startswith(name+"=") else l for l in baseline.splitlines()))
            self.assertRaises(ValueError,self.audit,self.good)
