package origins.population.signed;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_2561;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_7923;
import net.minecraft.class_8111;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;

/** Exact optional native Bergmite brace. Never moves, attacks or arms on JOIN. */
final class IcewashNativeBrace {
    private static final AtomicReference<IcewashNativeBrace> ACTIVE=new AtomicReference<>();
    private enum Registration { NEW, INSTALLED, POISONED }
    private static Registration registration=Registration.NEW;
    private static long lastGeneration;
    private static boolean preparing;
    enum Scope { HISTORICAL,LATER,CURRENT,COMMERCIAL }
    private static final SignedPopulationSite SITE=SignedPopulationSite.ICEWASH_F008;
    record Seat(UUID deployment,UUID retainedWorld,Object approval,class_7822 signed,Pokemon exactPokemon,
                IcewashBoundSpecimen bound,long generation,int until,int realm,int playerLevel) {
        boolean same(Seat b){
            return b!=null&&deployment!=null&&deployment.equals(b.deployment)&&approval==b.approval
                &&retainedWorld.equals(b.retainedWorld)&&signed==b.signed&&exactPokemon==b.exactPokemon&&bound==b.bound
                &&generation==b.generation&&until==b.until&&realm==b.realm&&playerLevel==b.playerLevel;
        }
    }
    @FunctionalInterface interface PrivateHost {
        /** Real approved Calving region/deployment, licensed native actor with actual Articuno issued
         * level 6–10, explicit opt-in and exact retained B from the proof worker. No I/O on this thread. */
        Seat current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,int tick);
        default boolean approvedLaterMap(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,Seat exact,String archive,String localPin,int tick){return false;}
        default boolean approvedCommercialMap(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,Seat exact,String archive,String localPin,int tick){return false;}
        default boolean approvedCurrentMap(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,Seat exact,String archive,String localPin,int tick){return false;}
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 player;
    private final class_3244 handler;
    private final class_2535 channel;
    private final PokemonEntity target;
    private final Field playChannel;
    private final PrivateHost host;
    private final Seat entered;
    private final Scope scope;
    private final IcewashBraceContact state=new IcewashBraceContact();
    private boolean checking;
    private HuntControlSlots.Ticket control;
    private final UUID actorId,entityId,pokemonId;

    private IcewashNativeBrace(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity p,Field f,
                    class_2535 c,PrivateHost h,Seat bound,Scope scope){
        server=s;world=w;player=a;target=p;playChannel=f;channel=c;handler=a.field_13987;host=h;entered=bound;this.scope=scope;
        actorId=a.method_5667();entityId=p.method_5667();pokemonId=p.getPokemon().getUuid();
    }

