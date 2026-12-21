package origins.frostpine.defense;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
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
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;
import origins.population.signed.CurrentBoundSpecimen;
import origins.population.signed.CommercialBoundSpecimen;

/** Explicitly closed native warning candidate for the exact continental Frostpine Hollow F028 seat. */
final class FrostpineNativeWarning {
    private static final AtomicReference<FrostpineNativeWarning> ACTIVE=new AtomicReference<>();
    private enum Registration { NEW, INSTALLED, POISONED }
    private static Registration registration=Registration.NEW;
    private static long lastGeneration;
    private static boolean preparing;
    record Seat(UUID deployment,Object approval,class_7822 signed,Pokemon exactPokemon,long generation,int until) {
        boolean same(Seat b){
            return b!=null&&deployment!=null&&deployment.equals(b.deployment)&&approval==b.approval
                &&signed==b.signed&&exactPokemon==b.exactPokemon&&generation==b.generation&&until==b.until;
        }
    }
    record CurrentBinding(UUID retainedWorld,UUID encounter,CurrentBoundSpecimen held,String archive,String region,int realm,int level){}
    record CommercialBinding(UUID retainedWorld,UUID encounter,CommercialBoundSpecimen held,String archive,String region,int realm,int level){}
    @FunctionalInterface interface PrivateHost {
        /** Exact independently verified approved deployment, authenticated roster opt-in and issued
         * original managed F028. Review continental Frostpine footprint and forbid concurrently
         * armed scripted warning. Current server thread only; no writes/callbacks/I/O. */
        Seat current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,int tick);
        default boolean approvedCurrentMap(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,Seat exact,CurrentBinding binding,int tick){return false;}
        default boolean approvedCommercialMap(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,Seat exact,CommercialBinding binding,int tick){return false;}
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
    private final CurrentBinding currentBinding;
    private final CommercialBinding commercialBinding;
    private final FrostpineDefenseState state=new FrostpineDefenseState();
    private boolean checking;
    private HuntControlSlots.Ticket control;

    private FrostpineNativeWarning(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity p,Field f,
                    class_2535 c,PrivateHost h,Seat bound,CurrentBinding currentBinding,CommercialBinding commercialBinding){
        server=s;world=w;player=a;target=p;playChannel=f;channel=c;handler=a.field_13987;host=h;entered=bound;this.currentBinding=currentBinding;this.commercialBinding=commercialBinding;
    }

