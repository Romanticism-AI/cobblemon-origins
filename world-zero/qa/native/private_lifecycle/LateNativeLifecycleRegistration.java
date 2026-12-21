package origins.qa.lifecycle;

import java.io.IOException;
import java.nio.file.Path;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Predicate;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.server.MinecraftServer;

/** Explicit, separate registration boundary. Not a mod entrypoint and never
 * invoked by the OFF stage. Fabric events cannot unregister, so wrappers
 * remain permanently inert after retirement or a partial registration. */
final class LateNativeLifecycleRegistration {
    private static final AtomicBoolean BURNED=new AtomicBoolean(false);
    static final class Fence{
        private final AtomicBoolean active=new AtomicBoolean(false);
        private final AtomicBoolean spent=new AtomicBoolean(false);
        boolean active(){return active.get();}
        void retire(){active.set(false);}
        boolean register(Runnable join,Runnable leave){
            if(join==null||leave==null||!spent.compareAndSet(false,true))return false;
            try{join.run();leave.run();active.set(true);return true;}
            catch(RuntimeException|LinkageError denied){retire();return false;}
        }
    }
    static final class Registered{
        private final FabricPrivateLifecycle.CombatCallbacks callbacks;
        private final Fence fence;
        private final MinecraftServer server;private final LateCommercialOperatorAuthority operator;private final LateWorkshopOperatorAuthority workshop;private final Set<UUID> roster;private final UUID run,world;
        private Registered(FabricPrivateLifecycle.CombatCallbacks c,Fence f,MinecraftServer s,LateCommercialOperatorAuthority o,Set<UUID> r,UUID run,UUID world){
            this(c,f,s,o,null,r,run,world);
        }
        private Registered(FabricPrivateLifecycle.CombatCallbacks c,Fence f,MinecraftServer s,LateCommercialOperatorAuthority o,LateWorkshopOperatorAuthority w,Set<UUID> r,UUID run,UUID world){
            callbacks=c;fence=f;server=s;operator=o;workshop=w;roster=r==null?Set.of():Set.copyOf(r);this.run=run;this.world=world;
        }
        CombatLifecycleEvidence evidence(){return callbacks==null?null:callbacks.evidence();}
        boolean active(){return fence!=null&&fence.active();}
        void retire(){if(fence!=null)fence.retire();}
        /** Read-only registration custody: actual signed roster, loaded native registry and exact same evidence instance. */
        boolean current(MinecraftServer s,CombatLifecycleEvidence exact,int tick){
            if(!active()||server==null||s!=server||operator==null&&workshop==null||exact==null||exact!=evidence()||!s.method_18854()
                ||s.method_3780()!=tick||!exact.isCurrentFactory()||!exact.boundTo(s))return false;
            try{
                boolean scoped=operator!=null
                    ?LateCommercialRehearsalAdmission.ARCHIVE.equals(exact.archive())&&operator.matches(roster,run,world)&&LateCommercialRehearsalAdmission.verifiedLive(operator,s,run,world,tick)
                    :LateWorkshopRehearsalAdmission.ARCHIVE.equals(exact.archive())&&workshop.matches(roster,run,world)&&LateWorkshopRehearsalAdmission.verifiedLive(workshop,s,run,world,tick);
                if(!scoped){retire();return false;}
                return active();
            }catch(RuntimeException|LinkageError denied){retire();return false;}
        }
        UUID savedWorkshopWorld(MinecraftServer s,CombatLifecycleEvidence exact,int tick){
            return workshop!=null&&exact!=null&&LateWorkshopRehearsalAdmission.ARCHIVE.equals(exact.archive())&&current(s,exact,tick)?world:null;
        }
        boolean allows(MinecraftServer s,CombatLifecycleEvidence exact,UUID account,int tick){
            return account!=null&&roster.contains(account)&&current(s,exact,tick);
        }
    }
    /** Real native registration is available only after the exact operator,
     * admitted roster, online-mode server and loaded pack proof have passed.
     * The observer must bind the exact factory evidence, never substitute a
     * client-supplied callback proof. No default key or install action. */
    static Registered register(boolean armed,MinecraftServer s,Path archive,LateCommercialOperatorAuthority operator,
            Set<UUID> roster,UUID run,UUID world,byte[] pseudonymKey,PrivateLifecycle.Sink sink,
            CombatLifecycleEvidence.Observer observer,Predicate<CombatLifecycleEvidence> bindExact)
            throws IOException,ReflectiveOperationException{
        if(!armed)return new Registered(null,null,null,null,null,null,null);
        if(s==null||!s.method_18854()||s.method_3788()!=0||operator==null||observer==null||bindExact==null||BURNED.get())
            throw new IOException("explicit native private lifecycle registration unavailable");
        var cb=FabricPrivateLifecycle.lateCommercialCombatCandidateOnly(true,s,archive,operator,roster,run,world,pseudonymKey,sink,observer);
        if(!BURNED.compareAndSet(false,true)||!bindExact.test(cb.evidence()))
            throw new IOException("native bridge refused exact evidence or previous registration attempt");
        var fence=new Fence();
        boolean ok=fence.register(()->ServerPlayConnectionEvents.JOIN.register((handler,sender,server)->{
                if(fence.active()&&server==s&&s.method_18854())cb.lifecycle().join().onPlayReady(handler,sender,server);
            }),()->ServerPlayConnectionEvents.DISCONNECT.register((handler,server)->{
                if(fence.active()&&server==s&&s.method_18854())cb.lifecycle().disconnect().onPlayDisconnect(handler,server);
            }));
        if(!ok)throw new IOException("partial registration held inert; no retry in this JVM");
        return new Registered(cb,fence,s,operator,roster,run,world);
    }
    static Registered registerWorkshop(boolean armed,MinecraftServer s,Path archive,LateWorkshopOperatorAuthority operator,
            Set<UUID> roster,UUID run,UUID world,byte[] pseudonymKey,PrivateLifecycle.Sink sink,
            CombatLifecycleEvidence.Observer observer,Predicate<CombatLifecycleEvidence> bindExact)
            throws IOException,ReflectiveOperationException{
        if(!armed)return new Registered(null,null,null,null,null,null,null);
        if(s==null||!s.method_18854()||s.method_3788()!=0||operator==null||observer==null||bindExact==null||BURNED.get())
            throw new IOException("explicit native 32 lifecycle registration unavailable");
        var cb=FabricPrivateLifecycle.lateWorkshopCombatCandidateOnly(true,s,archive,operator,roster,run,world,pseudonymKey,sink,observer);
        if(!BURNED.compareAndSet(false,true)||!bindExact.test(cb.evidence()))throw new IOException("32 evidence binding refused or prior attempt");
        var fence=new Fence();
        boolean ok=fence.register(()->ServerPlayConnectionEvents.JOIN.register((handler,sender,server)->{
                if(fence.active()&&server==s&&s.method_18854())cb.lifecycle().join().onPlayReady(handler,sender,server);
            }),()->ServerPlayConnectionEvents.DISCONNECT.register((handler,server)->{
                if(fence.active()&&server==s&&s.method_18854())cb.lifecycle().disconnect().onPlayDisconnect(handler,server);
            }));
        if(!ok)throw new IOException("partial 32 registration held inert; no retry");
        return new Registered(cb,fence,s,null,operator,roster,run,world);
    }
}
