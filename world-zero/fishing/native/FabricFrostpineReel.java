package origins.fishing;

import java.lang.reflect.Field;
import java.util.Objects;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.class_1268; // Hand
import net.minecraft.class_1271; // TypedActionResult
import net.minecraft.class_1536; // FishingBobberEntity
import net.minecraft.class_1657; // PlayerEntity
import net.minecraft.class_1799; // ItemStack
import net.minecraft.class_1802; // Items
import net.minecraft.class_1937; // World
import net.minecraft.class_2338; // BlockPos
import net.minecraft.class_2535; // ClientConnection
import net.minecraft.class_3218; // ServerWorld
import net.minecraft.class_3222; // ServerPlayerEntity
import net.minecraft.class_7923; // Registries
import net.minecraft.class_8609; // ServerCommonNetworkHandler

/** Exact 1.21.1 intermediary callback, intentionally not registered or packaged as a mod. */
public final class FabricFrostpineReel implements UseItemCallback {
    public interface PrivateAuthority {
        /** A future native host verifies explicit private arming, the proved build/site,
         * the admitted live Articuno seat and reviewed bank stance. No packet/tag authority. */
        boolean allows(class_3222 player, class_3218 world, class_1536 bobber);
    }
    private final PrivateAuthority authority;
    private final Field connection;
    private final FrostpineReelGate gate = new FrostpineReelGate();

    private FabricFrostpineReel(PrivateAuthority authority, Field connection) {
        this.authority = authority;
        this.connection = connection;
    }

    /** Returns an inert test candidate. Does not register it in Fabric EVENT or enable anything. */
    public static UseItemCallback candidateOnly(boolean explicitlyArmed, PrivateAuthority authority)
            throws ReflectiveOperationException {
        if (!explicitlyArmed) return (player, world, hand) -> class_1271.method_22430(player.method_5998(hand));
        Objects.requireNonNull(authority);
        return new FabricFrostpineReel(authority, exactConnectionField());
    }

    static Field exactConnectionField() throws ReflectiveOperationException {
        Field channel = class_8609.class.getDeclaredField("field_45013");
        if (channel.getType()!=class_2535.class || !channel.trySetAccessible())
            throw new IllegalStateException("exact native play channel unavailable");
        return channel;
    }

    static boolean onAuthenticatedAdventure(Field connection, class_3222 player, class_3218 level) throws IllegalAccessException {
        var server = level.method_8503();
        if (!server.method_18854() || !server.method_3860() || !server.method_3828()
                || !player.method_5805() || player.field_13974.method_14257().method_8379()!=2) return false;
        var channel = (class_2535)connection.get(player.field_13987);
        return channel!=null && !channel.method_10756() && channel.method_10758();
    }

    static boolean stillWater(class_3218 level, FrostpineReelGate.Cell at) {
        var chunk = level.method_14178().method_21730(at.x()>>4,at.z()>>4);
        if (chunk==null) return false; // Do not request a ticket or load/generate a chunk.
        var state = chunk.method_8320(new class_2338(at.x(),at.y(),at.z()));
        var blockId = class_7923.field_41175.method_10221(state.method_26204());
        return blockId!=null && "minecraft:water".equals(blockId.toString()) && state.method_26227().method_15771();
    }

    @Override
    public class_1271<class_1799> interact(class_1657 actor, class_1937 world, class_1268 hand) {
        var stack = actor.method_5998(hand);
        var pass = class_1271.method_22430(stack);
        if (!(actor instanceof class_3222 player) || !(world instanceof class_3218 level)
                || player.method_37908()!=level || !level.method_27983().equals(class_1937.field_25179)
                || !stack.method_31574(class_1802.field_8378)) return pass;
        FrostpineReelGate.Decision decision;
        var hook = player.field_7513; // An actual existing float distinguishes reel from cast.
        try {
            if (hook==null || hook.method_37908()!=level || hook.method_31481()
                    || hook.method_6947()!=player || hook.method_26957()!=null || !hook.method_5799())
                return pass;
            var cell = new FrostpineReelGate.Cell((int)Math.floor(hook.method_23317()),
                (int)Math.floor(hook.method_23318()),(int)Math.floor(hook.method_23321()));
            if (!FrostpineReelGate.POOL.contains(cell) || !onAuthenticatedAdventure(connection,player,level)
                    || !FrostpineReelGate.POOL.stream().allMatch(p -> stillWater(level,p))
                    || !authority.allows(player,level,hook) || player.field_7513!=hook
                    || player.method_5998(hand)!=stack || hook.method_6947()!=player
                    || hook.method_31481() || hook.method_26957()!=null) return pass;
            var accepted = gate.evaluate(new FrostpineReelGate.Reel(true,true,true,true,true,true,true,true,
                true,cell,hook,hook.method_5667()), FrostpineNativeBite.readCurrent(player,hook));
            // Remains a no-loot suppression-only trial. Native bite state must not authorize a catch.
            decision = accepted.action();
        } catch (IllegalAccessException | RuntimeException | LinkageError unavailable) {
            return pass; // Scope not proved: nothing is intercepted, including other anglers.
        }
        if (decision==FrostpineReelGate.Decision.PASS) return pass;
        if (decision==FrostpineReelGate.Decision.CANCEL_AND_DISCARD) {
            try {
                hook.method_31472(); // Vanilla Entity.discard; does not call FishingBobberEntity.use.
            } catch (RuntimeException | LinkageError failedDiscard) {
                // A scoped reel was already accepted. Never fall back to vanilla loot for this click.
            }
        }
        return class_1271.method_22431(stack); // Cancel this server item use; never run vanilla retrieval.
    }
}
