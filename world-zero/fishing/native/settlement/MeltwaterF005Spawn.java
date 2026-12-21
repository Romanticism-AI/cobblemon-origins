package origins.fishing;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Species;
import static origins.fishing.FrostpinePsyduckReadiness.*;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.class_1297;
import net.minecraft.class_1536;
import net.minecraft.class_238;
import net.minecraft.class_2960;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Unregistered exact one-site native provider, no filesystem, tickets or player mutations. */
final class MeltwaterF005Spawn {
    private static final class_238 OCCUPANCY=new class_238(X-LOCAL,Y-2,Z-LOCAL,X+LOCAL,Y+3,Z+LOCAL);
    private static final class_2960 ID=class_2960.method_60655("cobblemon","psyduck");
    private final PrivateMeltwaterLeaseService durable;
    private final class_3218 exactWorld;
    private static final String WET_SCOPE="8946297f5d1d348ba708e866f9e6314e3ad6fc128cba5726bc8bdd486bbee994";
    interface TerminalAuthority {
        boolean independentlySettledTerminal(class_3218 world,PokemonEntity entity,UUID exact);
        default boolean verifiedWetScope(class_3218 world,String digest){return false;}
        // Memory-only, independently durable opportunity seal; after restart an unresolved
        // old spawn attempt is never inferred finished from an unloaded/absent entity.
        default boolean noUnsettledPriorAttempt(class_3218 world,String digest,long worldTick){return false;}
        default boolean reservedOpportunity(class_3218 world,String digest,UUID bobber,long worldTick){return false;}
        default void publishVerifiedSpawn(class_3218 world,UUID opportunity,UUID entity,long worldTick){}
        default void publishKnownEmpty(class_3218 world,UUID opportunity,long worldTick){}
        default void publishObservedTerminal(class_3218 world,UUID opportunity,PokemonEntity entity,long worldTick){}
    }
    private final MeltwaterSpawnPace pace;
    private final TerminalAuthority terminals;
    // One outstanding encounter per provider lifetime. Local query also rejects an existing
    // specimen from a prior runtime. No queue, callback, kill/drop, or respawn mechanism.
    private volatile UUID retained;
    private UUID retainedOpportunity;
    private boolean inserting;
    private boolean burned;
    private MeltwaterF005Spawn(PrivateMeltwaterLeaseService durable,class_3218 world,TerminalAuthority terminals) {
        this.durable=durable; this.exactWorld=world;this.terminals=terminals;this.pace=terminals==null?null:new MeltwaterSpawnPace();
    }
    static MeltwaterF005Spawn candidateOnly(boolean enabled,PrivateMeltwaterLeaseService durable,class_3218 world) {
        return enabled?new MeltwaterF005Spawn(Objects.requireNonNull(durable),Objects.requireNonNull(world),null):null;
    }
    static MeltwaterF005Spawn pacedCandidateOnly(boolean enabled,PrivateMeltwaterLeaseService durable,class_3218 world,TerminalAuthority terminals){
        return enabled?new MeltwaterF005Spawn(Objects.requireNonNull(durable),Objects.requireNonNull(world),Objects.requireNonNull(terminals)):null;
    }
    boolean available(class_3218 world) {
        try { return world==exactWorld&&world.method_8503().method_18854()&&!inserting&&(pace==null?!burned:terminals.verifiedWetScope(world,WET_SCOPE)&&pace.available(world.method_8510())&&terminals.noUnsettledPriorAttempt(world,WET_SCOPE,world.method_8510())); }
        catch(RuntimeException | LinkageError unavailable){return false;}
    }
    UUID retainedSpecimen() { return retained; }
    boolean pacedPolicy(){return pace!=null;}

