"""Privately acknowledge a fresh exact recorded receipt. Produces no gameplay authority."""
import argparse
import hmac
from pathlib import Path
import re
import sqlite3
import time

from record_reedglass_observation import open_ledger
from verify_reedglass_receipt import inspect_proof

OPERATOR_WINDOW = 300
ACK = """CREATE TABLE IF NOT EXISTS solo_reedglass_operator_ack(
    run TEXT PRIMARY KEY REFERENCES solo_reedglass_observation_seals(run),
    event TEXT NOT NULL UNIQUE, digest TEXT NOT NULL, acknowledged_at INTEGER NOT NULL,
    use_before INTEGER NOT NULL CHECK(acknowledged_at < use_before)
) STRICT"""


def acknowledge(root, run, opened, expected_digest, now):
    if not re.fullmatch(r"[0-9a-f]{64}", expected_digest):
        return "refused"
    proof = inspect_proof(root, run, opened, now)
    use_before = min(proof.expires_at, proof.observed_at + OPERATOR_WINDOW)
    if not hmac.compare_digest(expected_digest, proof.digest) or not proof.observed_at <= now < use_before:
        return "refused"
    with open_ledger(root) as db, db:
        db.execute("BEGIN IMMEDIATE")
        # Deliberately refuse legacy observations lacking the binding-at-ingest
        # seal. A replay is never an opportunity to extend a trusted expiry.
        tables = {name for name, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"solo_reedglass_observations", "solo_reedglass_observation_seals"} <= tables:
            return "unsealed"
        recorded = db.execute(
            "SELECT event,digest,recorded_at,binding_digest,observed_at,expires_at "
            "FROM solo_reedglass_observations JOIN solo_reedglass_observation_seals USING(run) WHERE run=?",
            (run,)).fetchone()
        if (not recorded or recorded[:2] != (proof.event, proof.digest)
            or not proof.observed_at <= recorded[2] <= now
            or recorded[3:] != (proof.binding_digest, proof.observed_at, proof.expires_at)):
            return "unsealed"
        db.execute(ACK)
        old = db.execute("SELECT run,event,digest,use_before FROM solo_reedglass_operator_ack "
                         "WHERE run=? OR event=?", (run, proof.event)).fetchall()
        identity = run, proof.event, proof.digest, use_before
        if old:
            return "already-acknowledged" if old == [identity] else "conflict"
        db.execute("INSERT INTO solo_reedglass_operator_ack VALUES(?,?,?,?,?)",
                   (run, proof.event, proof.digest, now, use_before))
    return "acknowledged"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--private-dir", type=Path, required=True)
    p.add_argument("--run", required=True)
    p.add_argument("--opened-at", type=int, required=True)
    p.add_argument("--receipt-sha256", required=True)
    a = p.parse_args()
    try:
        result = acknowledge(a.private_dir, a.run, a.opened_at, a.receipt_sha256, int(time.time()))
    except (OSError, ValueError, sqlite3.Error):
        print("REFUSED: no private acknowledgment")
        return 1
    if result not in {"acknowledged", "already-acknowledged"}:
        print("REFUSED: no private acknowledgment")
        return 1
    print(f"PRIVATE OPERATOR ACK: {result}; no gameplay or progression applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