    /** Explicit private supervisor boundary, no initializer or auto JOIN. One armed observation. */
    static synchronized IcewashNativeBrace arm(boolean requested,MinecraftServer s,class_3218 w,
                    class_3222 actor,PokemonEntity p,PrivateHost host){
        return arm(requested,s,w,actor,p,host,Scope.HISTORICAL);
    }
    static synchronized IcewashNativeBrace armReviewedLaterMap(boolean requested,MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity p,PrivateHost host){
        return arm(requested,s,w,actor,p,host,Scope.LATER);
    }
    static synchronized IcewashNativeBrace armReviewedCurrentMap(boolean requested,MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity p,PrivateHost host){
        return arm(requested,s,w,actor,p,host,Scope.CURRENT);
    }
    static synchronized IcewashNativeBrace armReviewedCommercialMap(boolean requested,MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity p,PrivateHost host){
        return arm(requested,s,w,actor,p,host,Scope.COMMERCIAL);
    }
    private static IcewashNativeBrace arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity p,PrivateHost host,Scope scope){
        if(!requested||s==null||w==null||actor==null||p==null||host==null||!s.method_18854()
            ||ACTIVE.get()!=null||preparing||registration==Registration.POISONED)return null;
        preparing=true;
        try{
            if(!privateWorld(s,w)||!pins())return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            var handler=actor.field_13987;
            if(f.getType()!=class_2535.class||!f.trySetAccessible()||handler==null)return null;
            var channel=(class_2535)f.get(handler);
            var signed=actor.method_45163();
            if(!validTransport(s,w,actor,handler,channel,signed)||!original(w,p))return null;
            var lease=host.current(s,w,actor,p,s.method_3780());
            if(!validSeat(lease,signed,p,w,s.method_3780(),scope)||lease.generation()<=lastGeneration)return null;
            var a=new IcewashNativeBrace(s,w,actor,p,f,channel,host,lease,scope);
            if(!a.exact())return null;
            a.control=HuntControlSlots.reserve(HuntControlSlots.Kind.ICEWASH_BRACE,
                new HuntControlSlots.Scope(s,w,actor,handler,signed,p,lease.exactPokemon(),lease.deployment(),
                    actor.method_5667(),p.method_5667(),lease.exactPokemon().getUuid()));
            if(a.control==null)return null;
            boolean committed=false;
            try{
                lastGeneration=lease.generation();
                if(registration==Registration.NEW){
                    registration=Registration.POISONED;
                    register();
                    registration=Registration.INSTALLED;
                }
                committed=a.exact()&&HuntControlSlots.current(a.control)&&ACTIVE.compareAndSet(null,a);
                return committed?a:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(a.control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    private static void register(){
        ServerLivingEntityEvents.ALLOW_DAMAGE.register(IcewashNativeBrace::allow);
        ServerLivingEntityEvents.AFTER_DAMAGE.register(IcewashNativeBrace::after);
        ServerLivingEntityEvents.AFTER_DEATH.register((e,source)->detachEntity(e));
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var a=ACTIVE.get();if(a!=null&&a.world==w&&(a.target==e||a.player==e))a.retire();
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var a=ACTIVE.get();if(a!=null&&a.server==s&&a.handler==h)a.retire();
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{
            var a=ACTIVE.get();if(a!=null&&a.server==s)a.retire();
        });
        ServerTickEvents.END_SERVER_TICK.register(s->{
            var a=ACTIVE.get();if(a!=null&&a.server==s&&s.method_18854())a.tick();
        });
    }
    private static void detachEntity(class_1309 entity){
        var a=ACTIVE.get();if(a!=null&&(a.target==entity||a.player==entity))a.retire();
    }
    void retire(){
        HuntControlSlots.markClosing(control);
        if(ACTIVE.compareAndSet(this,null))HuntControlSlots.finishRelease(control);
    }
    private static boolean validSeat(Seat x,class_7822 signed,PokemonEntity p,class_3218 w,int tick,Scope scope){
        return x!=null&&x.approval()!=null&&x.generation()>0&&x.signed()==signed
            &&x.exactPokemon()==p.getPokemon()&&real(x.deployment())&&real(x.retainedWorld())
            &&x.realm()==1&&x.playerLevel()>=6&&x.playerLevel()<=10&&x.bound()!=null&&scopeMatches(scope,x.bound().laterMap(),x.bound().currentMap(),x.bound().commercialMap())
            &&x.bound().matches(x.deployment(),x.retainedWorld(),p.method_5667(),x.exactPokemon().getUuid(),w.method_8510())
            &&tick>=0&&x.until()>tick
            &&x.until()-(long)tick<=240;
    }
    static boolean scopeMatches(Scope scope,boolean later,boolean current){
        return scopeMatches(scope,later,current,false);
    }
    static boolean scopeMatches(Scope scope,boolean later,boolean current,boolean commercial){
        return scope!=null&&switch(scope){case HISTORICAL -> !later&&!current&&!commercial;case LATER -> later&&!current&&!commercial;case CURRENT -> current&&!later&&!commercial;case COMMERCIAL -> commercial&&!later&&!current;};
    }
    private boolean mapApproved(int tick){
        if(scope==Scope.HISTORICAL)return true;
        long saved=world.method_8510();
        boolean approved=scope==Scope.COMMERCIAL?host.approvedCommercialMap(server,world,player,target,entered,SignedPopulationCommercialMap.ARCHIVE,SignedPopulationCommercialMap.localPin(SITE),tick)
            :scope==Scope.CURRENT?host.approvedCurrentMap(server,world,player,target,entered,SignedPopulationCurrentMap.ARCHIVE,SignedPopulationCurrentMap.localPin(SITE),tick)
            :host.approvedLaterMap(server,world,player,target,entered,SignedPopulationLateMap.ARCHIVE,SignedPopulationLateMap.localPin(SITE),tick);
        return approved&&world.method_8510()==saved&&server.method_3780()==tick&&validSeat(entered,entered.signed(),target,world,tick,scope);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    static boolean privateWorld(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        return cfg.field_16813&&cfg.field_39018&&cfg.field_16805&&!cfg.field_16818&&!cfg.field_16819&&!cfg.field_16806
            &&!cfg.field_44985&&"127.0.0.1".equals(cfg.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(cfg.field_16820)&&s.method_3760().method_14614();
    }
    static boolean validTransport(MinecraftServer s,class_3218 w,class_3222 a,class_3244 h,class_2535 c,class_7822 signed){
        if(h==null||c==null||signed==null||signed.method_51466()||!real(signed.comp_1085())||a.field_13987!=h
            ||h.method_32311()!=a||a.method_45163()!=signed||a.method_37908()!=w||a.method_31481()||!a.method_5805()
            ||a.field_13974.method_14257()!=class_1934.field_9216||!c.method_10758()
            ||!c.method_10771()||c.method_10756())return false;
        var profile=a.method_7334();
        var mgr=s.method_3760();
        var peer=c.method_10755();
        return profile!=null&&a.method_5667().equals(profile.getId())&&mgr.method_14602(a.method_5667())==a
            &&mgr.method_14587(profile)&&!mgr.method_14569(profile)
            &&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
    }
    static boolean original(class_3218 w,PokemonEntity target){
        var p=target.getPokemon();
        if(p==null||target.method_37908()!=w||w.method_14190(target.method_5667())!=target
            ||target.method_31481()||!target.method_5805()||target.getBattleId()!=null||target.isBattling()
            ||target.isBattleClone()||p.isBattleClone()||p.getOwnerUUID()!=null||p.getOriginalTrainer()!=null
            ||p.getOriginalTrainerType()!=OriginalTrainerType.NONE||p.getStoreCoordinates().get()!=null
            ||p.getCurrentHealth()<1||!p.isUncatchable()||p.getLevel()!=6
            ||p.getSpecies()==null||p.getForm()!=p.getSpecies().getStandardForm())return false;
        return p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&SITE.species.equals(p.getSpecies().getResourceIdentifier().toString())&&nativeBedPose(target);
    }
    private boolean exact(){
        if(checking||(control!=null&&!HuntControlSlots.current(control)))return false;
        checking=true;
        try{
            int tick=server.method_3780();
            if(!privateWorld(server,world)||playChannel.get(handler)!=channel||!exactLoadedBed(world)
                ||SITE.legacyPresent(n->world.method_8428().method_1170(n)!=null)||!validTransport(server,world,player,handler,channel,entered.signed())||!original(world,target))return false;
            var now=host.current(server,world,player,target,tick);
            return entered.same(now)&&validSeat(now,entered.signed(),target,world,tick,scope)&&mapApproved(tick)&&server.method_3780()==tick
                &&player.field_13987==handler&&playChannel.get(handler)==channel&&actorId.equals(player.method_5667())
                &&entityId.equals(target.method_5667())&&pokemonId.equals(target.getPokemon().getUuid())
                &&original(world,target)&&validTransport(server,world,player,handler,channel,entered.signed());
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return false;}
        finally{checking=false;}
    }
    static boolean pins(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String ver){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->ver.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean nativeBedPose(PokemonEntity p){
        var nav=p.getNavigation();
        if(!p.method_24828()||p.method_5968()!=null||nav.method_6345()!=null||!nav.method_6357())return false;
        var b=p.method_5829();
        return IcewashBraceGeometry.body(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);
    }
    static boolean exactLoadedBed(class_3218 w){
        for(int x=-1871;x<=-1869;x++)for(int z=-1827;z<=-1825;z++){
            var p=new SignedPopulationSite.Feet(x,116,z);
            if(!tread(w,p,SITE.footing(p)))return false;
        }
        if(!tread(w,SITE.stand,SITE.footing(SITE.stand)))return false;
        for(var p:SITE.retreat())if(!tread(w,p.cell(),p.material()))return false;
        for(var p:SITE.ray())if(!loaded(w,p)||!w.method_8320(new class_2338(p.x(),p.y(),p.z())).method_26215())return false;
        var c=SITE.cover();
        return loaded(w,c.cell())&&c.material().equals(block(w,c.cell().x(),c.cell().y(),c.cell().z()));
    }
    private static boolean loaded(class_3218 w,SignedPopulationSite.Feet f){
        return w.method_8398().method_12123(f.x()>>4,f.z()>>4);
    }
    private static String block(class_3218 w,int x,int y,int z){
        return class_7923.field_41175.method_10221(w.method_8320(new class_2338(x,y,z)).method_26204()).toString();
    }
    private static boolean tread(class_3218 w,SignedPopulationSite.Feet p,String expected){
        if(!loaded(w,p)||expected==null||!expected.equals(block(w,p.x(),p.y()-1,p.z())))return false;
        for(int y=p.y();y<p.y()+3;y++)if(!w.method_8320(new class_2338(p.x(),y,p.z())).method_26215())return false;
        return true;
    }
    static boolean dryContactFloor(class_3218 w,class_3222 player){
        var feet=new SignedPopulationSite.Feet((int)Math.floor(player.method_23317()),
                  (int)Math.floor(player.method_23318()+.08),(int)Math.floor(player.method_23321()));
        if(!loaded(w,feet))return false;
        String floor=block(w,feet.x(),feet.y()-1,feet.z());
        return IcewashBraceGeometry.dry(floor)&&tread(w,feet,floor);
    }
    private boolean contact(){
        if(!player.method_24828()||!nativeBedPose(target)
                ||!IcewashBraceGeometry.contact(player.method_23317(),player.method_23318(),player.method_23321(),
                                        target.method_23317(),target.method_23318(),target.method_23321()))return false;
        var feet=new SignedPopulationSite.Feet((int)Math.floor(player.method_23317()),
                  (int)Math.floor(player.method_23318()+.08),(int)Math.floor(player.method_23321()));
        if(!loaded(world,feet))return false;
        String floor=block(world,feet.x(),feet.y()-1,feet.z());
        return IcewashBraceGeometry.dry(floor)&&player.method_6057(target)&&target.method_6057(player);
    }
    private boolean direct(class_1282 source){
        return source!=null&&source.method_49708(class_8111.field_42320)
            &&source.method_5526()==player&&source.method_5529()==player;
    }
    private static boolean allow(class_1309 victim,class_1282 source,float amount){
        var a=ACTIVE.get();
        if(a==null||a.target!=victim||!a.server.method_18854())return true;
        try {
            int tick=a.server.method_3780();
            if(a.checking){a.state.cancel(tick);return true;}
            float hp=victim.method_6032();
            if(!a.exact()){a.retire();return true;}
            a.state.before(tick,victim,source,hp,amount,a.direct(source)&&a.contact()&&ACTIVE.get()==a
                &&Float.floatToIntBits(hp)==Float.floatToIntBits(victim.method_6032()));
        }catch(RuntimeException|LinkageError unavailable){a.retire();}
        return true;
    }
    private static void after(class_1309 victim,class_1282 source,float base,float taken,boolean blocked){
        var a=ACTIVE.get();
        if(a==null||a.target!=victim||!a.server.method_18854())return;
        try {
            int tick=a.server.method_3780();
            if(a.checking){a.state.cancel(tick);return;}
            if(!a.state.tracks(tick,victim))return;
            float hp=victim.method_6032();
            if(!a.exact()){a.retire();return;}
            a.state.after(tick,victim,source,hp,base,taken,blocked,
                a.direct(source)&&a.contact()&&ACTIVE.get()==a
                    &&Float.floatToIntBits(hp)==Float.floatToIntBits(victim.method_6032()));
        }catch(RuntimeException|LinkageError unavailable){a.retire();}
    }
    private void tick(){
        try{
            if(!exact()){if(!checking)retire();return;}
            var step=state.sample(server.method_3780(),target,contact());
            if(step==IcewashBraceContact.Step.RETIRE){retire();return;}
            if(step!=IcewashBraceContact.Step.BRACE)return;
            if(ACTIVE.get()!=this||!exact()||!contact()||ACTIVE.get()!=this||!HuntControlSlots.beginEffect(control)){
                retire();return;
            }
            try{
                if(ACTIVE.get()==this&&HuntControlSlots.current(control)){
                    target.method_5951(player,25f,12f); // native look only; never assigns target or navigation.
                    if(ACTIVE.get()==this&&HuntControlSlots.current(control))
                        player.method_7353(class_2561.method_43470("Bergmite braces. Give it room to disengage."),true);
                }
            }finally{HuntControlSlots.endEffect(control);}
        }catch(RuntimeException|LinkageError unavailable){retire();}
    }
}
