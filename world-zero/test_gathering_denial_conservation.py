"""Audit the joint denial against exact candidate command semantics, not a JVM."""
from hashlib import sha256
import os
from pathlib import Path
import re
from unittest import TestCase

from gathering_practice_candidate import LANES, SOURCE, WORLD, fenced
from gathering_wear_candidate import EXPECTED_TOOL, LEDGER, replace

RECEIPT_PINS = (
    "dd0333d4d27513886ea32398628a773d1551169f0103f14e6bb92d801244a0c9",
    "4215de02b389fa4567aa7c8d536b332802d41768c4b5666753f6dd0e244384d6",
)
SLOTS = tuple(f"{group}.{i}" for group, count in (("hotbar",9),("inventory",27)) for i in range(count))


def check_denials(files, stock, lane, node):
    """Bound the entire reachable denial paths, and prove no slot fallback.

    This is structural source proof. Temporary quality and result scores may
    change on capacity denial; wear, resource, ownership and deadline cannot.
    """
    ns="origins_canonical_"+lane.provider
    path=f"data/{ns}/function/"
    def lines(part, archive=files):
        return archive[path+part+".mcfunction"].decode().splitlines()
    hit, end = lines(f"hit/{node}"), lines(f"finish/{node}")
    budget=f"execute unless score @s {LEDGER[lane.realm]} matches 3..12 run return run tellraw @s "
    if len(hit)<5 or not hit[2].startswith(budget) or hit[:2]!=lines(f"hit/{node}",stock)[:2]:
        raise ValueError("joint denial must reach unchanged read-only depleted/foreign-owner branches then budget")
    if hit[3]!=lines(f"hit/{node}",stock)[3] or not hit[3].endswith("run return 0"):
        raise ValueError("unchanged throttle must return without accepting a strike")
    wait_scratch={1:"owxft_wait",2:"owxsf_wait"}[lane.realm]
    for wrapper in ("recovering", "claimed"):
        # The unchanged status display uses per-player timer scratch, not
        # the authoritative holder, deadline or before/after resources.
        feedback=lines(f"{wrapper}/{node}")
        if feedback!=lines(f"{wrapper}/{node}",stock) or not all(
            row.startswith(("title @s actionbar ", "return 0",
                            f"execute if score @s {wait_scratch} matches ..0 run return 0",
                            f"scoreboard players operation @s {wait_scratch} ",
                            f"scoreboard players add @s {wait_scratch} ")) for row in feedback
        ):
            raise ValueError("earlier rejection may mutate gameplay state")
    if hit[4].split(" run return run ")[-1]!=f"function {ns}:finish/{node}":
        raise ValueError("third strike must return before any lease extension in hit")
    if end[0]!=lines(f"finish/{node}",stock)[0] or "owner =" not in end[0] or not end[0].endswith("run return 0"):
        raise ValueError("finish must start by rechecking the same owner")
    if end[1]!=f"execute unless items entity @s weapon.mainhand {EXPECTED_TOOL[lane.realm]} run return 0" or not end[2].startswith(budget):
        raise ValueError("final budget and tool guard must precede all output and lease mutations")

    grade = {1:"owxft_aim",2:"owxsf_quality"}[lane.realm]
    result = lane.receipt
    if len(end)<10 or not re.fullmatch(rf"scoreboard players operation @s {grade} = #\w+ \w+",end[3]):
        raise ValueError("finish must calculate scratch grade first")
    if not re.fullmatch(rf"execute if score #\w+ \w+ matches 8\.\.14 run scoreboard players add @s {grade} 1",end[4]):
        raise ValueError("only the original grade scratch may change")
    if end[5]!=f"scoreboard players set @s {result} 0":
        raise ValueError("finish must reset the payout scratch before scanning slots")
    for q in (1,2,3):
        if end[5+q]!=f"execute if score @s {grade} matches {q} run function {ns}:deliver/{q}":
            raise ValueError("only grade-selective original slot probing may precede the capacity block")
        delivery=lines(f"deliver/{q}")
        if len(delivery)!=36:
            raise ValueError("must scan each normal slot once and no other destination")
        for slot,row in zip(SLOTS,delivery):
            guard=(f"execute if score @s {result} matches 0 unless items entity @s {slot} * "
                   f"store success score @s {result} run item replace entity @s {slot} with ")
            if not row.startswith(guard) or not row.endswith(" 1") or " run " in row[len(guard):]:
                raise ValueError("a full slot may not be overwritten or have a fallback")
    if lines(f"node/{node}")!=lines(f"node/{node}",stock):
        raise ValueError("station eligibility, actual deadline release, and markers must remain stock")
    if not end[9].startswith(f"execute unless score @s {result} matches 1 run return run tellraw @s "):
        raise ValueError("failed receipt must return before every wear, deadline, depletion or release mutation")


class ExactDenialConservation(TestCase):
    def test_joint_budget_capacity_denial_and_no_lease_extension(self):
        fixture=os.getenv("ORIGINS_REVIEWED_GATHERING_REHEARSAL")
        if not fixture:
            self.skipTest("requires the exact reviewed hosted fixture")
        raw=Path(fixture).read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),SOURCE)
        archive=fenced(raw)
        for lane,pin in zip(LANES[:2],RECEIPT_PINS):
            stock=fenced(archive[WORLD+lane.filename])
            raw_candidate=replace(archive[WORLD+lane.filename],lane)
            self.assertEqual(sha256(raw_candidate).hexdigest(),pin)
            files=fenced(raw_candidate)
            path=f"data/origins_canonical_{lane.provider}/function/"
            nodes=[k.removeprefix(path+"finish/").removesuffix(".mcfunction")
                   for k in files if k.startswith(path+"finish/")]
            self.assertEqual(len(nodes),3)
            for node in nodes:
                with self.subTest(realm=lane.label,node=node):
                    check_denials(files,stock,lane,node)
                    # Two concrete regressions not caught by checking debit
                    # order alone: extend a lease before capacity denial,
                    # or skip the per-slot occupancy guard on grade 3.
                    finish=path+"finish/"+node+".mcfunction"
                    bad=files.copy()
                    rows=bad[finish].splitlines(keepends=True)
                    rows.insert(9,b"scoreboard players add #node replay_lease 100\n")
                    bad[finish]=b"".join(rows)
                    with self.assertRaises(ValueError): check_denials(bad,stock,lane,node)
                    bad=files.copy()
                    grade3=path+"deliver/3.mcfunction"
                    bad[grade3]=bad[grade3].replace(b"unless items entity @s hotbar.0 * ",b"",1)
                    with self.assertRaises(ValueError): check_denials(bad,stock,lane,node)
