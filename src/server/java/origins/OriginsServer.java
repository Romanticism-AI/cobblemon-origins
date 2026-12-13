package origins;

import net.fabricmc.api.DedicatedServerModInitializer;

public final class OriginsServer implements DedicatedServerModInitializer {
    @Override public void onInitializeServer() {
        System.out.println("ORIGINS server loaded");
    }
}
