package origins.hangingwater.hoothoot;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;

/** Explicit reviewed managed host registration only, no initializer. Historical
 * manually driven cue remains separate. Call only inside its one-shot arm. */
final class HoothootManagedLifecycle {
    private HoothootManagedLifecycle(){}
    static void register(){
        ServerTickEvents.END_WORLD_TICK.register(HangingwaterNativeHoothootCall::managedTick);
        ServerPlayConnectionEvents.DISCONNECT.register(HangingwaterNativeHoothootCall::managedDisconnect);
        ServerEntityEvents.ENTITY_UNLOAD.register(HangingwaterNativeHoothootCall::managedUnload);
        ServerLivingEntityEvents.AFTER_DEATH.register((e,d)->HangingwaterNativeHoothootCall.managedDeath(e));
        ServerLifecycleEvents.SERVER_STOPPING.register(HangingwaterNativeHoothootCall::managedStop);
    }
}
