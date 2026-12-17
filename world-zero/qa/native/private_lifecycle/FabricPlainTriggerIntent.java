package origins.qa.lifecycle;

import java.util.Objects;
import java.util.Optional;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7472; // Serverbound plain CommandExecutionC2SPacket
import net.minecraft.server.MinecraftServer;
import static origins.qa.lifecycle.ArrivalClassSnapshot.*;
import static origins.qa.lifecycle.PlainTriggerIntent.*;

/** Typed caller draft only, not a registered event, mixin or packet handler. */
final class FabricPlainTriggerIntent {
    interface NativeIngress {
        /**
         * Return an opaque identity for the currently executing, genuine owner
         * packet at method_44356(class_7472), after native queue/validation.
         * Refuse a constructed packet, replay, console, async callback or any
         * other native frame. A future instrumented host owns this authority;
         * packet text/object and an admitted player alone cannot supply it.
         */
        Object exactPlainExecutor(MinecraftServer server,class_3218 world,class_3222 actor,
                                  class_3244 handler,class_7472 packet,int elapsedTick);
    }
    private final MinecraftServer server;
    private final FabricArrivalClassSnapshot profile;
    private final NativeIngress ingress;
    private final PlainTriggerIntent policy=new PlainTriggerIntent();

    private FabricPlainTriggerIntent(MinecraftServer server,FabricArrivalClassSnapshot profile,NativeIngress ingress) {
        this.server=server; this.profile=profile; this.ingress=ingress;
    }
    static FabricPlainTriggerIntent candidateOnly(boolean enabled,MinecraftServer server,
                         FabricArrivalClassSnapshot verifiedProfile,NativeIngress ingress) {
        if(!enabled) return new FabricPlainTriggerIntent(null,null,null);
        return new FabricPlainTriggerIntent(Objects.requireNonNull(server),
            Objects.requireNonNull(verifiedProfile),Objects.requireNonNull(ingress));
    }
    Optional<Intent> inspect(class_3244 handler,class_7472 packet,int elapsedTick,Scope scope) {
        if(ingress==null || handler==null || packet==null || scope==null || !server.method_18854()
                || elapsedTick!=server.method_3780()) return Optional.empty();
        try {
            var actor=handler.method_32311();
            if(actor==null || actor.field_13987!=handler || !(actor.method_37908() instanceof class_3218 world)
                    || world.method_8503()!=server) return Optional.empty();
            var pre=frame(scope,handler,packet,elapsedTick,world,actor);
            if(pre==null) return Optional.empty();
            // Only read the exact command field in the certified scope. Rejected text is not stored, formatted or logged.
            var action=PlainTriggerIntent.classify(packet.comp_808());
            if(action==null) return Optional.empty();
            return policy.accept(action,elapsedTick,pre,frame(scope,handler,packet,elapsedTick,world,actor));
        } catch(RuntimeException | LinkageError unavailable) { return Optional.empty(); }
    }
    private Dispatch frame(Scope scope,class_3244 handler,class_7472 packet,int tick,class_3218 world,class_3222 actor) {
        if(!server.method_18854() || server.method_3780()!=tick || actor.field_13987!=handler
                || handler.method_32311()!=actor || actor.method_37908()!=world || world.method_8503()!=server) return null;
        var execution=ingress.exactPlainExecutor(server,world,actor,handler,packet,tick);
        if(execution==null) return null;
        var snapshot=profile.read(scope,tick,world,actor).orElse(null);
        if(snapshot==null || server.method_3780()!=tick || actor.field_13987!=handler || actor.method_37908()!=world
                || ingress.exactPlainExecutor(server,world,actor,handler,packet,tick)!=execution) return null;
        return new Dispatch(execution,server,world,actor,handler,packet,tick,snapshot.worldTime(),snapshot.session(),scope,true);
    }
}
