"""Read exact Cobblemon protocol/ABI only; cannot start or win a battle."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

PIN = "77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978"
PREFIX = "com.cobblemon.mod.common."


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def bundled_counts(formats, battle):
    require('this.playerCount = this.gameType === "multi" || this.gameType === "freeforall" ? 4 : 2;' in formats,
            "Simulator cardinality changed")
    require("if (!this.sides.every((side) => !!side))" in battle
            and "this.sides.every((playerSide) => !!playerSide) && !this.started" in battle
            and "this.sides[0].allySide = this.sides[2]" in battle
            and "this.sides[1].allySide = this.sides[3]" in battle,
            "Simulator boot/ally topology changed")
    return {"singles":2,"doubles":2,"triples":2,"multi":4,"freeforall":4}


def audit_damage_boundary(damage):
    post = damage.split("public void postActionEffect(", 1)[1].split("public void invoke(", 1)[0]
    require("PokemonBattle.dispatch:" in post and "Pokemon.setCurrentHealth" not in post,
            "Public postActionEffect must not be mistaken for the applied setter")
    apply = damage.split("DispatchResult postActionEffect$lambda$0(", 1)[1].split(
        "DispatchResult postActionEffect$lambda$0$0(", 1)[0]
    require("PokemonBattle.dispatchToFront:" in apply and "PokemonBattle.dispatch:" in apply,
            "Separate asynchronous application paths changed")
    for setter in ("postActionEffect$lambda$0$0", "postActionEffect$lambda$0$1"):
        body = damage.split("DispatchResult " + setter + "(", 1)[1].split("private static final", 1)[0]
        require(body.count("Pokemon.setCurrentHealth:")==1, "Exact native health setter changed")


def inspect(jar, javap):
    raw = jar.read_bytes()
    require(sha256(raw).hexdigest()==PIN,"Cobblemon pin mismatch")
    with ZipFile(BytesIO(raw)) as z, ZipFile(BytesIO(z.read("data/cobblemon/showdown.zip"))) as s:
        counts=bundled_counts(s.read("sim/dex-formats.js").decode(),s.read("sim/battle.js").decode())
    def abi(name, /, *expected):
        raw=subprocess.check_output([str(javap),"-classpath",str(jar),"-p","-c",PREFIX+name],
                                    text=True,timeout=15)
        require(all(v in raw for v in expected),"Exact native symbol changed: "+name)
        return raw
    builder=abi("battles.BattleBuilder","pve(net.minecraft.class_3222, ",
                "PokemonEntity, java.util.UUID","BattleRegistry.startBattle")
    require(all(line.count("net.minecraft.class_3222")==1 for line in builder.splitlines() if " pve(" in line),
            "Expected the single-player public PVE overloads")
    abi("battles.BattleFormat","BattleType.getName","toFormatJSON()")
    registry=abi("battles.BattleRegistry","startBattle(com.cobblemon.mod.common.battles.BattleFormat",
                 "BattleSide.getActors","BattleActor.setShowdownId","BattleStartedEvent$Post")
    slotter=registry.split("private final void startShowdown(",1)[1].split("public static final",1)[0]
    require(slotter.count("iinc          3, 2")==2,"Unexpected odd/even native slots")
    battle=abi("api.battles.model.PokemonBattle","boolean isPvW()","ActorType.PLAYER","ActorType.WILD","void turn(int)")
    turn=battle.split("void turn(int)",1)[1].split("\n  public",1)[0]
    require(all(s in turn for s in ("BattlePokemon.getFacedOpponents", "BattleSide.getActivePokemon",
                                   "ActiveBattlePokemon.isAlive", "java/util/Set.addAll")),
            "Opposite active co-presence is no longer the expected native witness")
    events=abi("api.events.CobblemonEvents"," BATTLE_STARTED_POST;"," BATTLE_ENDED;"," BATTLE_FAINTED;")
    require(" BATTLE_DAMAGE" not in events,"New public event merits a fresh evidence review")
    abi("api.events.battles.BattleFaintedEvent","getKilled()","getContext()")
    abi("battles.interpreter.instructions.MoveInstruction","getUserPokemon()","getTargetPokemon()",
        "getSpreadTargets()")
    damage=abi("battles.interpreter.instructions.DamageInstruction","getExpectedTarget()","findInstructionsCausedBy",
        "Pokemon.setCurrentHealth","postActionEffect$lambda")
    audit_damage_boundary(damage)
    return {"schema":"origins/native-multi-topology-audit/1",
            "minecraft":"1.21.1","cobblemonSha256":PIN,"showdownPlayers":counts,
            "threeActorTopologySupported":False,"fourActorMultiLayoutRepresentable":True,
            "facedOpponentMeansDirectContribution":False,"publicBattleDamageCallbackFound":False,
            "battleStarted":False,"nativeDamageAttributionVerified":False,
            "passivePostActionEntryExitCanBracketAppliedHp":False,
            "nativeSetterObserverRegistered":False,"partyClearVerified":False,"guardianEscortAuthoredHere":False}


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--cobblemon",required=True,type=Path)
    p.add_argument("--javap",required=True)
    a=p.parse_args()
    print(json.dumps(inspect(a.cobblemon,a.javap),indent=2))
