package origins.partybond.root;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Objects;
import java.util.UUID;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PidgeyKeenEye.*;

/** Exact intermediary listener types; no subscriber, entrypoint, mixin config, damage, or effect writer. */
final class NativeHunterDamageIngress implements ServerLivingEntityEvents.AllowDamage,ServerLivingEntityEvents.AfterDamage {
    /** One current server-issued operation for this actual primary target and raw DamageSource.
     * The serial increases across sessions for this instance and the lease is a stable opaque
     * identity, not a client-provided number. Both are tied to the supplied native refs and tick.
     */
    record Permit(long serial,Object lease,Object session,Object encounter,Object activeBond,
                  UUID pidgey,Affinity affinity,V impact) {}

    interface TrustedHost extends NativeRootBondEligibility.PrivateAdmission {
        /** Independently confirm accepted login/opt-in, intended primary target, controlled hostile
         * placement, current encounter and active root bond. Tags, packets and damage events alone
         * are insufficient. Return identical serial/identities and stable server-owned impact
         * for the same evaluation. This observation must not make world or gameplay writes.
         */
        Permit currentHunterOperation(MinecraftServer server,class_3218 world,class_3222 actor,
                                      PokemonEntity exactWild,class_1282 rawSource,int tick);
    }

    // Exists only during synchronous delivery. The old Host bridge cannot
    // present a raw DamageSource or an externally created callback object.
    private record Active(HunterHitCorrelation.Proven proof,Object token) {}
    private final MinecraftServer server;
    private final UUID account;
    private final TrustedHost host;
    private final HunterHitCorrelation correlation=new HunterHitCorrelation();
    private final NativePidgeyKeenEye keen;
    private Active delivering;
    private boolean inspecting,revoked;

    private NativeHunterDamageIngress(MinecraftServer server,UUID account,Rules rules,Path manifest,
                                     Path stageII,TrustedHost host)throws IOException {
        this.server=server;this.account=account;this.host=host;
        this.keen=NativePidgeyKeenEye.candidateOnly(true,server,account,rules,manifest,stageII,this::admission,this::confirmed);
    }
    static NativeHunterDamageIngress candidateOnly(boolean armed,MinecraftServer server,UUID account,Rules rules,
                                                    Path manifest,Path stageII,TrustedHost host)throws IOException {
        if(!armed)return null;
        if(server==null||!server.method_18854()||account==null||account.equals(new UUID(0,0))||
            rules==null||!rules.valid()||manifest==null||stageII==null||host==null||!secure(server))
            throw new IllegalArgumentException("exact closed Hunter ingress scope required");
        return new NativeHunterDamageIngress(server,account,rules,manifest,stageII,host);
    }
    private static boolean secure(MinecraftServer s) {
        return s.method_3860()&&s.method_3828()&&s.method_43500()&&!s.method_3724();
    }
    private boolean current(class_3218 world,class_3222 actor,int tick){
        return !revoked&&server.method_18854()&&secure(server)&&server.method_3780()==tick
            &&world.method_8503()==server&&world.method_27983().equals(class_1937.field_25179)&&actor.method_37908()==world
            &&account.equals(actor.method_5667())&&actor.method_5805()&&!actor.method_31481()
            &&actor.field_13974.method_14257()==class_1934.field_9216
            &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor
            &&server.method_3760().method_14602(account)==actor;
    }

    private HunterHitCorrelation.Scope read(class_1309 victim,class_1282 source,int tick){
        if(!(victim instanceof PokemonEntity wild)||source==null||!source.method_49708(class_8111.field_42320)
            ||!(source.method_5529() instanceof class_3222 actor)||source.method_5526()!=actor
            ||!(actor.method_37908() instanceof class_3218 world)||!current(world,actor,tick)
            ||wild.method_37908()!=world||!wild.method_5805()||wild.method_31481()
            ||world.method_14190(wild.method_5667())!=wild||wild.isBattleClone()||wild.getBattleId()!=null)return null;
        Object primary=HunterPrimaryDamage.current(actor,victim,source);
        if(primary==null)return null;
        var nativePokemon=wild.getPokemon();
        if(nativePokemon==null||nativePokemon.getOwnerUUID()!=null||nativePokemon.isBattleClone()
            ||!"NONE".equals(nativePokemon.getOriginalTrainerType().name()))return null;
        var network=actor.field_13987;
        Object before=host.current(server,world,actor,tick);
        if(before==null)return null;
        var p=host.currentHunterOperation(server,world,actor,wild,source,tick);
        if(p==null||p.session()!=before||host.current(server,world,actor,tick)!=before||!current(world,actor,tick)
            ||network!=actor.field_13987||wild.getPokemon()!=nativePokemon||nativePokemon.getOwnerUUID()!=null
            ||HunterPrimaryDamage.current(actor,victim,source)!=primary)
            return null;
        var scope=new HunterHitCorrelation.Scope(world,actor,wild,source,before,network,nativePokemon,p.lease(),p.encounter(),p.activeBond(),
                                                 p.pidgey(),p.affinity(),p.impact(),tick,p.serial(),primary);
        return scope.valid()?scope:null;
    }

