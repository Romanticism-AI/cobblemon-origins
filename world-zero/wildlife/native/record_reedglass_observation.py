"""Persist one verified private solo Reedglass observation. No game settlement or reward."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import sqlite3
import time

from verify_reedglass_receipt import inspect_proof, open_private

LEDGER = "verified-private-observations.sqlite3"
SCHEMA = """CREATE TABLE IF NOT EXISTS solo_reedglass_observations(
    run TEXT PRIMARY KEY, event TEXT NOT NULL UNIQUE, digest TEXT NOT NULL,
    recorded_at INTEGER NOT NULL
) STRICT"""


SEAL = """CREATE TABLE IF NOT EXISTS solo_reedglass_observation_seals(
    run TEXT PRIMARY KEY REFERENCES solo_reedglass_observations(run),
    binding_digest TEXT NOT NULL, observed_at INTEGER NOT NULL, expires_at INTEGER NOT NULL
) STRICT"""


@contextmanager
def open_ledger(root, *, create=False):
    # Fixed filename inside the trusted chmod-0700 intake directory. Validate
    # the owner/mode/no-hardlink before opening; never point at a scheduler DB.
    parent = open_private(root, directory=True)
    try:
        if create:
            try:
                fd = os.open(LEDGER, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=parent)
            except FileExistsError:
                fd = open_private(LEDGER, dir_fd=parent)
        else:
            fd = open_private(LEDGER, dir_fd=parent)
        os.close(fd)
        ledger = Path(root) / LEDGER
        db = sqlite3.connect(ledger)
        try:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA foreign_keys=ON")
            yield db
        finally:
            db.close()
    finally:
        os.close(parent)


def record(root, run, opened, now):
    proof = inspect_proof(root, run, opened, now)
    run, event, digest = proof.identity()
    with open_ledger(root, create=True) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(SCHEMA)
        db.execute(SEAL)
        old = db.execute("SELECT run,event,digest FROM solo_reedglass_observations "
                         "WHERE run=? OR event=?", (run, event)).fetchall()
        if old:
            return "already-recorded" if old == [(run, event, digest)] else "conflict"
        db.execute("INSERT INTO solo_reedglass_observations VALUES(?,?,?,?)",
                   (run, event, digest, now))
        db.execute("INSERT INTO solo_reedglass_observation_seals VALUES(?,?,?,?)",
                   (run, proof.binding_digest, proof.observed_at, proof.expires_at))
    return "recorded"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--private-dir", type=Path, required=True)
    p.add_argument("--run", required=True)
    p.add_argument("--opened-at", type=int, required=True)
    a = p.parse_args()
    try:
        result = record(a.private_dir, a.run, a.opened_at, int(time.time()))
    except (OSError, ValueError, sqlite3.Error):
        print("REFUSED: no verified private observation recorded")
        return 1
    if result == "conflict":
        print("REFUSED: conflicting private observation")
        return 1
    print(f"PRIVATE OBSERVATION: {result}; no gameplay or progression applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