    void accept(F005ManagedHandoff.Offer offer) {
        if(offer==null||!exactWorld.method_8503().method_18854()||!available(exactWorld)) return;
        var k=offer.key();
        if(k.world()!=exactWorld||!(k.player() instanceof class_3222 owner)
            ||!(k.hook() instanceof class_1536 original)||!sameFrame(k,owner,original)) return;
        if(pace!=null&&!terminals.reservedOpportunity(exactWorld,WET_SCOPE,k.bobber(),exactWorld.method_8510()))return;
        if(!offer.consume()||!durable.claimNativeSpawn(offer.lease(),k)) return;
        if(pace!=null){if(!pace.begin(k.bobber(),exactWorld.method_8510()))return;}else burned=true;
        inserting=true;
        PokemonEntity specimen=null;
        boolean verified=false;
        try {
            if(!FrostpinePsyduckReadiness.placementStillClear(exactWorld)) return;
            var species=PokemonSpecies.getByIdentifier(ID);
            if(species==null||!ID.equals(species.getResourceIdentifier())) return;
            var canonical=species.getStandardForm();
            if(canonical==null||canonical.getSpecies()!=species) return;
            specimen=PokemonProperties.Companion.parse("cobblemon:psyduck level=3 uncatchable").createEntity(exactWorld);
            specimen.method_5814(X,Y,Z);
            var uuid=specimen.method_5667();
            if(uuid==null||uuid.equals(k.actor())||uuid.equals(k.bobber())
                ||exactWorld.method_14190(uuid)!=null||!identity(specimen,species)
                ||!contained(specimen.method_5829())||!sameFrame(k,owner,original)
                ||!FrostpinePsyduckReadiness.placementStillClear(exactWorld)
                ||!exactWorld.method_8587(specimen,specimen.method_5829())) return;
            if(!offer.current()||!durable.stillClaimedForSpawn(offer.lease(),k)||!exactWorld.method_8649(specimen)) return;
            var found=exactWorld.method_8333(null,OCCUPANCY,e->e instanceof PokemonEntity&&!e.method_31481());
            if(exactWorld.method_14190(uuid)!=specimen||found.size()!=1||found.getFirst()!=specimen
                ||!identity(specimen,species)||!contained(specimen.method_5829())) return;
            retained=uuid;
            if(pace!=null){pace.spawned(uuid);retainedOpportunity=k.bobber();}
            verified=true;
            if(pace!=null)terminals.publishVerifiedSpawn(exactWorld,k.bobber(),uuid,exactWorld.method_8510());
        } catch(RuntimeException | LinkageError unavailable) {
            // Uncertain native join still burns the offer. Only this constructed entity may be discarded.
        } finally {
            boolean exactEmpty=specimen==null;
            try {
                if(specimen!=null&&!verified){if(!specimen.method_31481())specimen.method_31472();exactEmpty=specimen.method_31481()&&exactWorld.method_14190(specimen.method_5667())==null;}
            } finally { inserting=false;if(pace!=null&&!verified){pace.finishEmpty(exactEmpty);if(exactEmpty)terminals.publishKnownEmpty(exactWorld,k.bobber(),exactWorld.method_8510());} }
        }
    }

    /** Requires independently observed terminal event, not entity absence/unload. */
    boolean settledTerminal(PokemonEntity entity){
        if(pace==null||terminals==null||entity==null||!exactWorld.method_8503().method_18854()||inserting||retained==null||!retained.equals(entity.method_5667())||entity.method_37908()!=exactWorld||!entity.method_31481())return false;
        var reason=entity.method_35049();if(reason!=class_1297.class_5529.field_26998&&reason!=class_1297.class_5529.field_26999)return false;
        Object lookup=exactWorld.method_14190(retained);if(lookup!=null&&lookup!=entity)return false;
        try { if(!terminals.verifiedWetScope(exactWorld,WET_SCOPE))return false;
            terminals.publishObservedTerminal(exactWorld,retainedOpportunity,entity,exactWorld.method_8510());
            if(!terminals.independentlySettledTerminal(exactWorld,entity,retained)||!pace.terminal(retained,exactWorld.method_8510(),true))return false; }
        catch(RuntimeException | LinkageError unavailable){return false;}
        retained=null;retainedOpportunity=null;return true;
    }

    private boolean sameFrame(ReelSettlement.Key k,class_3222 owner,class_1536 original) {
        return k.server()==exactWorld.method_8503()&&k.tick()==exactWorld.method_8503().method_3780()
            &&owner.method_5805()&&owner.method_37908()==exactWorld&&owner.field_7513==null
            &&k.actor().equals(owner.method_5667())&&original.method_37908()==exactWorld
            &&k.bobber().equals(original.method_5667())&&original.method_31481()
            &&original.method_35049()==class_1297.class_5529.field_26999&&original.method_6947()==owner
            &&FrostpineReelGate.POOL.contains(new FrostpineReelGate.Cell((int)Math.floor(original.method_23317()),
                (int)Math.floor(original.method_23318()),(int)Math.floor(original.method_23321())));
    }
    private boolean identity(PokemonEntity e,Species species) {
        var p=e.getPokemon();
        return !e.method_31481()&&e.method_37908()==exactWorld&&p.getSpecies()==species
            &&e.getForm()==species.getStandardForm()&&p.getLevel()==3&&e.isUncatchable()
            &&!e.isBattleClone()&&e.getBattleId()==null&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null
            &&e.method_23317()==X&&e.method_23318()==Y&&e.method_23321()==Z;
    }
    static boolean contained(class_238 b) {
        return b.field_1323>=X-W&&b.field_1320<=X+W&&b.field_1321>=Z-W&&b.field_1324<=Z+W
            &&b.field_1322>=Y&&b.field_1325<=Y+H&&b.field_1320>b.field_1323
            &&b.field_1325>b.field_1322&&b.field_1324>b.field_1321;
    }
}
