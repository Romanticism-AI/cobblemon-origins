"""Persist one verified private solo Reedglass observation. No game settlement or reward."""
import argparse
import os
from pathlib import Path
import sqlite3
import time

from verify_reedglass_receipt import inspect_observation, open_private

LEDGER = "verified-private-observations.sqlite3"
SCHEMA = """CREATE TABLE IF NOT EXISTS solo_reedglass_observations(
    run TEXT PRIMARY KEY, event TEXT NOT NULL UNIQUE, digest TEXT NOT NULL,
    recorded_at INTEGER NOT NULL
) STRICT"""


def record(root, run, opened, now):
    run, event, digest = inspect_observation(root, run, opened, now)
    # Fixed filename inside the trusted chmod-0700 intake directory. Validate
    # the owner/mode/no-hardlink before opening; never point at a scheduler DB.
    parent = open_private(root, directory=True)
    try:
        try:
            fd = os.open(LEDGER, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=parent)
        except FileExistsError:
            fd = open_private(LEDGER, dir_fd=parent)
        os.close(fd)
        ledger = Path(root) / LEDGER
        db = sqlite3.connect(ledger)
        db.execute("PRAGMA synchronous=FULL")
        try:
            with db:
                db.execute("BEGIN IMMEDIATE")
                db.execute(SCHEMA)
                old = db.execute("SELECT run,event,digest FROM solo_reedglass_observations "
                                 "WHERE run=? OR event=?", (run, event)).fetchall()
                if old:
                    return "already-recorded" if old == [(run, event, digest)] else "conflict"
                db.execute("INSERT INTO solo_reedglass_observations VALUES(?,?,?,?)",
                           (run, event, digest, now))
            return "recorded"
        finally:
            db.close()
    finally:
        os.close(parent)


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
