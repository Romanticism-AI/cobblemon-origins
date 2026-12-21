package origins.frostpine.cleffa;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;

/** Explicit reviewed managed host registration only, no initializer. Historical
 * manually driven cue remains separate. Call only inside its one-shot arm. */
final class CleffaManagedLifecycle {
    private CleffaManagedLifecycle(){}
    static void register(){
        ServerTickEvents.END_WORLD_TICK.register(FrostpineNativeCleffaGlints::managedTick);
        ServerPlayConnectionEvents.DISCONNECT.register(FrostpineNativeCleffaGlints::managedDisconnect);
        ServerEntityEvents.ENTITY_UNLOAD.register(FrostpineNativeCleffaGlints::managedUnload);
        ServerLivingEntityEvents.AFTER_DEATH.register((e,d)->FrostpineNativeCleffaGlints.managedDeath(e));
        ServerLifecycleEvents.SERVER_STOPPING.register(FrostpineNativeCleffaGlints::managedStop);
    }
}
