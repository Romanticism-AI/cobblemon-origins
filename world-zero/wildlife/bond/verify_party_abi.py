"""Inspect the exact trusted Fabric/Cobblemon provider APIs without running Minecraft."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import subprocess

PINS = {"cobblemon":"77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978",
        "minecraft":"a67d4f4f121e3be617c61c60d728e6ea8a6f9a9771a8072076272b354ba75e96"}


def check(javap, jar, cls, fragments):
    method_text=subprocess.check_output([str(javap),"-p","-classpath",str(jar),cls],text=True)
    if not all(x in method_text for x in fragments):
        raise ValueError("native descriptor differs: "+cls)


def main():
    p=ArgumentParser(description=__doc__)
    for name in ("javap","cobblemon","minecraft"):
        p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args()
    for name,expected in PINS.items():
        if sha256(getattr(a,name).read_bytes()).hexdigest()!=expected:
            raise ValueError("unexpected "+name+" version")
    for cls, methods in {
        "Cobblemon":[" INSTANCE;", " getStorage();"],
        "api.storage.PokemonStoreManager":[" getParty(net.minecraft.class_3222);"],
        "api.storage.party.PlayerPartyStore":[" getPlayerUUID();"],
        "api.storage.party.PartyStore":[" get(int);"],
        "pokemon.Pokemon":[" getOwnerUUID();"," getUuid();"," getSpecies();"],
        "pokemon.Species":[" getResourceIdentifier();"],
    }.items():
        check(a.javap,a.cobblemon,"com.cobblemon.mod.common."+cls,methods)
    for cls,methods in {
        "server.MinecraftServer":[" method_3760();"," method_3828();"," method_3734();"," method_3739();",
                                  " method_3860();"," method_3724();"," method_3819();"],
        "class_3176":[" method_43500();"],
        "class_3324":[" method_14571();"," method_14614();",
                      " method_14569(com.mojang.authlib.GameProfile);"," method_14587(com.mojang.authlib.GameProfile);"],
        "class_2170":[" method_44252(net.minecraft.class_2168, java.lang.String);"],
        "class_3222":[" field_13974;"," field_13987;"],
        "class_1657":[" method_7334();"],
        "class_3244":["class_8609"],
        "class_8609":[" field_45013;"],
        "class_2535":[" method_10756();"," method_10758();"," method_10755();"," method_10771();"],
        "class_1297":[" method_5667();"," method_5752();"," method_5780(java.lang.String);"," method_5738(java.lang.String);"," method_5805();"],
        "class_3225":[" method_14257();"],
        "class_1934":[" method_8379();"],
        "class_1255":[" method_18854();"],
    }.items():
        check(a.javap,a.minecraft,"net.minecraft."+cls,methods)
    print("Exact Cobblemon owner/party/identifier and intermediary player/channel ABI verified; no runtime claim.")


if __name__=="__main__":
    main()
