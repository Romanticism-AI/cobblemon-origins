package origins.partybond.root;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.io.IOException;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;

/** Private, explicitly provisioned observer of native login. It does not issue or modify login. */
final class PrivateHunterSessionObserver implements PrivateHunterDamageHost.IndependentAdmission {
    private static final String LEVEL="ORIGINS-Private-Rehearsal";
    @FunctionalInterface interface ReviewedDeployment {
        /** Return the same server-owned identity only while the exact deployed rehearsal is
         * still operator-approved, with reviewed save, enabled packs/mods and authorized roster.
         * A UUID, downloaded archive, client data or the native whitelist alone is not this proof.
         * Server thread, bounded/nonblocking, no I/O or world writes. */
        Object current(MinecraftServer s,class_3218 w,UUID deployment,Set<UUID> approvedRoster);
    }
    record Setup(PrivateHunterSessionObserver observer,Operator control){}
    final class Operator {
        private Operator(){}
        /** Explicit action from the private supervisor, never called by JOIN or a player command. */
        Object optIn(class_3222 actor,PokemonEntity target,int duration){
            if(!server.method_18854()||closed||checking)return null;
            checking=true;
            try{
                var old=scope.active();
                if(old!=null)scope.current(resample(old),old);
                var first=sample(actor,target);
                var second=sample(actor,target);
                var chosen=scope.optIn(first,second,duration);
                return chosen==null?null:chosen.authorization();
            }catch(IllegalAccessException|RuntimeException|LinkageError denied){scope.invalidate();return null;}
            finally{checking=false;}
        }
        boolean revoke(Object exactAuthorization){
            return server.method_18854()&&!checking&&scope.revoke(exactAuthorization);
        }
        void close(){
            if(server.method_18854()&&!checking){closed=true;scope.invalidate();}
        }
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final UUID deployment;
    private final Set<UUID> roster;
    private final ReviewedDeployment review;
    private final Object approvedDeployment;
    private final Field playChannel;
    private final HunterSessionScope scope=new HunterSessionScope();
    private boolean closed,checking;

    private PrivateHunterSessionObserver(MinecraftServer s,class_3218 w,UUID d,Set<UUID> r,
                    ReviewedDeployment a,Object approval,Field f){
        server=s;world=w;deployment=d;roster=r;review=a;approvedDeployment=approval;playChannel=f;
    }

    /** The trusted supervisor keeps Operator private and passes only observer to the Hunter host. */
    static Setup prepare(boolean requested,MinecraftServer s,class_3218 w,UUID d,Set<UUID> r,
                    ReviewedDeployment approval)throws IOException,ReflectiveOperationException {
        if(!requested)return null;
        if(s==null||w==null||!s.method_18854()||!HunterSessionScope.valid(d)||r==null||r.isEmpty()||r.size()>4
            ||r.stream().anyMatch(id->!HunterSessionScope.valid(id))||approval==null
            ||!privateRuntime(s,w)||!pinnedVersions())throw new IOException("unverified Hunter supervisor scope");
        var roster=Set.copyOf(r);
        var reviewed=approval.current(s,w,d,roster);
        if(reviewed==null)throw new IOException("Hunter deployment is not currently approved");
        // Pinned exact inherited play field, identical to private Arrival. No reflective write.
        var field=class_8609.class.getDeclaredField("field_45013");
        if(field.getType()!=class_2535.class||!field.trySetAccessible())
            throw new IOException("no exact Hunter play channel");
        var obs=new PrivateHunterSessionObserver(s,w,d,roster,approval,reviewed,field);
        return new Setup(obs,obs.new Operator());
    }

