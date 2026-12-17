"""Inspect one private canonical Reedglass receipt; never write or advance a run."""
from dataclasses import dataclass
import argparse
import hashlib
import hmac
import os
from pathlib import Path
import re
import stat
import time
import uuid


class Refused(ValueError):
    """The private evidence cannot be accepted."""


def require(value):
    if not value:
        raise Refused("receipt or trial evidence did not match")


def exact_uuid(value):
    return str(uuid.UUID(value)) == value


def integer(value):
    require(re.fullmatch(r"[1-9][0-9]{0,10}", value))
    return int(value)


def parse_binding(raw, opened, observed):
    fields = {}
    for line in raw.decode("ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        require(re.fullmatch(r"[A-Za-z][A-Za-z0-9]*=[-a-zA-Z0-9_:]+", line))
        key, value = line.split("=", 1)
        require(key not in fields)
        fields[key] = value
    expected = """format mode run world firstPlayer expiresAt entity pokemon ticket group realm site
                  minimumLevel minX minY minZ maxX maxY maxZ""".split()
    require(fields.keys() == set(expected))
    require(fields["format"] == "origins-guardian-private-v1" and fields["mode"] == "canonical_starter")
    require(re.fullmatch(r"[0-9a-f]{32}", fields["run"]))
    require(fields["world"] == "minecraft:overworld" and fields["realm"] == fields["site"] == "2")
    ids = [fields[k] for k in ("firstPlayer", "entity", "pokemon")]
    require(len(set(ids)) == 3 and all(exact_uuid(i) for i in ids))
    require(all(integer(fields[k]) <= 2147483647 for k in ("ticket", "group")))
    require(3 <= integer(fields["minimumLevel"]) <= 10)
    for k, lo, hi in (("minX", 1491, 1499), ("maxX", 1500, 1508), ("minY", 65, 69),
                      ("maxY", 71, 75), ("minZ", 665, 673), ("maxZ", 674, 682)):
        require(lo <= integer(fields[k]) <= hi)
    expiry = integer(fields["expiresAt"])
    require(0 < opened <= observed < expiry <= opened + 3600)
    return fields


def verify(row, binding, key, opened, now):
    """Return a digest of byte-exact authentic, in-window evidence, not a win decision."""
    require(len(key) == 32 and 0 < opened <= now)
    require(len(row) <= 8193 and re.fullmatch(rb"[0-9a-f]{2,8128}:[0-9a-f]{64}\n", row))
    encoded, mac = row[:-1].split(b":")
    body = bytes.fromhex(encoded.decode("ascii"))
    require(hmac.compare_digest(hmac.digest(key, body, "sha256").hex().encode("ascii"), mac))
    header, run, world, entity, pokemon, event, timestamp, actor, party = body.decode("ascii").split("\n")
    require(header == "ORIGINS-GUARDIAN-1" and event.startswith("cobblemon:") and exact_uuid(event[10:]))
    observed = integer(timestamp)
    require(observed <= now)
    b = parse_binding(binding, opened, observed)
    require((run, world, entity, pokemon, actor, party) ==
            (b["run"], b["world"], b["entity"], b["pokemon"], b["firstPlayer"], b["firstPlayer"]))
    return hashlib.sha256(body).hexdigest()


def open_private(path, *, directory=False, dir_fd=None):
    flags = os.O_RDONLY | os.O_NOFOLLOW | (os.O_DIRECTORY if directory else os.O_NONBLOCK)
    fd = os.open(path, flags, dir_fd=dir_fd)
    try:
        s = os.fstat(fd)
        require(s.st_uid == os.geteuid() and stat.S_IMODE(s.st_mode) == (0o700 if directory else 0o600))
        require(stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode) and s.st_nlink == 1)
    except BaseException:
        os.close(fd)
        raise
    return fd


def read_private(parent, name, limit):
    fd = open_private(name, dir_fd=parent)
    with os.fdopen(fd, "rb") as inp:
        raw = inp.read(limit + 1)
    require(0 < len(raw) <= limit)
    return raw


@dataclass(frozen=True)
class PrivateObservation:
    run: str
    event: str
    digest: str
    binding_digest: str
    observed_at: int
    expires_at: int

    def identity(self):
        return self.run, self.event, self.digest


def inspect_proof(root, run, opened, now):
    require(re.fullmatch(r"[0-9a-f]{32}", run))
    parent = open_private(root, directory=True)
    try:
        binding = read_private(parent, "binding.properties", 4096)
        key = read_private(parent, "receipt.key", 32)
        inbox = open_private("inbox", directory=True, dir_fd=parent)
        try:
            row = read_private(inbox, run + ".receipt", 8193)
        finally:
            os.close(inbox)
        digest = verify(row, binding, key, opened, now)
        fields = bytes.fromhex(row.split(b":")[0].decode()).decode("ascii").split("\n")
        require(fields[1] == run)
        observed = integer(fields[6])
        expires = integer(parse_binding(binding, opened, observed)["expiresAt"])
        return PrivateObservation(run, fields[5], digest, hashlib.sha256(binding).hexdigest(), observed, expires)
    finally:
        os.close(parent)


def inspect_observation(root, run, opened, now):
    return inspect_proof(root, run, opened, now).identity()


def inspect(root, run, opened, now):
    return inspect_observation(root, run, opened, now)[2]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--private-dir", type=Path, required=True)
    p.add_argument("--run", required=True, help="existing trusted private run ID")
    p.add_argument("--opened-at", type=int, required=True, help="trusted trial opening epoch, not derived from receipt")
    a = p.parse_args()
    try:
        digest = inspect(a.private_dir, a.run, a.opened_at, int(time.time()))
    except (OSError, ValueError):
        print("REFUSED: no verified private receipt")
        return 1
    print(f"AUTHENTIC PRIVATE OBSERVATION: sha256={digest}; no gameplay or progression applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
