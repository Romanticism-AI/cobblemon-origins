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
    // One outstanding encounter per provider lifetime. Local query also rejects an existing
    // specimen from a prior runtime. No queue, callback, kill/drop, or respawn mechanism.
    private volatile UUID retained;
    private boolean inserting;
    private boolean burned;
    private MeltwaterF005Spawn(PrivateMeltwaterLeaseService durable,class_3218 world) {
        this.durable=durable; this.exactWorld=world;
    }
    static MeltwaterF005Spawn candidateOnly(boolean enabled,PrivateMeltwaterLeaseService durable,class_3218 world) {
        return enabled?new MeltwaterF005Spawn(Objects.requireNonNull(durable),Objects.requireNonNull(world)):null;
    }
    boolean available(class_3218 world) {
        return world==exactWorld&&world.method_8503().method_18854()&&!burned&&!inserting;
    }
    UUID retainedSpecimen() { return retained; }

    void accept(F005ManagedHandoff.Offer offer) {
        if(offer==null||!exactWorld.method_8503().method_18854()||inserting||burned) return;
        var k=offer.key();
        if(k.world()!=exactWorld||!(k.player() instanceof class_3222 owner)
            ||!(k.hook() instanceof class_1536 original)||!sameFrame(k,owner,original)) return;
        if(!offer.consume()||!durable.claimNativeSpawn(offer.lease(),k)) return;
        burned=true;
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
            verified=true;
        } catch(RuntimeException | LinkageError unavailable) {
            // Uncertain native join still burns the offer. Only this constructed entity may be discarded.
        } finally {
            try {
                if(specimen!=null&&!verified&&!specimen.method_31481()) specimen.method_31472();
            } finally { inserting=false; }
        }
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
