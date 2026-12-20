package origins.partybond.root;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Objects;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1282;
import net.minecraft.class_1297;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PidgeyKeenEye.Rules;

/** Explicit private supervisor boundary, not a mod initializer or login issuer. */
final class PrivateHunterDamageHost {
    private static final HunterRegistrationGate<PrivateHunterDamageHost> SLOT=new HunterRegistrationGate<>();
    private static final AtomicBoolean PREPARING=new AtomicBoolean();

    /** The independent provider attests actual private admission and this target's lifecycle.
     * The generation increases in this JVM even after reconnects/server replacement. The
     * sampled tick is current, unlike the identity-stable session and authorization.
     */
    record Admitted(MinecraftServer server,class_3218 world,class_3222 actor,class_3244 connection,
                    PokemonEntity target,Pokemon exactPokemon,Object nativeSession,Object authorization,UUID deployment,
                    long generation,int sampledTick) {
        boolean sameLease(Admitted other){
            return other!=null&&server==other.server&&world==other.world&&actor==other.actor&&connection==other.connection
                &&target==other.target&&exactPokemon==other.exactPokemon&&nativeSession==other.nativeSession&&authorization==other.authorization
                &&Objects.equals(deployment,other.deployment)&&generation==other.generation;
        }
        HunterRegistrationGate.Lease lease(){
            return new HunterRegistrationGate.Lease(server,world,actor,connection,target,nativeSession,authorization,generation);
        }
    }
    @FunctionalInterface interface IndependentAdmission {
        /** No boot ticket, whitelist entry, UUID, client packet, configuration flag or event
         * receipt establishes this. Require separately verified current native authenticated
         * login, private opt-in, reviewed deployment, and exact admitted actor/target scope.
         * Server thread; memory-only/read-only. Return null when any witness is stale.
         */
        Admitted current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity target,int tick);
        /** Exact terminal notice after the static slot has been removed; provider may
         * revoke only that immutable grant, without native reads, even off thread. */
        default void retired(Admitted exactFormerBinding){}
    }

    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 actor;
    private final class_3244 handler;
    private final PokemonEntity target;
    private final IndependentAdmission independent;
    private final NativeHunterDamageIngress.TrustedHost trusted;
    private final Admitted binding;
    private final NativeHunterDamageIngress ingress;
    private boolean checking;

    private PrivateHunterDamageHost(Admitted lease,IndependentAdmission independent,NativeHunterDamageIngress.TrustedHost trusted,
                                    Rules rules,Path manifest,Path catalog)throws IOException{
        this.binding=lease;this.server=lease.server();this.world=lease.world();this.actor=lease.actor();
        this.handler=lease.connection();this.target=lease.target();this.independent=independent;this.trusted=trusted;
        this.ingress=NativeHunterDamageIngress.candidateOnly(true,server,actor.method_5667(),rules,manifest,catalog,new ScopedTrusted());
    }

    /** Called explicitly by a trusted supervisor on the native server thread after actual admission. */
    static PrivateHunterDamageHost arm(boolean requested,MinecraftServer server,class_3218 world,class_3222 actor,
            PokemonEntity target,Rules rules,Path manifest,Path catalog,IndependentAdmission independent,
            NativeHunterDamageIngress.TrustedHost trusted)throws IOException {
        if(!requested||server==null||!server.method_18854()||!SLOT.free()||independent==null||trusted==null
            ||(Object)independent==trusted||world==null||actor==null||target==null||rules==null||!rules.valid()
            ||manifest==null||catalog==null)return null;
        if(!PREPARING.compareAndSet(false,true))return null;
        try{
            return prepareAndAttach(server,world,actor,target,rules,manifest,catalog,independent,trusted);
        }finally{PREPARING.set(false);}
    }

    private static PrivateHunterDamageHost prepareAndAttach(MinecraftServer server,class_3218 world,class_3222 actor,
            PokemonEntity target,Rules rules,Path manifest,Path catalog,IndependentAdmission independent,
            NativeHunterDamageIngress.TrustedHost trusted)throws IOException {
        var handler=actor.field_13987;
        var tick=server.method_3780();
        final Admitted lease;
        try{
            if(!exactNative(server,world,actor,handler,target)||!pinnedVersions())return null;
            lease=independent.current(server,world,actor,target,tick);
            if(lease==null||lease.server()!=server||lease.world()!=world||lease.actor()!=actor||lease.connection()!=handler
                ||lease.target()!=target||lease.exactPokemon()!=target.getPokemon()||lease.sampledTick()!=tick||lease.deployment()==null
                ||lease.deployment().equals(new UUID(0,0))||!lease.lease().valid()
                ||trusted.current(server,world,actor,tick)!=lease.nativeSession())return null;
        }catch(RuntimeException|LinkageError denied){return null;}
        var result=new PrivateHunterDamageHost(lease,independent,trusted,rules,manifest,catalog);
        if(SLOT.arm(lease.lease(),result,result::stillExact,PrivateHunterDamageHost::registerOnce))return result;
        discard(result);
        return null;
    }

    /** Exactly one append-only Fabric bank for this JVM. References capture no owner, connection,
     * world, server, or target. A failed partial registration never admits a scope.
     */
    private static void registerOnce(){
        ServerLivingEntityEvents.ALLOW_DAMAGE.register(PrivateHunterDamageHost::allow);
        ServerLivingEntityEvents.AFTER_DAMAGE.register(PrivateHunterDamageHost::after);
        ServerLivingEntityEvents.AFTER_DEATH.register(PrivateHunterDamageHost::died);
        ServerEntityEvents.ENTITY_UNLOAD.register(PrivateHunterDamageHost::unload);
        ServerPlayConnectionEvents.DISCONNECT.register(PrivateHunterDamageHost::disconnect);
        ServerLifecycleEvents.SERVER_STOPPING.register(PrivateHunterDamageHost::stopping);
        ServerTickEvents.END_SERVER_TICK.register(PrivateHunterDamageHost::endTick);
    }

    // The dedicated configuration is private, whitelisted and secure. This condition
    // is necessary, not sufficient to prove the authenticated enrollment.
    private static boolean exactNative(MinecraftServer s,class_3218 w,class_3222 a,class_3244 h,PokemonEntity p){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||
            s.method_3724()||!s.method_43500()||w.method_8503()!=s||s.method_30002()!=w
            ||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        if(!cfg.field_16813||!cfg.field_39018||!cfg.field_16805||cfg.field_16818||cfg.field_16819
            ||cfg.field_16806||cfg.field_44985||!"127.0.0.1".equals(cfg.field_16829)
            ||!"127.0.0.1".equals(s.method_3819()))return false;
        var mgr=s.method_3760();var profile=a.method_7334();
        if(!mgr.method_14614()||profile==null||!a.method_5667().equals(profile.getId())
            ||!mgr.method_14587(profile)||mgr.method_14569(profile)||mgr.method_14602(a.method_5667())!=a
            ||h==null||a.field_13987!=h||h.method_32311()!=a||a.method_37908()!=w||!a.method_5805()
            ||a.method_31481()||a.field_13974.method_14257()!=class_1934.field_9216
            ||p.method_37908()!=w||!p.method_5805()||p.method_31481()||w.method_14190(p.method_5667())!=p
            ||p.isBattleClone()||p.getBattleId()!=null)return false;
        var specimen=p.getPokemon();
        return specimen!=null&&specimen.getOwnerUUID()==null&&"NONE".equals(specimen.getOriginalTrainerType().name());
    }
    private static boolean pinnedVersions(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String version){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->version.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }

    private boolean stillExact(){
        if(!server.method_18854()||checking)return false;
        checking=true;
        try{
            if(!exactNative(server,world,actor,handler,target)||target.getPokemon()!=binding.exactPokemon())return false;
            int tick=server.method_3780();
            var read=independent.current(server,world,actor,target,tick);
            if(!binding.sameLease(read)||read.sampledTick()!=tick||trusted.current(server,world,actor,tick)!=binding.nativeSession())
                return false;
            var again=independent.current(server,world,actor,target,tick);
            return binding.sameLease(again)&&again.sampledTick()==tick&&server.method_3780()==tick
                &&exactNative(server,world,actor,handler,target)&&target.getPokemon()==binding.exactPokemon();
        }catch(RuntimeException|LinkageError denied){return false;}
        finally{checking=false;}
    }
    private boolean live(){
        if(!server.method_18854()||!SLOT.owns(this))return false;
        if(stillExact()&&SLOT.owns(this))return true;
        retire();
        return false;
    }

    private final class ScopedTrusted implements NativeHunterDamageIngress.TrustedHost {
        @Override public Object current(MinecraftServer s,class_3218 w,class_3222 a,int tick){
            return s==server&&w==world&&a==actor&&server.method_3780()==tick&&live()?binding.nativeSession():null;
        }
        @Override public NativeHunterDamageIngress.Permit currentHunterOperation(MinecraftServer s,class_3218 w,class_3222 a,
                    PokemonEntity p,class_1282 source,int tick){
            if(p!=target||current(s,w,a,tick)==null)return null;
            var operation=trusted.currentHunterOperation(s,w,a,p,source,tick);
            return operation!=null&&operation.session()==binding.nativeSession()&&current(s,w,a,tick)!=null?operation:null;
        }
    }

    /** Explicit severance. Thread-affinity is enforced; never re-arms an old handle. */
    void retire(){
        if(server.method_18854())discard(SLOT.retire(this));
    }
    private static void discard(PrivateHunterDamageHost retired){
        if(retired==null)return;
        // Slot first, then exact grant burn; no native reads in the provider's terminal path.
        // A delayed terminal notice must not invalidate a rejoined provider's later grant.
        try { retired.independent.retired(retired.binding); }
        catch(RuntimeException|LinkageError unavailable){/* Slot is already retired. */}
        finally {
            if(retired.server.method_18854())retired.ingress.revoke();
        }
    }

    private static PrivateHunterDamageHost fromWorld(class_1309 victim){
        if(victim==null||!(victim.method_37908() instanceof class_3218 w))return null;
        return SLOT.world(w.method_8503(),w);
    }
    private static boolean allow(class_1309 victim,class_1282 source,float amount){
        var h=fromWorld(victim);
        // Same-world reentrant events are still visible to the ingress correlator.
        if(h!=null&&h.live())h.ingress.allowDamage(victim,source,amount);
        return true;
    }
    private static void after(class_1309 victim,class_1282 source,float base,float taken,boolean blocked){
        var h=fromWorld(victim);
        if(h!=null&&h.live())h.ingress.afterDamage(victim,source,base,taken,blocked);
    }
    private static void disconnect(class_3244 handler,MinecraftServer server){
        discard(SLOT.disconnect(server,handler));
    }
    private static void unload(class_1297 who,class_3218 world){
        discard(SLOT.leaveWorld(world,who));
    }
    private static void died(class_1309 who,class_1282 ignored){
        if(who!=null)discard(SLOT.leaveWorld(who.method_37908(),who));
    }
    private static void stopping(MinecraftServer server){discard(SLOT.stop(server));}
    private static void endTick(MinecraftServer server){
        var h=SLOT.owner();
        if(h!=null&&h.server==server&&server.method_18854())h.live();
    }
}