    /** Explicit private supervisor boundary, no initializer or auto JOIN. One armed observation. */
    static synchronized FrostpineNativeWarning arm(boolean requested,MinecraftServer s,class_3218 w,
                    class_3222 actor,PokemonEntity p,PrivateHost host){
        return arm(requested,s,w,actor,p,host,null,null);
    }
    static synchronized FrostpineNativeWarning armCurrent(boolean requested,MinecraftServer s,class_3218 w,
                    class_3222 actor,PokemonEntity p,PrivateHost host,CurrentBinding binding){
        if(binding==null)return null;
        return arm(requested,s,w,actor,p,host,binding,null);
    }
    static synchronized FrostpineNativeWarning armCommercial(boolean requested,MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity p,PrivateHost host,CommercialBinding binding){
        if(binding==null)return null;
        return arm(requested,s,w,actor,p,host,null,binding);
    }
    private static FrostpineNativeWarning arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity p,PrivateHost host,CurrentBinding binding,CommercialBinding commercial){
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
            if(!validSeat(lease,signed,p,s.method_3780())||lease.generation()<=lastGeneration)return null;
            var a=new FrostpineNativeWarning(s,w,actor,p,f,channel,host,lease,binding,commercial);
            if(!a.exact())return null;
            a.control=HuntControlSlots.reserve(HuntControlSlots.Kind.FROSTPINE_WARNING,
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
        ServerLivingEntityEvents.ALLOW_DAMAGE.register(FrostpineNativeWarning::allow);
        ServerLivingEntityEvents.AFTER_DAMAGE.register(FrostpineNativeWarning::after);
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
    private static boolean validSeat(Seat x,class_7822 signed,PokemonEntity p,int tick){
        return x!=null&&x.approval()!=null&&x.generation()>0&&x.signed()==signed
            &&x.exactPokemon()==p.getPokemon()&&real(x.deployment())&&tick>=0&&x.until()>tick
            &&x.until()-(long)tick<=240;
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private static boolean privateWorld(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        return cfg.field_16813&&cfg.field_39018&&cfg.field_16805&&!cfg.field_16818&&!cfg.field_16819&&!cfg.field_16806
            &&!cfg.field_44985&&"127.0.0.1".equals(cfg.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(cfg.field_16820)&&s.method_3760().method_14614();
    }
    private static boolean validTransport(MinecraftServer s,class_3218 w,class_3222 a,class_3244 h,class_2535 c,class_7822 signed){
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
    private static boolean original(class_3218 w,PokemonEntity target){
        var p=target.getPokemon();
        if(p==null||target.method_37908()!=w||w.method_14190(target.method_5667())!=target
            ||target.method_31481()||!target.method_5805()||target.getBattleId()!=null||target.isBattling()
            ||target.isBattleClone()||p.isBattleClone()||p.getOwnerUUID()!=null||p.getOriginalTrainer()!=null
            ||p.getOriginalTrainerType()!=OriginalTrainerType.NONE||!p.isUncatchable()||p.getLevel()!=3
            ||p.getSpecies()==null||p.getForm()!=p.getSpecies().getStandardForm())return false;
        return "cobblemon:swinub".equals(p.getSpecies().getResourceIdentifier().toString());
    }
    static boolean profile(int realm,int level){return realm==1&&level>=1&&level<=10;}
    private boolean boundCurrent(int tick){
        if(currentBinding==null)return true;
        var b=currentBinding;var held=b.held();var p=target.getPokemon();long saved=world.method_8510();
        if(held==null||!profile(b.realm(),b.level())||b.retainedWorld()==null||b.retainedWorld().equals(new UUID(0,0))
            ||b.encounter()==null||b.encounter().equals(new UUID(0,0))
            ||!"02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7".equals(b.archive())
            ||!"3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f".equals(b.region())
            ||p!=entered.exactPokemon()||p.getCurrentHealth()<=0||p.getStoreCoordinates().get()!=null)return false;
        return held.matches(entered.deployment(),b.retainedWorld(),"F028",target.method_5667(),p.getUuid(),b.archive(),b.region(),saved)
            &&host.approvedCurrentMap(server,world,player,target,entered,b,tick)&&world.method_8510()==saved&&server.method_3780()==tick
            &&original(world,target)&&target.getPokemon()==p&&validTransport(server,world,player,handler,channel,entered.signed())
            &&held.matches(entered.deployment(),b.retainedWorld(),"F028",target.method_5667(),p.getUuid(),b.archive(),b.region(),saved);
    }
    private boolean boundCommercial(int tick){
        if(commercialBinding==null)return true;
        var b=commercialBinding;var held=b.held();var p=target.getPokemon();long saved=world.method_8510();
        if(held==null||!profile(b.realm(),b.level())||b.retainedWorld()==null||b.retainedWorld().equals(new UUID(0,0))
            ||b.encounter()==null||b.encounter().equals(new UUID(0,0))
            ||!"31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9".equals(b.archive())
            ||!"3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f".equals(b.region())
            ||p!=entered.exactPokemon()||p.getCurrentHealth()<=0||p.getStoreCoordinates().get()!=null)return false;
        return held.matches(entered.deployment(),b.retainedWorld(),"F028",target.method_5667(),p.getUuid(),b.archive(),b.region(),saved)
            &&host.approvedCommercialMap(server,world,player,target,entered,b,tick)&&world.method_8510()==saved&&server.method_3780()==tick
            &&original(world,target)&&target.getPokemon()==p&&validTransport(server,world,player,handler,channel,entered.signed())
            &&held.matches(entered.deployment(),b.retainedWorld(),"F028",target.method_5667(),p.getUuid(),b.archive(),b.region(),saved);
    }
    private boolean exact(){
        if(checking||(control!=null&&!HuntControlSlots.current(control)))return false;
        checking=true;
        try{
            int tick=server.method_3780();
            if(!privateWorld(server,world)||playChannel.get(handler)!=channel||!exactLoadedBed(world)
                ||legacyWarningActive(world)||!validTransport(server,world,player,handler,channel,entered.signed())||!original(world,target))return false;
            var now=host.current(server,world,player,target,tick);
            return entered.same(now)&&validSeat(now,entered.signed(),target,tick)&&server.method_3780()==tick
                &&player.field_13987==handler&&playChannel.get(handler)==channel&&boundCurrent(tick)&&boundCommercial(tick);
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return false;}
        finally{checking=false;}
    }
    private static boolean pins(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String ver){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->ver.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean exactLoadedBed(class_3218 w){
        // Authored native terrain: 3x3 andesite and three blocks of headroom;
        // plain load-state check before any block read, no native chunk acquisition.
        for(int x=-1296;x<=-1294;x++)for(int z=-448;z<=-446;z++)
            if(!w.method_8398().method_12123(x>>4,z>>4))return false;
        for(int x=-1296;x<=-1294;x++)for(int z=-448;z<=-446;z++){
            var floor=w.method_8320(new class_2338(x,104,z)).method_26204();
            if(!"minecraft:andesite".equals(class_7923.field_41175.method_10221(floor).toString()))return false;
            for(int y=105;y<=107;y++)if(!w.method_8320(new class_2338(x,y,z)).method_26215())return false;
        }
        return true;
    }
    private static boolean legacyWarningActive(class_3218 w){
        var board=w.method_8428();
        var objective=board.method_1170("owzw_on");
        if(objective==null)return false;
        var row=board.method_55430(class_9015.method_55422("#private"),objective);
        // Can only deny; the scripted score never authorizes this native observer.
        return row!=null&&row.method_55397()!=0;
    }
    private static boolean territory(net.minecraft.class_1297 e){
        double x=e.method_23317(),y=e.method_23318(),z=e.method_23321();
        return x>=-1301&&x<-1288&&y>=100&&y<111&&z>=-453&&z<-440;
    }
    private boolean contact(){
        if(!territory(player)||!territory(target)||!player.method_24828())return false;
        double x=player.method_23317()-target.method_23317(),z=player.method_23321()-target.method_23321(),
               y=player.method_23318()-target.method_23318();
        return x*x+y*y+z*z<=16&&player.method_6057(target)&&target.method_6057(player);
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
            if(state.hasContact()&&state.endTick(server.method_3780(),target,contact())&&ACTIVE.get()==this
                &&exact()&&contact()&&ACTIVE.get()==this&&HuntControlSlots.beginEffect(control)){
                try{
                    if(ACTIVE.get()==this&&HuntControlSlots.current(control))
                        player.method_7353(class_2561.method_43470("Swinub is warning you. Step back to disengage."),true);
                }finally{HuntControlSlots.endEffect(control);}
            }
        }catch(RuntimeException|LinkageError unavailable){retire();}
    }
}
