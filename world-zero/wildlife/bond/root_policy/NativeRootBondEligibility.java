package origins.partybond.root;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Objects;
import java.util.UUID;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;

/** Exact native ownership read, OFF/unregistered. No entry point, binding, effect or reward. */
final class NativeRootBondEligibility {
    private static final String NATIVE_PIN="77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";
    interface PrivateAdmission {
        /** Trusted server-owned identity of already admitted authenticated session with loaded actual party.
         * Return same opaque object only while effective ownership policy, player and session remain current. */
        Object current(MinecraftServer server,class_3218 world,class_3222 owner,int currentTick);
    }
    private final MinecraftServer instance;
    private final PrivateAdmission authority;
    private final RootBondPolicy policy;
    private NativeRootBondEligibility(MinecraftServer instance,PrivateAdmission authority,RootBondPolicy policy) {
        this.instance=instance; this.authority=authority; this.policy=policy;
    }
    static NativeRootBondEligibility candidateOnly(boolean armed,MinecraftServer server,Path manifest,
            PrivateAdmission admission) throws IOException {
        if(!armed) return new NativeRootBondEligibility(null,null,null);
        Objects.requireNonNull(server); Objects.requireNonNull(admission);
        try {
            var loader=FabricLoader.getInstance();
            var cobblemon=loader.getModContainer("cobblemon").orElseThrow();
            var paths=cobblemon.getOrigin().getPaths();
            if(!"intermediary".equals(loader.getMappingResolver().getCurrentRuntimeNamespace()) || paths.size()!=1
                || !NATIVE_PIN.equals(RootBondPolicy.digest(paths.getFirst()))) throw new IOException("unexpected native origin");
            return new NativeRootBondEligibility(server,admission,RootBondPolicy.readExact(manifest));
        } catch(RuntimeException | LinkageError unavailable) { throw new IOException("unverified private native source"); }
    }
    record Observation(Decision decision, PlayerClass role, Read ownership) {}
    private static Observation unavailable(Reason reason) { return new Observation(denied(reason),null,null); }
    Decision inspect(class_3218 world,class_3222 owner,int tick,UUID pokemonId) {
        return observe(world,owner,tick,pokemonId).decision();
    }
    // Internal native refs, never copied from an external receipt or client packet.
    Observation observe(class_3218 world,class_3222 owner,int tick,UUID pokemonId) {
        if(authority==null) return unavailable(Reason.OFF);
        if(pokemonId==null) return unavailable(Reason.NATIVE_OWNERSHIP_UNVERIFIED);
        try {
            var s1=session(world,owner,tick);
            if(s1==null) return unavailable(Reason.PRIVATE_SESSION_MISSING);
            var before=read(world,owner,tick,pokemonId,s1);
            if(before==null) return unavailable(Reason.NATIVE_OWNERSHIP_UNVERIFIED);
            var sb=world.method_8428();
            var key=sb.method_1170("owzp_class");
            var row=key==null?null:sb.method_55430(owner,key);
            var role=PlayerClass.forCanonicalScore(row==null?0:row.method_55397());
            var s2=session(world,owner,tick);
            var after=s2==s1?read(world,owner,tick,pokemonId,s2):null;
            var decision=policy.assess(role,tick,pokemonId,before,session(world,owner,tick)==s1?after:null);
            return new Observation(decision,role,decision.reason()==Reason.BASE_ELIGIBLE?before:null);
        } catch(RuntimeException | LinkageError unavailable) { return unavailable(Reason.NATIVE_OWNERSHIP_UNVERIFIED); }
    }
    private Object session(class_3218 world,class_3222 owner,int tick) {
        if(world==null || owner==null || world.method_8503()!=instance || !instance.method_18854()
                || !instance.method_3860() || !instance.method_3828() || !instance.method_43500()
                || instance.method_3724() || instance.method_3780()!=tick || owner.method_37908()!=world
                || !world.method_27983().equals(class_1937.field_25179) || owner.method_31481() || !owner.method_5805()
                || owner.field_13987==null || owner.field_13987.method_32311()!=owner
                || instance.method_3760().method_14602(owner.method_5667())!=owner) return null;
        return authority.current(instance,world,owner,tick);
    }
    private Read read(class_3218 world,class_3222 owner,int tick,UUID wanted,Object session) {
        var party=Cobblemon.INSTANCE.getStorage().getParty(owner);
        if(party==null || !owner.method_5667().equals(party.getPlayerUUID())) return null;
        Pokemon found=null;
        for(int i=0;i<6;i++) {
            var at=party.get(i);
            if(at!=null && wanted.equals(at.getUuid())) {
                if(found!=null) return null; // ambiguous native membership
                found=at;
            }
        }
        if(found==null) return null;
        var species=found.getSpecies();
        var form=found.getForm();
        var id=species==null?null:species.getResourceIdentifier();
        boolean resolved=id!=null && PokemonSpecies.getByIdentifier(id)==species;
        boolean root=resolved && form!=null && species.getPreEvolution()==null
            && form.getPreEvolution()==null && found.getPreEvolution()==null;
        return new Read(instance,world,owner,session,party,found,tick,owner.method_5667(),party.getPlayerUUID(),
            found.getOwnerUUID(),found.getUuid(),id==null?null:id.toString(),resolved,
            resolved && form!=null && species.getStandardForm()==form && form.getSpecies()==species,
            root,!found.isBattleClone() && !found.isUncatchable());
    }

 Read correctedOwned(class_3218 world,class_3222 owner,int tick,UUID pokemonId){if(authority==null||pokemonId==null)return null;try{var nativeSession=session(world,owner,tick);if(nativeSession==null)return null;var first=read(world,owner,tick,pokemonId,nativeSession);var again=session(world,owner,tick);var second=again==nativeSession?read(world,owner,tick,pokemonId,again):null;return session(world,owner,tick)==nativeSession&&policy.assess(null,tick,pokemonId,first,second).reason()==Reason.BASE_ELIGIBLE?first:null;}catch(RuntimeException|LinkageError e){return null;}}
}