    @Override public PrivateHunterDamageHost.Admitted current(MinecraftServer s,class_3218 w,class_3222 actor,
                    PokemonEntity target,int tick){
        if(s!=server||w!=world||!server.method_18854()||closed||checking||tick!=server.method_3780())return null;
        var active=scope.active();
        if(active==null||active.seat().actor()!=actor||active.seat().target()!=target)return null;
        return currentExact(actor,target,tick);
    }
    @Override public void retired(PrivateHunterDamageHost.Admitted lease){
        if(lease==null||lease.server()!=server||lease.world()!=world||!deployment.equals(lease.deployment()))return;
        scope.retireNative(server,world,lease.actor(),lease.connection(),lease.target(),lease.exactPokemon(),
            lease.nativeSession(),deployment,lease.generation(),lease.authorization());
    }
    /** For a separately trusted Hunter operation host: expose only the live native identity, not
     * authority to fabricate permits, scope approvals, skill ownership or damage evidence. */
    Object nativeSession(MinecraftServer s,class_3218 w,class_3222 actor,int tick){
        if(s!=server||w!=world||!server.method_18854()||closed||checking||tick!=server.method_3780())return null;
        var active=scope.active();
        if(active==null||active.seat().actor()!=actor)return null;
        var verified=currentExact(actor,(PokemonEntity)active.seat().target(),tick);
        return verified==null?null:verified.nativeSession();
    }
    private PrivateHunterDamageHost.Admitted currentExact(class_3222 actor,PokemonEntity target,int tick){
        checking=true;
        try{
            var old=scope.active();
            if(old==null||old.seat().actor()!=actor||old.seat().target()!=target)return null;
            var verified=scope.current(sample(actor,target),old);
            if(verified==null||server.method_3780()!=tick)return null;
            var seat=verified.seat();
            if(scope.active()!=verified)return null;
            return new PrivateHunterDamageHost.Admitted(server,world,actor,(class_3244)seat.connection(),
                target,(Pokemon)seat.specimen(),seat.signedSession(),verified.authorization(),deployment,
                verified.generation(),tick);
        }catch(IllegalAccessException|RuntimeException|LinkageError denied){scope.invalidate();return null;}
        finally{checking=false;}
    }
    private HunterSessionScope.Seat resample(HunterSessionScope.Grant observed)throws IllegalAccessException {
        var seat=observed.seat();
        return sample((class_3222)seat.actor(),(PokemonEntity)seat.target());
    }
    private HunterSessionScope.Seat sample(class_3222 actor,PokemonEntity target)throws IllegalAccessException {
        int tick=server.method_3780();
        if(tick<0||actor==null||target==null||!privateRuntime(server,world)
            ||review.current(server,world,deployment,roster)!=approvedDeployment)return null;
        UUID id=actor.method_5667();
        var profile=actor.method_7334();
        if(profile==null||!HunterSessionScope.valid(id)||!id.equals(profile.getId()))return null;
        var h=actor.field_13987;
        if(h==null||h.method_32311()!=actor||actor.method_37908()!=world)return null;
        var channel=(class_2535)playChannel.get(h);
        var signed=actor.method_45163();
        if(channel==null||signed==null)return null;
        var peer=channel.method_10755();
        var mgr=server.method_3760();
        var pokemon=target.getPokemon();
        var facts=new HunterSessionScope.Facts(true,
            mgr.method_14602(id)==actor&&actor.method_5805()&&!actor.method_31481(),
            roster.contains(id),mgr.method_14587(profile),!mgr.method_14569(profile),
            actor.field_13974.method_14257()==class_1934.field_9216,
            peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress(),
            channel.method_10758(),channel.method_10771(),channel.method_10756(),
            HunterSessionScope.valid(signed.comp_1085())&&!signed.method_51466(),
            target.method_37908()==world&&target.method_5805()&&!target.method_31481()
                &&world.method_14190(target.method_5667())==target&&!target.isBattleClone()&&target.getBattleId()==null
                &&pokemon!=null&&pokemon.getOwnerUUID()==null&&"NONE".equals(pokemon.getOriginalTrainerType().name()));
        if(server.method_3780()!=tick||actor.field_13987!=h||actor.method_45163()!=signed
            ||playChannel.get(h)!=channel||target.getPokemon()!=pokemon)return null;
        return new HunterSessionScope.Seat(server,world,actor,h,channel,signed,target,pokemon,id,deployment,
            approvedDeployment,facts,tick);
    }
    private static boolean privateRuntime(MinecraftServer s,class_3218 w){
        if(!(s instanceof class_3176 d)||!s.method_18854()||!s.method_3860()||!s.method_3828()
            ||s.method_3724()||!s.method_43500()||w.method_8503()!=s||s.method_30002()!=w
            ||!class_1937.field_25179.equals(w.method_27983()))return false;
        var p=d.method_16705();
        return p.field_16813&&p.field_39018&&p.field_16805&&!p.field_16818&&!p.field_16819
            &&!p.field_16806&&!p.field_44985&&"127.0.0.1".equals(p.field_16829)
            &&"127.0.0.1".equals(s.method_3819())&&LEVEL.equals(p.field_16820)&&s.method_3760().method_14614();
    }
    private static boolean pinnedVersions(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String version){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->version.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
}
