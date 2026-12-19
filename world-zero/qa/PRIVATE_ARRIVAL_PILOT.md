# Single-action preflight pilot (candidate, no runtime hook)

`check_private_arrival_pilot.py` independently checks one Articuno selection:
a qualifying join, an ordinary `trigger owca_input set 10` at the Archive,
the matching canonical transfer dispatch, and a later read-only Stillwing
state with protection and no class change. It requires the exact reviewed
source revision, world, ordered pack-set and preflight digests independently
of the journal, and the final seal retained separately. Logout and seal
are part of the same bounded record.

```sh
python3 -B world-zero/qa/check_private_arrival_pilot.py JOURNAL.jsonl \
  --reviewed-launch REVIEWED-LAUNCH.json --key-file TRUSTED-KEY \
  --expected-seal EXPECTED_FINAL_SHA256
```

The reviewed launch must come from independent runtime custody, not from
values extracted from the journal under review. This verifier does not
collect evidence or change the server, and a successful synthetic test
cannot satisfy authenticated arrival. It never produces the wider
player acceptance, boss, species ownership or reward evidence. The
existing full journal remains a separate gate.

The disabled writer-side pilot now consumes typed observations and emits
the eight-record journal in exactly the format the verifier reads. It
never registers server callbacks itself. The actual packet predecessor,
canonical dispatch, independent next-tick snapshot and source-build
attestation remain required on an authorized running host. The Java to
Python interop test uses synthetic observations; it does not satisfy
any of those live requirements.
