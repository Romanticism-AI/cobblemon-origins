"""Check a private no-client Fabric Reedglass smoke; not native gameplay evidence."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import stat

COBBLEMON = "77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978"
COBBLEMON_NAME = "Cobblemon-fabric-1.8.4+1.21.1.jar"
SIDECAR = "ORIGINS-Guardian-Return-Private.jar"
PROOF = {"Reedglass-Sluice-L3-Proof.json": "f84913de5014ad7353e5ac52df0128f4145d3215f817902438584b444d8a3abf",
         "Reedglass-Sluice-L3-Sparse-Job.json": "6abdbc57c1f85cb05fb67781926e1d405f042b91f54b2161c4a8d3d16357df34"}
GATES = ("owca_gate", "owpa_gate", "ocs_ctl")
FIRST = "ORIGINS_REEDGLASS_HEADLESS_BEFORE"
LAST = "ORIGINS_REEDGLASS_HEADLESS_AFTER"
READY = "ORIGINS_NATIVE_REEDGLASS_READY; no battle or player verified"
COMMANDS = (f"say {FIRST}", "list", *(f"scoreboard players get #armed {gate}" for gate in GATES),
            f"say {LAST}", "save-all flush", "stop")


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def properties(path):
    result = {}
    for line in path.read_text("ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        name, sep, val = line.partition("=")
        require(sep and re.fullmatch(r"[A-Za-z][A-Za-z0-9.-]*", name) and name not in result,
                "ambiguous server.properties")
        result[name] = val
    return result


def exact(path, expected):
    require(path.is_file() and not path.is_symlink(), "missing exact review input")
    with path.open("rb") as inp:
        h = sha256()
        for block in iter(lambda: inp.read(1 << 20), b""):
            h.update(block)
        require(h.hexdigest() == expected, "exact jar or proof digest mismatch")


def empty_directory(path, mode=None):
    require(path.is_dir() and not path.is_symlink() and not any(path.iterdir()),
            "expected an empty real directory")
    if mode is not None:
        require(stat.S_IMODE(path.stat().st_mode) == mode, "private directory mode mismatch")


def inspect(root, console_log, sidecar_sha256):
    """Consume only the local runner's own stdout path, not player-supplied text."""
    require(re.fullmatch(r"[0-9a-f]{64}", sidecar_sha256), "expected retained exact sidecar digest")
    props = properties(root / "server.properties")
    must = {"server-ip": "127.0.0.1", "online-mode": "true",
            "white-list": "true", "enforce-whitelist": "true", "enforce-secure-profile": "true",
            "enable-query": "false", "enable-rcon": "false", "enable-command-block": "false"}
    require(all(props.get(k)==v for k,v in must.items()), "not the isolated online rehearsal")
    level = props.get("level-name", "")
    require(bool(re.fullmatch("[a-zA-Z0-9_-]{1,72}", level)), "invalid level directory")
    for name in ("whitelist.json","ops.json"):
        require(json.loads((root/name).read_text())==[], "expected empty whitelist and ops list")
    exact(root/"mods"/COBBLEMON_NAME, COBBLEMON)
    exact(root/"mods"/SIDECAR, sidecar_sha256)
    config = root/"config"/"origins-guardian-private"
    require(config.is_dir() and not config.is_symlink()
            and stat.S_IMODE(config.stat().st_mode)==0o700, "private config mode mismatch")
    key = config/"receipt.key"
    require(key.is_file() and not key.is_symlink() and key.stat().st_size==32
            and stat.S_IMODE(key.stat().st_mode)==0o600, "invalid private key file")
    require(not (config/"binding.properties").exists() and not (config/"binding.properties").is_symlink(),
            "a headless no-player smoke never provisions a binding")
    for name,digest in PROOF.items():
        exact(config/name,digest)
    empty_directory(config/"inbox",0o700)
    empty_directory(root/level/"playerdata")
    require(not (root/"eula.txt").exists(), "temporary EULA file must be removed by the runner")

    lines = console_log.read_text("utf-8", errors="replace").splitlines()
    marks = {label:[i for i,l in enumerate(lines) if l.endswith(label)]
             for label in (READY,FIRST,LAST)}
    require(all(len(found)==1 for found in marks.values()), "missing or repeated exact smoke markers")
    r,a,b = (marks[t][0] for t in (READY,FIRST,LAST))
    require(r<a<b and any(re.search(r"\bDone \(",l) for l in lines[:a]), "wrong smoke output order")
    middle = lines[a+1:b]
    seats = [l for l in middle if re.search(r"There are \d+ of a max of \d+ players online",l)]
    require(len(seats)==1 and "There are 0 of a max of " in seats[0], "no-player check failed")
    for gate in GATES:
        found = [l for l in middle if re.search(r"#armed has -?\d+ \["+gate+r"\]",l)]
        require(len(found)==1 and re.search(r"#armed has 0 \["+gate+r"\]",found[0]), "canonical gate not OFF")
    require(not any("joined the game" in l or "Guardian handoff disabled or receipt refused" in l
                    for l in lines), "a client joined or the exact sidecar reported a failure")
    require(any("Saved the game" in l for l in lines[b+1:])
            and any("Stopping server" in l for l in lines[b+1:]), "save or stop not observed")
    return {"schema":"origins/headless-reedglass-no-client/1", "fabric_listener_registered":True,
            "zero_players":True, "canonical_gates_off":True, "no_binding_or_receipts":True,
            "auth_service_warning":any("Failed to request yggdrasil public key" in l for l in lines),
            "authentication_verified":False,"native_battle_verified":False,
            "clear_verified":False,"debrief_verified":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--commands",action="store_true",help="emit read-only console probes plus save/stop")
    p.add_argument("--instance",type=Path)
    p.add_argument("--owned-console-log",type=Path)
    p.add_argument("--sidecar-sha256")
    a=p.parse_args()
    if a.commands and not any((a.instance,a.owned_console_log,a.sidecar_sha256)):
        print("\n".join(COMMANDS))
        return 0
    if a.commands or not all((a.instance,a.owned_console_log,a.sidecar_sha256)):
        p.error("provide a complete smoke capture, or --commands alone")
    try:
        print(json.dumps(inspect(a.instance,a.owned_console_log,a.sidecar_sha256),indent=2))
    except (OSError,ValueError) as e:
        print(f"REFUSED: {e}")
        return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
