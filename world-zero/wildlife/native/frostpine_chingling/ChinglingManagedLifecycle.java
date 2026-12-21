package origins.frostpine.chingling;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;

/** Explicit reviewed managed host registration only, no initializer. Historical
 * manually driven cue remains separate. Call only inside its one-shot arm. */
final class ChinglingManagedLifecycle {
    private ChinglingManagedLifecycle(){}
    static void register(){
        ServerTickEvents.END_WORLD_TICK.register(FrostpineNativeChinglingBell::managedTick);
        ServerPlayConnectionEvents.DISCONNECT.register(FrostpineNativeChinglingBell::managedDisconnect);
        ServerEntityEvents.ENTITY_UNLOAD.register(FrostpineNativeChinglingBell::managedUnload);
        ServerLivingEntityEvents.AFTER_DEATH.register((e,d)->FrostpineNativeChinglingBell.managedDeath(e));
        ServerLifecycleEvents.SERVER_STOPPING.register(FrostpineNativeChinglingBell::managedStop);
    }
}
