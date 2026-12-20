package origins.partybond.root;

import java.util.Objects;
import java.util.UUID;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1282;
import net.minecraft.class_1297;
import net.minecraft.class_1308;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;

/** Explicit private Warrior callback bank. No activation, status application, damage or scoreboard writer. */
final class PrivateWarriorGuardIngress {
    private static final HunterRegistrationGate<PrivateWarriorGuardIngress> SLOT=new HunterRegistrationGate<>();
    record Binding(MinecraftServer server,class_3218 world,class_3222 warrior,class_3244 connection,
                   class_1308 hostile,Object session,Object authorization,UUID deployment,long generation,int tick){
        HunterRegistrationGate.Lease lease(){return new HunterRegistrationGate.Lease(server,world,warrior,connection,hostile,
                                                                                      session,authorization,generation);}
        boolean same(Binding b){return b!=null&&server==b.server&&world==b.world&&warrior==b.warrior
            &&connection==b.connection&&hostile==b.hostile&&session==b.session&&authorization==b.authorization
            &&Objects.equals(deployment,b.deployment)&&generation==b.generation;}
    }
    record Guard(Object cast,Object session,Object authorization,long hitOrdinal,int sampledTick,
                 boolean currentFrontGuard,boolean ordinaryAuthoredEncounter){}
    interface IndependentAdmission{
        /** External authentication + explicit consent and private deployed build. Not inferred from this callback/score. */
        Binding current(MinecraftServer server,class_3218 world,class_3222 warrior,class_1308 hostile,int tick);
        default void retired(Binding former){}
    }
    @FunctionalInterface interface ReadOnlyGuard{
        /** Independent confirmed canonical Warrior action and exact PvE opponent. No writes or grants. */
        Guard current(Binding binding,class_1282 source,int tick);
    }
    @FunctionalInterface interface AuditSink{
        /** Memory-only receipt sink (not an ability writer). Must never write HP, stats, status, ledger or world. */
        void observed(Binding binding,WarriorGuardHitCorrelation.Receipt receipt);
    }
    private final Binding binding;
    private final IndependentAdmission independent;
    private final ReadOnlyGuard guard;
    private final AuditSink audit;
    private final WarriorGuardHitCorrelation correlation=new WarriorGuardHitCorrelation();
    private boolean checking,handling;
    private volatile boolean closed;
    private PrivateWarriorGuardIngress(Binding b,IndependentAdmission i,ReadOnlyGuard g,AuditSink a){
        binding=b;independent=i;guard=g;audit=a;
    }
    static PrivateWarriorGuardIngress arm(boolean requested,MinecraftServer server,class_3218 world,class_3222 warrior,class_1308 hostile,
                                         IndependentAdmission independent,ReadOnlyGuard guard,AuditSink audit){
        if(!requested||server==null||world==null||warrior==null||hostile==null||!server.method_18854()||independent==null
            ||guard==null||audit==null||(Object)independent==guard||!SLOT.free())return null;
        try{
            var connection=warrior.field_13987;
            int tick=server.method_3780();
            if(!exact(server,world,warrior,connection,hostile)||!pinnedVersions())return null;
            var b=independent.current(server,world,warrior,hostile,tick);
            if(b==null||b.server!=server||b.world!=world||b.warrior!=warrior||b.connection!=connection||b.hostile!=hostile
                ||b.tick!=tick||b.deployment==null||b.deployment.equals(new UUID(0,0))||!b.lease().valid())return null;
            var candidate=new PrivateWarriorGuardIngress(b,independent,guard,audit);
            return SLOT.arm(b.lease(),candidate,candidate::valid,PrivateWarriorGuardIngress::register)?candidate:null;
        }catch(RuntimeException|LinkageError ignored){return null;}
    }
    private static void register(){
        ServerLivingEntityEvents.ALLOW_DAMAGE.register(PrivateWarriorGuardIngress::before);
        ServerLivingEntityEvents.AFTER_DAMAGE.register(PrivateWarriorGuardIngress::after);
        ServerLivingEntityEvents.AFTER_DEATH.register((e,d)->died(e));
        ServerEntityEvents.ENTITY_UNLOAD.register(PrivateWarriorGuardIngress::unload);
        ServerPlayConnectionEvents.DISCONNECT.register(PrivateWarriorGuardIngress::disconnect);
        ServerLifecycleEvents.SERVER_STOPPING.register(PrivateWarriorGuardIngress::stop);
        ServerTickEvents.END_SERVER_TICK.register(PrivateWarriorGuardIngress::end);
    }
    private static boolean pinnedVersions(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String version){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->version.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean exact(MinecraftServer s,class_3218 w,class_3222 p,class_3244 h,class_1308 enemy){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||w.method_8503()!=s||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179))
            return false;
        var cfg=d.method_16705();
        if(!cfg.field_16813||!cfg.field_39018||!cfg.field_16805||cfg.field_16818||cfg.field_16819||cfg.field_16806
            ||cfg.field_44985||!"127.0.0.1".equals(cfg.field_16829)||!"127.0.0.1".equals(s.method_3819()))return false;
        var mgr=s.method_3760();var profile=p.method_7334();
        if(!mgr.method_14614()||profile==null||!p.method_5667().equals(profile.getId())||!mgr.method_14587(profile)
            ||mgr.method_14569(profile)||mgr.method_14602(p.method_5667())!=p||p.method_37908()!=w||!p.method_5805()
            ||p.method_31481()||h==null||p.field_13987!=h||h.method_32311()!=p||p.field_13974.method_14257()!=class_1934.field_9216
            ||enemy.method_37908()!=w||!enemy.method_5805()||enemy.method_31481()||w.method_14190(enemy.method_5667())!=enemy)
            return false;
        var board=s.method_3845();
        var objective=board.method_1170("owzp_class");
        if(objective==null)return false;
        var score=board.method_55430(p,objective); // read-only; never get-or-create
        return score!=null&&score.method_55397()==1;
    }
    private boolean valid(){
        var b=binding;var s=b.server;
        if(closed||checking||!s.method_18854())return false;
        checking=true;
        try{
            int t=s.method_3780();
            if(!exact(s,b.world,b.warrior,b.connection,b.hostile))return false;
            var current=independent.current(s,b.world,b.warrior,b.hostile,t);
            return b.same(current)&&current.tick==t&&s.method_3780()==t&&exact(s,b.world,b.warrior,b.connection,b.hostile);
        }catch(RuntimeException|LinkageError denied){return false;}
        finally{checking=false;}
    }
    private boolean live(){
        if(!binding.server.method_18854()||!SLOT.owns(this))return false;
        if(valid()&&SLOT.owns(this))return true;
        retire(SLOT.retire(this));return false;
    }
    private WarriorGuardHitCorrelation.Scope scope(class_1282 x,int tick){
        var b=binding;
        if(x==null||!x.method_49708(class_8111.field_42360)||x.method_5529()!=b.hostile||x.method_5526()!=b.hostile
            ||!b.warrior.method_24828()||!live())return null;
        var q=b.warrior.method_19538();var e=b.hostile.method_19538();
        double angle=WarriorGuardHitCorrelation.angle(b.warrior.method_36454(),e.field_1352-q.field_1352,e.field_1350-q.field_1350);
        if(!Double.isFinite(angle)||angle>55)return null;
        var a=guard.current(b,x,tick);
        if(a==null||!a.currentFrontGuard||!a.ordinaryAuthoredEncounter||a.cast==null||a.session!=b.session
            ||a.authorization!=b.authorization||a.sampledTick!=tick||a.hitOrdinal<=0||b.server.method_3780()!=tick||!live())return null;
        var q2=b.warrior.method_19538();var e2=b.hostile.method_19538();
        if(!q2.equals(q)||!e2.equals(e)||!b.warrior.method_24828()
            ||angle!=WarriorGuardHitCorrelation.angle(b.warrior.method_36454(),e2.field_1352-q2.field_1352,e2.field_1350-q2.field_1350))
            return null;
        return new WarriorGuardHitCorrelation.Scope(b.server,b.world,b.warrior,b.hostile,x,b.connection,b.session,b.authorization,
                                                    a.cast,a.hitOrdinal,tick,angle,true);
    }
    private static boolean before(class_1309 entity,class_1282 source,float amount){
        var c=SLOT.owner();if(c!=null&&entity==c.binding.warrior)c.pre(source,amount);return true;
    }
    private void pre(class_1282 source,float amount){
        var b=binding;if(!b.server.method_18854())return;
        int t=b.server.method_3780();
        correlation.interferingAllow(t,b.warrior);
        if(handling||checking){correlation.cancel(t);return;}
        handling=true;
        try{
            float hp=b.warrior.method_6032();var p=scope(source,t);
            if(p!=null&&hp==b.warrior.method_6032())correlation.begin(p,hp,amount);
        }catch(RuntimeException|LinkageError denied){correlation.cancel(t);}
        finally{handling=false;}
    }
    private static void after(class_1309 entity,class_1282 source,float base,float taken,boolean blocked){
        var c=SLOT.owner();if(c!=null&&entity==c.binding.warrior)c.post(source,base,taken,blocked);
    }
    private void post(class_1282 source,float base,float taken,boolean blocked){
        var b=binding;if(!b.server.method_18854())return;
        int t=b.server.method_3780();
        if(handling||checking){correlation.cancel(t);return;}
        if(!correlation.expected(t,b.warrior,source))return;
        handling=true;
        try{
            float hp=b.warrior.method_6032();var p=scope(source,t);
            var r=correlation.finish(t,b.warrior,source,hp==b.warrior.method_6032()?p:null,hp,base,taken,blocked);
            if(r!=null&&hp==b.warrior.method_6032()&&SLOT.owns(this))audit.observed(b,r);
        }catch(RuntimeException|LinkageError denied){correlation.cancel(t);}
        finally{handling=false;}
    }
    private static void died(class_1309 e){
        var c=SLOT.owner();if(c!=null&&(e==c.binding.warrior||e==c.binding.hostile))retire(SLOT.retire(c));
    }
    private static void unload(class_1297 e,class_3218 w){retire(SLOT.leaveWorld(w,e));}
    private static void disconnect(class_3244 handler,MinecraftServer s){retire(SLOT.disconnect(s,handler));}
    private static void stop(MinecraftServer s){retire(SLOT.stop(s));}
    private static void end(MinecraftServer s){
        var c=SLOT.owner();if(c!=null&&c.binding.server==s)c.live();
    }
    void disarm(){retire(SLOT.retire(this));}
    private static void retire(PrivateWarriorGuardIngress c){
        if(c==null)return;
        // Slot removed first. Off-thread supervisor receives no mutable game view.
        c.closed=true;c.correlation.close();
        try{c.independent.retired(c.binding);}catch(RuntimeException|LinkageError ignored){}
    }
}
