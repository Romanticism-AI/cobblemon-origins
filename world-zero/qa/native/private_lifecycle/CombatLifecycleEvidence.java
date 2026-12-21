package origins.qa.lifecycle;

import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.server.MinecraftServer;

/** Narrow native-only evidence contract. Callback witnesses cannot be used after the exact callback returns. */
public sealed interface CombatLifecycleEvidence permits FabricPrivateLifecycle.CurrentProof,FabricPrivateLifecycle.OffProof {
    boolean isCurrentFactory();
    String geometry();
    default String archive(){return "";}
    boolean boundTo(MinecraftServer server);
    boolean verifyJoin(MinecraftServer server,class_3244 handler,Object exactCallbackWitness,int tick);
    boolean verifyDisconnect(MinecraftServer server,class_3244 handler,Object exactCallbackWitness,int tick);
    boolean current(MinecraftServer server,class_3218 world,class_3222 actor,class_3244 handler,int tick);
    interface Observer {
        void joined(CombatLifecycleEvidence source,MinecraftServer server,class_3244 handler,Object witness,int tick);
        void disconnected(CombatLifecycleEvidence source,MinecraftServer server,class_3244 handler,Object witness,int tick);
    }
}
