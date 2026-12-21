package origins.quarry.charmander;

import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1282;
import net.minecraft.class_1293;
import net.minecraft.class_1294;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_2767;
import net.minecraft.class_2960;
import net.minecraft.class_3414;
import net.minecraft.class_3419;
import net.minecraft.class_6880;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_7923;
import net.minecraft.class_2398;
import net.minecraft.class_8111;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;
import origins.population.signed.NewCommercialBoundSpecimen;
import origins.hunt.control.HuntControlReturnWindow;

/** F065 private thermal warning and separately approved dormant hostile proposal. */
final class QuarryNativeCharmanderHeat {
    private static final String ARCHIVE="9764d7ed7df2bd201c7c012c21eed23cf6515a9ffcb76f291f035f1922533bcc";
    private static final String COMMERCIAL_ARCHIVE="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    private static final String REGION="21957604daba490af02eaea63c271bb9684c59eabd483db002ad73eb0c91c99f";
    private static final AtomicReference<QuarryNativeCharmanderHeat> ACTIVE=new AtomicReference<>();
    private static final HuntControlReturnWindow RECOVERY=new HuntControlReturnWindow();
    private static long generation;private static boolean preparing;
    private enum Hooks{NEW,BANK,POISONED}private static Hooks hooks=Hooks.NEW;
    record Lease(UUID deployment,UUID retainedWorld,UUID encounter,Object independentlyApprovedOptIn,
                 class_7822 session,Pokemon original,String archive,String region,int realm,int level,long serial,int until){
        boolean same(Lease x){return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)
            &&encounter.equals(x.encounter)&&independentlyApprovedOptIn==x.independentlyApprovedOptIn&&session==x.session&&original==x.original
            &&archive.equals(x.archive)&&region.equals(x.region)&&realm==x.realm&&level==x.level&&serial==x.serial&&until==x.until;}
    }
    @FunctionalInterface interface PrivateHost{
        /** Independently approved retained F065 candidate, exact map/realm/owner/session.
         * Agent-reviewed species design is not permission. No installed host exists. */
        Lease current(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,int tick);
        default boolean approvedCommercialWarmLee(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int tick){return false;}
        default boolean approvedCommercialHostileHeat(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int tick){return false;}
        default boolean approvedWarmLee(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int tick){return false;}
        default boolean approvedHostileHeat(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int tick){return false;}
    }
    record HeatReceipt(UUID deployment,UUID world,UUID encounter,UUID actor,UUID entity,UUID pokemon,int tick,int before,int after){
        boolean exact(){return before<=0&&after==20;}
    }
    record CommercialHeatReceipt(HeatReceipt effect,String archive,String region){
        boolean exact(){return effect!=null&&effect.exact()&&mapPins(true,archive,region);}
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final PokemonEntity charm;private final class_3244 handler;private final class_2535 transport;private final Field channel;
    private final PrivateHost host;private final Lease lease;private final boolean hostile,commercial;private final NewCommercialBoundSpecimen bound;
    private final HuntControlSlots.Ticket slot;private final UUID account,body,pokemon;
    private final CharmanderHeatWindow window=new CharmanderHeatWindow();
    private boolean checking,writing;private volatile boolean closed;private volatile HeatReceipt receipt;private volatile CommercialHeatReceipt commercialReceipt;
    private QuarryNativeCharmanderHeat(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Field f,class_2535 c,
            PrivateHost h,Lease l,HuntControlSlots.Ticket control,boolean hostile,boolean commercial,NewCommercialBoundSpecimen bound){
        server=s;world=w;actor=a;charm=g;channel=f;transport=c;host=h;lease=l;slot=control;this.hostile=hostile;this.commercial=commercial;this.bound=bound;
        handler=a.field_13987;account=a.method_5667();body=g.method_5667();pokemon=l.original().getUuid();
    }
    static synchronized QuarryNativeCharmanderHeat armWarning(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h){
        return arm(requested,s,w,a,g,h,false,false,null);
    }
    static synchronized QuarryNativeCharmanderHeat armHostileProposal(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h){
        return arm(requested,s,w,a,g,h,true,false,null);
    }
    static synchronized QuarryNativeCharmanderHeat armCommercialWarning(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h){
        return null; // former proof-only scope cannot bypass retained B/fleet
    }
    static synchronized QuarryNativeCharmanderHeat armCommercialHostileProposal(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h){
        return null; // former proof-only scope cannot bypass retained B/fleet
    }
    static synchronized QuarryNativeCharmanderHeat armCommercialWarningBound(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h,NewCommercialBoundSpecimen bound){
        return arm(requested,s,w,a,g,h,false,true,bound);
    }
    static synchronized QuarryNativeCharmanderHeat armCommercialHostileBound(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h,NewCommercialBoundSpecimen bound){
        return arm(requested,s,w,a,g,h,true,true,bound);
    }
    private static boolean held(boolean commercial,NewCommercialBoundSpecimen bound,class_3218 w,PokemonEntity g,Lease l){
        return commercial?bound!=null&&bound.matches(l.deployment(),l.retainedWorld(),"F065",g.method_5667(),l.original().getUuid(),l.archive(),l.region(),w.method_8510()):bound==null;
    }
    private static QuarryNativeCharmanderHeat arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h,boolean hostile,boolean commercial,NewCommercialBoundSpecimen bound){
        if(!requested||commercial&&bound==null||s==null||w==null||a==null||g==null||h==null||!s.method_18854()||ACTIVE.get()!=null||preparing||hooks==Hooks.POISONED)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||a.field_13987==null||!original(w,g)||!terrain(w)||!bed(g))return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var c=(class_2535)f.get(a.field_13987);
            if(!securePlayer(s,w,a,a.field_13987,c,a.method_45163()))return null;
            int now=s.method_3780();var l=h.current(s,w,a,g,now);
            if(!valid(l,now,commercial)||!held(commercial,bound,w,g,l)||!mapApproval(commercial,h,s,w,a,g,l,now)||hostile&&!hostileApproval(commercial,h,s,w,a,g,l,now)
                ||l.serial()<=generation||l.session()!=a.method_45163()||l.original()!=g.getPokemon()
                ||!RECOVERY.available(l.retainedWorld(),g.method_5667(),l.original().getUuid(),w.method_8510()))return null;
            var control=HuntControlSlots.reserve(HuntControlSlots.Kind.QUARRY_CHARMANDER,new HuntControlSlots.Scope(
                s,w,a,a.field_13987,l.session(),g,l.original(),l.deployment(),a.method_5667(),g.method_5667(),l.original().getUuid()));
            if(control==null)return null;
            var self=new QuarryNativeCharmanderHeat(s,w,a,g,f,c,h,l,control,hostile,commercial,bound);boolean committed=false;
            try{
                if(!self.current(now))return null;
                if(hooks==Hooks.NEW){hooks=Hooks.POISONED;register();hooks=Hooks.BANK;}
                committed=self.current(now)&&ACTIVE.compareAndSet(null,self);
                if(committed)generation=l.serial();return committed?self:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    private static void register(){
        ServerTickEvents.END_WORLD_TICK.register(w->{var a=ACTIVE.get();if(a!=null&&w==a.world&&a.server.method_18854())a.tick();});
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e,source,amount)->{var a=ACTIVE.get();if(a!=null&&(e==a.actor||e==a.charm))a.close();return true;});
        ServerLivingEntityEvents.AFTER_DEATH.register((e,source)->{var a=ACTIVE.get();if(a!=null&&(e==a.actor||e==a.charm))a.close();});
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{var a=ACTIVE.get();if(a!=null&&w==a.world&&(e==a.actor||e==a.charm))a.close();});
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{var a=ACTIVE.get();if(a!=null&&a.handler==h&&a.server==s)a.close();});
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{var a=ACTIVE.get();if(a!=null&&a.server==s)a.close();});
    }
    void close(){closed=true;HuntControlSlots.markClosing(slot);ACTIVE.compareAndSet(this,null);HuntControlSlots.finishRelease(slot);}
    HeatReceipt receipt(){return receipt;}
    CommercialHeatReceipt commercialReceipt(){return commercialReceipt;}
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    static boolean mapPins(String archive,String region){return ARCHIVE.equals(archive)&&REGION.equals(region);}
    static boolean mapPins(boolean commercial,String archive,String region){return (commercial?COMMERCIAL_ARCHIVE:ARCHIVE).equals(archive)&&REGION.equals(region);}
    private static boolean mapApproval(boolean commercial,PrivateHost h,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int t){
        return commercial?h.approvedCommercialWarmLee(s,w,a,g,l,t):h.approvedWarmLee(s,w,a,g,l,t);
    }
    private static boolean hostileApproval(boolean commercial,PrivateHost h,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int t){
        return commercial?h.approvedCommercialHostileHeat(s,w,a,g,l,t):h.approvedHostileHeat(s,w,a,g,l,t);
    }
    private static boolean valid(Lease l,int t,boolean commercial){return l!=null&&id(l.deployment())&&id(l.retainedWorld())&&id(l.encounter())&&l.independentlyApprovedOptIn()!=null
        &&l.session()!=null&&l.original()!=null&&mapPins(commercial,l.archive(),l.region())&&l.realm()==3&&l.level()>=4&&l.level()<=10
        &&l.serial()>0&&t>=0&&l.until()>t&&l.until()-(long)t<=240;}
    private boolean nativeBinding(int t)throws ReflectiveOperationException{
        return !closed&&HuntControlSlots.current(slot)&&server.method_3780()==t&&runtime(server,world)
            &&channel.get(handler)==transport&&securePlayer(server,world,actor,handler,transport,lease.session())
            &&account.equals(actor.method_5667())&&original(world,charm)&&lease.original()==charm.getPokemon()
            &&body.equals(charm.method_5667())&&pokemon.equals(charm.getPokemon().getUuid())&&valid(lease,t,commercial)&&held(commercial,bound,world,charm,lease)&&terrain(world);
    }
    private boolean current(int t)throws ReflectiveOperationException{
        if(closed||checking)return false;checking=true;
        try{return nativeBinding(t)&&lease.same(host.current(server,world,actor,charm,t))&&mapApproval(commercial,host,server,world,actor,charm,lease,t)
            &&(!hostile||hostileApproval(commercial,host,server,world,actor,charm,lease,t))&&nativeBinding(t);}
        finally{checking=false;}
    }
    private static boolean runtime(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        return cfg.field_16813&&cfg.field_39018&&cfg.field_16805&&!cfg.field_16818&&!cfg.field_16819&&!cfg.field_16806
            &&!cfg.field_44985&&"127.0.0.1".equals(cfg.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(cfg.field_16820)&&s.method_3760().method_14614();
    }
    private static boolean securePlayer(MinecraftServer s,class_3218 w,class_3222 a,class_3244 h,class_2535 c,class_7822 signed){
        if(h==null||c==null||signed==null||signed.method_51466()||!id(signed.comp_1085())||a.field_13987!=h
            ||h.method_32311()!=a||a.method_45163()!=signed||a.method_37908()!=w||a.method_31481()||!a.method_5805()
            ||a.field_13974.method_14257()!=class_1934.field_9216||PlayerExtensionsKt.isInBattle(a)
            ||!c.method_10758()||!c.method_10771()||c.method_10756())return false;
        var profile=a.method_7334();var mgr=s.method_3760();var peer=c.method_10755();
        return profile!=null&&a.method_5667().equals(profile.getId())&&mgr.method_14602(a.method_5667())==a
            &&mgr.method_14587(profile)&&!mgr.method_14569(profile)
            &&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
    }
    private static boolean original(class_3218 w,PokemonEntity l){
        var p=l.getPokemon();
        return l.method_37908()==w&&w.method_14190(l.method_5667())==l&&!l.method_31481()&&l.method_5805()
            &&l.getBattleId()==null&&!l.isBattling()&&!l.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==4
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()&&p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:charmander".equals(p.getSpecies().getResourceIdentifier().toString());
    }
    private static boolean versions(){
        return release("minecraft","1.21.1")&&release("fabricloader","0.20.1")
            &&release("fabric-api","0.116.19+1.21.1")&&release("cobblemon","1.8.4+1.21.1");
    }
    private static boolean release(String id,String v){
        return FabricLoader.getInstance().getModContainer(id).map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean tread(class_3218 w,int x,int y,int z,String requiredFloor){
        if(!w.method_8398().method_12123(x>>4,z>>4))return false;
        var b=w.method_8320(new class_2338(x,y-1,z)).method_26204();
        var floor=class_7923.field_41175.method_10221(b).toString();
        if(!requiredFloor.equals(floor))return false;
        for(int i=0;i<3;i++)if(!w.method_8320(new class_2338(x,y+i,z)).method_26215())return false;
        return true;
    }
    private record Tread(int x,int y,int z,String floor){}
    private static final Tread[] TREADS={new Tread(-2009,78,1605,"minecraft:smooth_basalt"),
        new Tread(-2005,77,1608,"minecraft:smooth_basalt"),
        new Tread(-2005,77,1609,"minecraft:smooth_basalt"),
        new Tread(-2005,77,1610,"minecraft:smooth_basalt"),
        new Tread(-2004,77,1608,"minecraft:smooth_basalt"),
        new Tread(-2004,77,1609,"minecraft:smooth_basalt"),
        new Tread(-2004,77,1610,"minecraft:smooth_basalt"),
        new Tread(-2003,77,1608,"minecraft:smooth_basalt"),
        new Tread(-2003,77,1609,"minecraft:smooth_basalt"),
        new Tread(-2003,77,1610,"minecraft:smooth_basalt"),
        new Tread(-2006,78,1608,"minecraft:andesite"),
        new Tread(-2006,78,1609,"minecraft:tuff"),
        new Tread(-2006,78,1610,"minecraft:tuff"),
        new Tread(-2007,78,1608,"minecraft:andesite"),
        new Tread(-2007,78,1609,"minecraft:tuff"),
        new Tread(-2007,78,1610,"minecraft:tuff")};
    private static final class_2338[] RAYS={new class_2338(-2009,79,1605),
        new class_2338(-2008,79,1605),
        new class_2338(-2008,79,1606),
        new class_2338(-2008,78,1606),
        new class_2338(-2007,78,1606),
        new class_2338(-2007,78,1607),
        new class_2338(-2006,78,1607),
        new class_2338(-2006,78,1608),
        new class_2338(-2005,78,1608),
        new class_2338(-2005,77,1608),
        new class_2338(-2005,77,1609),
        new class_2338(-2004,77,1609),
        new class_2338(-2006,79,1608),
        new class_2338(-2005,79,1608),
        new class_2338(-2005,78,1609),
        new class_2338(-2006,79,1609),
        new class_2338(-2005,79,1609),
        new class_2338(-2006,79,1610),
        new class_2338(-2005,79,1610),
        new class_2338(-2005,78,1610)};
    private static boolean terrain(class_3218 w){
        for(var q:TREADS)if(!tread(w,q.x(),q.y(),q.z(),q.floor()))return false;
        for(var q:RAYS)if(!w.method_8398().method_12123(q.method_10263()>>4,q.method_10260()>>4)||!w.method_8320(q).method_26215())return false;
        return true;
    }
    private static boolean bed(PokemonEntity g){
        var b=g.method_5829();
        return g.method_24828()&&CharmanderHeatWindow.bed(g.method_23317(),g.method_23318(),g.method_23321())
            &&Double.isFinite(b.field_1323+b.field_1320+b.field_1321+b.field_1324+b.field_1322+b.field_1325)
            &&b.field_1320>b.field_1323&&b.field_1324>b.field_1321&&b.field_1325>b.field_1322
            &&b.field_1320-b.field_1323<=.801&&b.field_1324-b.field_1321<=.801&&b.field_1325-b.field_1322<=1.301
            &&b.field_1323>=-2005&&b.field_1320<=-2002&&b.field_1321>=1608&&b.field_1324<=1611&&b.field_1322>=76.9&&b.field_1325<=78.5;
    }
    private boolean exposed(){
        if(!bed(charm)||!actor.method_24828()||charm.method_5968()!=null
            ||!CharmanderHeatWindow.contact(actor.method_23317(),actor.method_23318(),actor.method_23321())
            ||!actor.method_6057(charm)||!charm.method_6057(actor)||!PlayerLookup.tracking(charm).stream().anyMatch(p->p==actor))return false;
        for(var p:world.method_18456())if(p!=actor&&p.method_5805()&&Math.abs(p.method_23318()-77)<4
            &&Math.hypot(p.method_23317()+2003.5,p.method_23321()-1609.5)<8)return false;
        var nav=charm.getNavigation();
        return nav.method_6357()&&nav.method_6345()==null&&nav.method_6355()==null;
    }
    private boolean cue(){
        handler.method_14364(new class_2767(class_6880.method_40223(class_3414.method_47908(
            class_2960.method_60655("cobblemon","pokemon.charmander.cry"))),class_3419.field_15254,
            charm.method_23317(),charm.method_23318()+.6,charm.method_23321(),.6f,1f,0L));
        boolean delivered=true;
        for(int i=0;i<5;i++){
            double z=charm.method_23321()-.4+i*.2;
            delivered&=world.method_14166(actor,class_2398.field_11240,false,charm.method_23317()-.35,charm.method_23318()+.6,z,1,0,0,0,0);
        }
        return delivered;
    }
    private void tick(){
        if(closed||checking||writing)return;
        try{
            int now=server.method_3780();if(!current(now)){close();return;}
            var intent=window.tick(now,exposed(),hostile);
            if(intent==CharmanderHeatWindow.Intent.END){close();return;}
            if(intent==CharmanderHeatWindow.Intent.NONE)return;
            if(!current(now)||!exposed()||!HuntControlSlots.beginEffect(slot)){close();return;}
            writing=true;
            try{
                if(!nativeBinding(now)||!exposed()){close();return;}
                if(intent==CharmanderHeatWindow.Intent.WARN){
                    if(!RECOVERY.reserve(lease.retainedWorld(),body,pokemon,world.method_8510(),120)||!window.warned(now,cue()))close();
                    return;
                }
                // Warning-only arm is structurally excluded from this write.
                // One absolute fire-timer write, no existing fire extension,
                // no block ignition or direct entity damage call, no retries.
                if(!hostile||actor.method_31549().field_7480||actor.method_20802()>0||!hostileApproval(commercial,host,server,world,actor,charm,lease,now)
                    ||!nativeBinding(now)||!exposed()){close();return;}
                int before=actor.method_20802();if(actor.method_31549().field_7480||before>0){close();return;}
                actor.method_20803(20);
                var delivered=new HeatReceipt(lease.deployment(),lease.retainedWorld(),lease.encounter(),account,body,pokemon,now,before,actor.method_20802());
                if(commercial)commercialReceipt=new CommercialHeatReceipt(delivered,lease.archive(),lease.region());
                else receipt=delivered;
                close();
            }finally{writing=false;HuntControlSlots.endEffect(slot);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
}
