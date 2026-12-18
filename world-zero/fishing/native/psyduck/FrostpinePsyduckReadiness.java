package origins.fishing;

import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.Objects;
import net.minecraft.class_1536; // FishingBobberEntity
import net.minecraft.class_1937; // World
import net.minecraft.class_2338; // BlockPos
import net.minecraft.class_238;  // Box
import net.minecraft.class_2680; // BlockState
import net.minecraft.class_2960; // Identifier
import net.minecraft.class_3218; // ServerWorld
import net.minecraft.class_3222; // ServerPlayerEntity
import net.minecraft.class_7923; // Registries

/** Read-only unregistered preflight after real authorized reel ingress; no allocation/insertion. */
public final class FrostpinePsyduckReadiness {
    private static final double X=-1286.5, Y=104, Z=-440.5;
    private static final double W=.45, H=1.40, LOCAL=3;
    private static final int[][] NEIGHBORS={{1,0},{-1,0},{0,1},{0,-1}};
    private static final class_2960 F005=class_2960.method_60655("cobblemon","psyduck");
    private final ExactReelAuthority authority;

    public interface ExactReelAuthority {
        /**
         * Read-only trusted host attestation: currently processing a genuine owner rod reel
         * that passed exact authenticated Articuno seat, bank, wet-build and private arming
         * verification. Not a request packet, a bobber tag or a statement from a player.
         */
        boolean currentVerifiedReel(class_3222 player,class_3218 level,class_1536 hook);
    }

    private FrostpinePsyduckReadiness(ExactReelAuthority authority) { this.authority=authority; }

    /** Default unavailable; no Fabric listener, command, constructor or spawning side effect. */
    public static FrostpinePsyduckReadiness candidateOnly(boolean explicitlyArmed, ExactReelAuthority authority) {
        return new FrostpinePsyduckReadiness(explicitlyArmed ? Objects.requireNonNull(authority) : null);
    }

    /** Outcome label for an exact pre-discard read. Never a permission or settled action. */
    public String inspect(class_3222 player,class_3218 world,class_1536 hook) {
        if (authority==null || player==null || world==null || hook==null)
            return PsyduckPlacementGate.Status.AUTHORITY_MISSING.name();
        try {
            if (!world.method_8503().method_18854() || !world.method_8503().method_3828()
                    || !world.method_27983().equals(class_1937.field_25179)
                    || player.method_37908()!=world || player.field_7513!=hook
                    || hook.method_37908()!=world || hook.method_6947()!=player || hook.method_31481()
                    || !authority.currentVerifiedReel(player,world,hook))
                return PsyduckPlacementGate.Status.AUTHORITY_MISSING.name();
            var bite=FrostpineNativeBite.readCurrent(player,hook);
            if (bite!=FrostpineBiteState.READY_TO_REEL) return PsyduckPlacementGate.Status.NO_NATIVE_BITE.name();
            var pos=new FrostpineReelGate.Cell((int)Math.floor(hook.method_23317()),
                (int)Math.floor(hook.method_23318()),(int)Math.floor(hook.method_23321()));
            if (!FrostpineReelGate.POOL.contains(pos))
                return PsyduckPlacementGate.Status.FOOTPRINT_UNVERIFIED.name();
            var species=PokemonSpecies.getByIdentifier(F005);
            var form=species==null ? null : species.getStandardForm();
            var box=form==null ? null : form.getHitbox();
            boolean exact=species!=null && F005.equals(species.getResourceIdentifier())
                && form!=null && form.getSpecies()==species && box!=null;
            if (!exact) return PsyduckPlacementGate.Status.SPECIES_OR_FORM_UNVERIFIED.name();
            if (!geometry(world)) return PsyduckPlacementGate.Status.FOOTPRINT_UNVERIFIED.name();
            var footprint=new class_238(X-W,Y,Z-W,X+W,Y+H,Z+W);
            var local=new class_238(X-LOCAL,Y-2,Z-LOCAL,X+LOCAL,Y+3,Z+LOCAL);
            boolean occupied=!world.method_8333(null,footprint,e->e!=hook && !e.method_31481()).isEmpty();
            boolean pokemon=!world.method_8333(null,local,e->e instanceof PokemonEntity && !e.method_31481()).isEmpty();
            return PsyduckPlacementGate.assess(new PsyduckPlacementGate.Facts(true,bite,true,
                box.comp_2185(),box.comp_2186(),true,occupied,pokemon)).name();
        } catch (RuntimeException | LinkageError unavailable) {
            return PsyduckPlacementGate.Status.AUTHORITY_MISSING.name();
        }
    }

    /** Read-only recheck for a trusted already-settled frame. Not an authorization. */
    static boolean placementStillClear(class_3218 world) {
        if(world==null || !world.method_8503().method_18854()
            || !world.method_27983().equals(class_1937.field_25179) || !geometry(world)) return false;
        var species=PokemonSpecies.getByIdentifier(F005);
        var form=species==null ? null : species.getStandardForm();
        var box=form==null ? null : form.getHitbox();
        if(species==null || !F005.equals(species.getResourceIdentifier()) || form==null
            || form.getSpecies()!=species || box==null || !Float.isFinite(box.comp_2185())
            || !Float.isFinite(box.comp_2186()) || box.comp_2185()<=0 || box.comp_2185()>.90
            || box.comp_2186()<=0 || box.comp_2186()>1.40) return false;
        var footprint=new class_238(X-W,Y,Z-W,X+W,Y+H,Z+W);
        var local=new class_238(X-LOCAL,Y-2,Z-LOCAL,X+LOCAL,Y+3,Z+LOCAL);
        return world.method_8333(null,footprint,e->!e.method_31481()).isEmpty()
            && world.method_8333(null,local,e->e instanceof PokemonEntity&&!e.method_31481()).isEmpty();
    }

    private static class_2680 block(class_3218 world,int x,int y,int z) {
        var chunk=world.method_14178().method_21730(x>>4,z>>4);
        return chunk==null ? null : chunk.method_8320(new class_2338(x,y,z));
    }

    private static boolean is(class_2680 state,String identity) {
        return state!=null && identity.equals(class_7923.field_41175.method_10221(state.method_26204()).toString());
    }

    private static boolean geometry(class_3218 world) {
        // Complete occupancy area every query; no chunk loads or hydrology writes.
        for (int x=((int)Math.floor(X-LOCAL))>>4;x<=((int)Math.floor(X+LOCAL))>>4;x++)
            for (int z=((int)Math.floor(Z-LOCAL))>>4;z<=((int)Math.floor(Z+LOCAL))>>4;z++)
                if (world.method_14178().method_21730(x,z)==null) return false;
        for (var p:FrostpineReelGate.POOL) {
            var source=block(world,p.x(),104,p.z());
            if (!is(source,"minecraft:water") || !source.method_26227().method_15771()
                    || !is(block(world,p.x(),103,p.z()),"minecraft:stone")
                    || !is(block(world,p.x(),105,p.z()),"minecraft:air")
                    || !is(block(world,p.x(),106,p.z()),"minecraft:air")) return false;
            for (var cardinal:NEIGHBORS) {
                int rx=p.x()+cardinal[0], rz=p.z()+cardinal[1];
                if (!FrostpineReelGate.POOL.contains(new FrostpineReelGate.Cell(rx,104,rz))
                        && !is(block(world,rx,104,rz),"minecraft:tuff")) return false;
            }
        }
        return true;
    }
}