    @Override public boolean allowDamage(class_1309 victim,class_1282 source,float amount) {
        if(revoked||!server.method_18854())return true;
        int tick=server.method_3780();
        HunterPrimaryDamage.noticeAfterStage(victim,source);
        correlation.noticeAllow(tick,victim,source);
        if(inspecting||delivering!=null){interfere(tick);return true;}
        if(!(victim instanceof PokemonEntity)||source==null)return true;
        inspecting=true;
        try{
            float entry=victim.method_6032();
            var scope=read(victim,source,tick);
            if(scope!=null&&sameHealth(entry,victim.method_6032()))correlation.begin(scope,entry,amount);
        }catch(RuntimeException|LinkageError unavailable){correlation.cancel(tick);}
        finally{inspecting=false;}
        return true; // observing never cancels Minecraft damage
    }

    @Override public void afterDamage(class_1309 victim,class_1282 source,float base,float taken,boolean blocked) {
        if(revoked||!server.method_18854())return;
        int tick=server.method_3780();
        if(inspecting||delivering!=null){interfere(tick);return;}
        HunterPrimaryDamage.noticeAfterStage(victim,source);
        if(!correlation.matches(tick,victim,source))return;
        inspecting=true;
        try{
            float entry=victim.method_6032();
            var scope=read(victim,source,tick);
            var proof=correlation.finish(tick,victim,source,sameHealth(entry,victim.method_6032())?scope:null,
                                         entry,base,taken,blocked);
            if(proof!=null)HunterPrimaryDamage.defer(scope.primary(),()->deliverAccepted(victim,source,proof));
        }catch(RuntimeException|LinkageError unavailable){correlation.cancel(tick);keen.clearMark();}
        finally{inspecting=false;}
    }

    // AFTER inside LivingEntity is not the outer PokemonEntity damage result.
    // The exact primary frame calls this only once after its original call returned true.
    private void deliverAccepted(class_1309 victim,class_1282 source,HunterHitCorrelation.Proven proof){
        if(revoked||inspecting||delivering!=null||!server.method_18854())return;
        int tick=server.method_3780();
        inspecting=true;
        try{
            var scope=proof.scope();
            if(!sameHealth(victim.method_6032(),proof.after())||!scope.same(read(victim,source,tick))
                ||!sameHealth(victim.method_6032(),proof.after()))return;
            delivering=new Active(proof,new Object());
            keen.observe(scope.serial(),(class_3218)scope.world(),(class_3222)scope.actor(),victim,tick,
                         scope.pidgey(),delivering.token());
        }catch(RuntimeException|LinkageError unavailable){correlation.cancel(tick);keen.clearMark();}
        finally{delivering=null;inspecting=false;}
    }

    private Object admission(MinecraftServer s,class_3218 w,class_3222 actor,int tick){
        var a=delivering;
        if(a==null||revoked||s!=server)return null;
        var scope=a.proof().scope();
        if(scope.world()!=w||scope.actor()!=actor||scope.tick()!=tick||!current(w,actor,tick))return null;
        return host.current(s,w,actor,tick)==scope.session()&&delivering==a?scope.session():null;
    }
    private NativePidgeyKeenEye.ConfirmedHit confirmed(MinecraftServer s,class_3218 w,class_3222 actor,
            class_1309 victim,int tick,UUID pidgey,Object exactHit){
        var a=delivering;
        if(a==null||revoked||s!=server||a.token()!=exactHit)return null;
        var scope=a.proof().scope();
        if(scope.world()!=w||scope.actor()!=actor||scope.victim()!=victim||scope.tick()!=tick||
            !Objects.equals(scope.pidgey(),pidgey))return null;
        if(!scope.same(read(victim,(class_1282)scope.source(),tick))||delivering!=a||
            !sameHealth(victim.method_6032(),a.proof().after()))return null;
        return new NativePidgeyKeenEye.ConfirmedHit(exactHit,scope.encounter(),scope.activeBond(),scope.affinity(),
                                                   Source.HUNTER_DIRECT,scope.impact());
    }

    private static boolean sameHealth(float a,float b){return Float.floatToIntBits(a)==Float.floatToIntBits(b);}
    private void interfere(int tick){correlation.cancel(tick);delivering=null;}

    /** Not wired here. A future trusted private host must call these at lifecycle loss. */
    void clear(){if(server.method_18854()){correlation.cancel(server.method_3780());delivering=null;keen.clearMark();}}
    void revoke(){if(server.method_18854()){revoked=true;correlation.close();delivering=null;keen.revoke();}}
}
