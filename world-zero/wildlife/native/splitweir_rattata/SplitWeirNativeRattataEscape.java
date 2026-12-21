package origins.splitweir.rattata;

import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_7;
import net.minecraft.class_9;
import net.minecraft.class_11;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_238;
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
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;
import origins.hunt.control.HuntControlReturnWindow;
import origins.population.signed.RattataBoundSpecimen;
import origins.population.signed.CommercialBoundSpecimen;
import net.minecraft.class_1282;
import net.minecraft.class_8111;
import static origins.splitweir.rattata.RattataWoundEscape.*;

/** Exact combined F006 genuine wound response, no spawn, target, damage or reward authority. */
final class SplitWeirNativeRattataEscape {
    private static final String ARCHIVE="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    private static final String COMMERCIAL_ARCHIVE="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    private static final String REGION="dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7";
    private static final AtomicReference<SplitWeirNativeRattataEscape> ACTIVE=new AtomicReference<>();
    private static long generation;
    private static final HuntControlReturnWindow RECOVERY=new HuntControlReturnWindow();
    private static boolean preparing;
    private enum Hooks{NEW,BANK,POISONED}
    private static Hooks hooks=Hooks.NEW;
    record Lease(UUID deployment,UUID retainedWorld,UUID encounter,Object independentlyApprovedOptIn,
                 class_7822 session,Pokemon original,String archive,String region,int realm,int level,long serial,int until){
        boolean same(Lease x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)&&encounter.equals(x.encounter)
                &&independentlyApprovedOptIn==x.independentlyApprovedOptIn&&session==x.session&&original==x.original
                &&archive.equals(x.archive)&&region.equals(x.region)&&realm==x.realm&&level==x.level&&serial==x.serial&&until==x.until;
        }
    }
    @FunctionalInterface interface PrivateHost{
        /** Independently approved retained managed F006 native original, exact
         * combined map, issued Moltres player/session and opt-in. No installed host. */
        Lease current(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity rattata,int tick);
        default boolean approvedCommercialMap(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity rattata,Lease exact,int tick){return false;}
        default boolean approvedSplitWeir(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity rattata,Lease exact,int tick){return false;}
    }
    private record Flight(class_11 path,int tick,boolean home){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 player;
    private final PokemonEntity rattata;private final class_3244 handler;private final class_2535 transport;private final Field channel;
    private final PrivateHost host;private final Lease lease;private final UUID account,body,pokemon;
    private final HuntControlSlots.Ticket slot;private final RattataBoundSpecimen bound;private final CommercialBoundSpecimen commercial;private final RattataWoundEscape wound=new RattataWoundEscape();
    private boolean checking,writing,cleaning;private volatile boolean closing;
    private Flight flight;private int lastMovementCheck=-1;
    private SplitWeirNativeRattataEscape(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Field f,
            class_2535 c,PrivateHost h,Lease l,HuntControlSlots.Ticket control,RattataBoundSpecimen bound,CommercialBoundSpecimen commercial){
        server=s;world=w;player=a;rattata=g;channel=f;transport=c;host=h;lease=l;slot=control;this.bound=bound;this.commercial=commercial;handler=a.field_13987;
        account=a.method_5667();body=g.method_5667();pokemon=l.original().getUuid();
    }
    static synchronized SplitWeirNativeRattataEscape arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateHost h){
        // Legacy proof-only method remains closed; it cannot bypass durable custody.
        return null;
    }
    static synchronized SplitWeirNativeRattataEscape armBound(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateHost h,RattataBoundSpecimen bound){
        return armExact(requested,s,w,a,g,h,bound,null);
    }
    static synchronized SplitWeirNativeRattataEscape armCommercialBound(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateHost h,CommercialBoundSpecimen commercial){
        return armExact(requested,s,w,a,g,h,null,commercial);
    }
    private static SplitWeirNativeRattataEscape armExact(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateHost h,RattataBoundSpecimen bound,CommercialBoundSpecimen commercial){
        if(!requested||(bound==null)==(commercial==null)||s==null||w==null||a==null||g==null||h==null||!s.method_18854()||ACTIVE.get()!=null||preparing||hooks==Hooks.POISONED)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||legacyPresent(w)||!versions()||a.field_13987==null||!original(w,g)||!at(g,BED)||!terrain(w))return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var c=(class_2535)f.get(a.field_13987);
            if(!securePlayer(s,w,a,a.field_13987,c,a.method_45163()))return null;
            int now=s.method_3780();var l=h.current(s,w,a,g,now);
            if(!valid(l,now,commercial!=null)||!custody(bound,commercial,w,g,l)||!mapApproval(commercial!=null,h,s,w,a,g,l,now)||l.serial()<=generation||l.session()!=a.method_45163()||l.original()!=g.getPokemon()||!RECOVERY.available(l.retainedWorld(),g.method_5667(),l.original().getUuid(),w.method_8510()))return null;
            var control=HuntControlSlots.reserve(HuntControlSlots.Kind.SPLITWEIR_RATTATA,new HuntControlSlots.Scope(
                s,w,a,a.field_13987,l.session(),g,l.original(),l.deployment(),a.method_5667(),g.method_5667(),l.original().getUuid()));
            if(control==null)return null;
            var self=new SplitWeirNativeRattataEscape(s,w,a,g,f,c,h,l,control,bound,commercial);boolean committed=false;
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
        ServerTickEvents.START_WORLD_TICK.register(w->{var a=ACTIVE.get();if(a!=null)a.beforeWorldMovement(w);});
        ServerTickEvents.END_WORLD_TICK.register(w->{var a=ACTIVE.get();if(a!=null)a.endWorldTick(w);});
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{var a=ACTIVE.get();if(a!=null&&a.handler==h&&a.server==s)a.close();});
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{var a=ACTIVE.get();if(a!=null&&a.world==w&&(e==a.player||e==a.rattata))a.close();});
        ServerLivingEntityEvents.ALLOW_DAMAGE.register(SplitWeirNativeRattataEscape::before);
        ServerLivingEntityEvents.AFTER_DAMAGE.register(SplitWeirNativeRattataEscape::after);
        ServerLivingEntityEvents.AFTER_DEATH.register((e,source)->{var a=ACTIVE.get();if(a!=null&&(e==a.player||e==a.rattata))a.close();});
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{var a=ACTIVE.get();if(a!=null&&a.server==s)a.close();});
    }
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    static boolean mapPins(String archive,String region){return ARCHIVE.equals(archive)&&REGION.equals(region);}
    static boolean mapPins(boolean commercial,String archive,String region){return (commercial?COMMERCIAL_ARCHIVE:ARCHIVE).equals(archive)&&REGION.equals(region);}
    private static boolean custody(RattataBoundSpecimen bound,CommercialBoundSpecimen commercial,class_3218 w,PokemonEntity g,Lease l){
        return commercial!=null?bound==null&&commercial.matches(l.deployment(),l.retainedWorld(),"F006",g.method_5667(),l.original().getUuid(),l.archive(),l.region(),w.method_8510())
            :bound!=null&&bound.matches(l.deployment(),l.retainedWorld(),g.method_5667(),l.original().getUuid(),l.archive(),l.region(),w.method_8510());
    }
    private static boolean mapApproval(boolean commercial,PrivateHost h,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int t){
        return commercial?h.approvedCommercialMap(s,w,a,g,l,t):h.approvedSplitWeir(s,w,a,g,l,t);
    }
    private static boolean valid(Lease l,int t,boolean commercial){
        return l!=null&&id(l.deployment())&&id(l.retainedWorld())&&id(l.encounter())&&l.independentlyApprovedOptIn()!=null
            &&l.session()!=null&&l.original()!=null&&mapPins(commercial,l.archive(),l.region())
            &&l.realm()==3&&l.level()>=1&&l.level()<=10&&l.serial()>0&&t>=0&&l.until()>t&&l.until()-(long)t<=240;
    }
    private boolean nativeBinding(int t)throws ReflectiveOperationException{
        return !closing&&server.method_3780()==t&&HuntControlSlots.current(slot)&&runtime(server,world)&&!legacyPresent(world)
            &&channel.get(handler)==transport&&securePlayer(server,world,player,handler,transport,lease.session())
            &&account.equals(player.method_5667())&&original(world,rattata)&&lease.original()==rattata.getPokemon()
            &&body.equals(rattata.method_5667())&&pokemon.equals(rattata.getPokemon().getUuid())&&valid(lease,t,commercial!=null)
            &&custody(bound,commercial,world,rattata,lease)&&terrain(world);
    }
    private boolean current(int t)throws ReflectiveOperationException{
        if(checking||closing)return false;
        checking=true;
        try{return nativeBinding(t)&&lease.same(host.current(server,world,player,rattata,t))
            &&mapApproval(commercial!=null,host,server,world,player,rattata,lease,t)&&nativeBinding(t);}
        finally{checking=false;}
    }
    private static boolean legacyPresent(class_3218 w){
        var b=w.method_8428();
        return b.method_1170("owos_gate")!=null||b.method_1170("owos_spent")!=null
            ||b.method_1170("owos_result")!=null||b.method_1170("owos_request")!=null;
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
    private static boolean original(class_3218 w,PokemonEntity g){
        var p=g.getPokemon();
        return g.method_37908()==w&&w.method_14190(g.method_5667())==g&&!g.method_31481()&&g.method_5805()
            &&g.getBattleId()==null&&!g.isBattling()&&!g.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==1
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()&&p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:rattata".equals(p.getSpecies().getResourceIdentifier().toString());
    }
    private static boolean versions(){
        return release("minecraft","1.21.1")&&release("fabricloader","0.20.1")
            &&release("fabric-api","0.116.19+1.21.1")&&release("cobblemon","1.8.4+1.21.1");
    }
    private static boolean release(String id,String name){
        return FabricLoader.getInstance().getModContainer(id).map(m->name.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean tread(class_3218 w,int x,int y,int z,String floor){
        if(!w.method_8398().method_12123(x>>4,z>>4))return false;
        var b=w.method_8320(new class_2338(x,y-1,z)).method_26204();
        if(!floor.equals(class_7923.field_41175.method_10221(b).toString()))return false;
        for(int i=0;i<3;i++)if(!w.method_8320(new class_2338(x,y+i,z)).method_26215())return false;
        return true;
    }
    private record Tread(int x,int y,int z,String floor){}
    private static final Tread[] TREADS={new Tread(-843,93,685,"minecraft:terracotta"),
        new Tread(-838,91,686,"minecraft:clay"),
        new Tread(-838,91,687,"minecraft:clay"),
        new Tread(-838,91,688,"minecraft:clay"),
        new Tread(-837,91,686,"minecraft:clay"),
        new Tread(-837,91,687,"minecraft:clay"),
        new Tread(-837,91,688,"minecraft:clay"),
        new Tread(-836,91,686,"minecraft:clay"),
        new Tread(-836,91,687,"minecraft:clay"),
        new Tread(-836,91,688,"minecraft:clay"),
        new Tread(-839,91,687,"minecraft:terracotta"),
        new Tread(-835,91,687,"minecraft:terracotta")};
    private static final class_2338[] RAYS={new class_2338(-843,94,685),
        new class_2338(-842,94,685),
        new class_2338(-842,93,685),
        new class_2338(-841,93,686),
        new class_2338(-840,93,686),
        new class_2338(-840,92,686),
        new class_2338(-839,92,686),
        new class_2338(-838,92,687),
        new class_2338(-838,91,687),
        new class_2338(-837,91,687),
        new class_2338(-839,92,687),
        new class_2338(-837,92,687)};
    private static boolean terrain(class_3218 w){
        for(var q:TREADS)if(!tread(w,q.x(),q.y(),q.z(),q.floor()))return false;
        for(var q:RAYS)if(!w.method_8398().method_12123(q.method_10263()>>4,q.method_10260()>>4)||!w.method_8320(q).method_26215())return false;
        return true;
    }
    private static boolean at(PokemonEntity g,Cell c){return g.method_24828()&&center(g.method_23317(),g.method_23318(),g.method_23321(),c);}
    private boolean exposed(){
        return at(rattata,BED)&&player.method_24828()&&rattata.method_5968()==null
            &&westernContact(player.method_23317(),player.method_23318(),player.method_23321())
            &&player.method_6057(rattata)&&rattata.method_6057(player)
            &&PlayerLookup.tracking(rattata).stream().anyMatch(p->p==player);
    }
    private boolean direct(class_1282 source){
        return source!=null&&source.method_49708(class_8111.field_42320)&&source.method_5526()==player&&source.method_5529()==player;
    }
    private static boolean before(class_1309 victim,class_1282 source,float incoming){
        var a=ACTIVE.get();if(a==null)return true;
        if(victim==a.player){a.close();return true;}
        if(victim!=a.rattata||!a.server.method_18854())return true;
        if(a.checking||a.writing||a.flight!=null){a.close();return true;}
        try{
            int now=a.server.method_3780();float hp=victim.method_6032();
            a.wound.before(now,source,hp,incoming,a.flight==null&&a.current(now)&&a.direct(source)&&a.exposed()
                &&Float.floatToIntBits(hp)==Float.floatToIntBits(victim.method_6032()));
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){a.close();}
        return true;
    }
    private static void after(class_1309 victim,class_1282 source,float base,float dealt,boolean blocked){
        var a=ACTIVE.get();if(a==null||victim!=a.rattata||!a.server.method_18854())return;
        if(a.checking||a.writing||a.flight!=null){a.close();return;}
        try{
            int now=a.server.method_3780();float hp=victim.method_6032();
            a.wound.after(now,source,hp,base,dealt,blocked,a.flight==null&&a.current(now)&&a.direct(source)&&a.exposed()
                &&Float.floatToIntBits(hp)==Float.floatToIntBits(victim.method_6032()));
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){a.close();}
    }
    private boolean safe(){
        var b=rattata.method_5829();
        if(!Double.isFinite(b.field_1323+b.field_1320+b.field_1321+b.field_1324+b.field_1322+b.field_1325)
            ||b.field_1320<=b.field_1323||b.field_1324<=b.field_1321||b.field_1325<=b.field_1322
            ||!rattata.method_24828()||rattata.method_5968()!=null||!terrain(world)
            ||b.field_1323<-837||b.field_1320>-834||b.field_1321<687||b.field_1324>688||b.field_1322<90.9||b.field_1325>91.7
            ||b.field_1320-b.field_1323>.601||b.field_1324-b.field_1321>.601||b.field_1325-b.field_1322>.501)return false;
        var volume=new class_238(-837,90.8,687,-834,93,688);
        if(!world.method_8333(rattata,volume,e->e instanceof class_1309&&e.method_5805()).isEmpty())return false;
        for(var p:world.method_18456()){
            if(!p.method_5805())continue;
            if(p!=player&&Math.abs(p.method_23318()-Y)<4&&Math.hypot(p.method_23317()+836.5,p.method_23321()-687.5)<8)return false;
        }
        return true;
    }
    private boolean farForReturn(){
        for(var p:world.method_18456())if(p.method_5805()&&Math.abs(p.method_23318()-Y)<4&&Math.hypot(p.method_23317()+836.5,p.method_23321()-687.5)<4.5)return false;
        return true;
    }
    private static class_9 node(Cell p){
        var n=new class_9(p.x(),Y,p.z());
        n.field_41=class_7.field_12;
        return n;
    }
    private boolean stop(){
        var old=flight;
        if(old==null)return true;
        if(cleaning)return false;
        cleaning=true;
        try{
            if(!original(world,rattata)||rattata.getPokemon()!=lease.original()){flight=null;return true;}
            var nav=rattata.getNavigation();
            if(nav.method_6345()==old.path())nav.method_6340();
            if(nav.method_6345()==old.path()&&!nav.method_6357())return false;
            flight=null;return true;
        }catch(RuntimeException|LinkageError unavailable){return false;}
        finally{cleaning=false;}
    }
    void close(){
        closing=true;
        HuntControlSlots.markClosing(slot);
        if(server.method_18854()&&!writing&&!cleaning&&stop()&&ACTIVE.compareAndSet(this,null))HuntControlSlots.finishRelease(slot);
    }
    private void launch(net.minecraft.class_1408 nav,boolean home,int now){
        var end=home?BED:REFUGE;
        var route=home?List.of(node(REFUGE),node(MIDDLE),node(BED)):List.of(node(BED),node(MIDDLE),node(REFUGE));
        var path=new class_11(new ArrayList<>(route),new class_2338(end.x(),Y,end.z()),true);
        flight=new Flight(path,now,home);lastMovementCheck=now;
        boolean launched=nav.method_6334(path,home?.65:.85);
        if(nav.method_6345()!=path){flight=null;close();}
        else if(!launched)close();
    }
    void beforeWorldMovement(class_3218 actual){
        if(actual!=world||!server.method_18854())return;
        if(closing){close();return;}var own=flight;if(own==null)return;
        try{
            int now=server.method_3780();if(now==lastMovementCheck)return;
            boolean contiguous=now-(long)lastMovementCheck==1;lastMovementCheck=now;
            var nav=rattata.getNavigation();
            if(!current(now)||!contiguous||now-(long)own.tick()>20||!safe()||own.home()&&!farForReturn()
                ||nav.method_6345()!=own.path()||nav.method_6357())close();
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
    void endWorldTick(class_3218 actual){
        if(actual!=world||!server.method_18854()||ACTIVE.get()!=this||checking||writing)return;
        if(closing){close();return;}
        try{
            int now=server.method_3780();if(!current(now)){close();return;}
            var nav=rattata.getNavigation();
            if(flight!=null){
                var own=flight;
                if(at(rattata,own.home()?BED:REFUGE)){
                    if(own.home()){close();return;}
                    if(nav.method_6345()!=own.path()&&(nav.method_6345()!=null||!nav.method_6357()||nav.method_6355()!=null)){close();return;}
                    if(!safe()||!stop()||!wound.arrived(now,false))close();
                    return;
                }
                if(nav.method_6345()!=own.path()||nav.method_6357())close();return;
            }
            if(!nav.method_6357()||nav.method_6345()!=null||nav.method_6355()!=null||rattata.method_5968()!=null){close();return;}
            var intent=wound.tick(now,safe(),farForReturn(),at(rattata,REFUGE));
            if(intent==Intent.ABORT){close();return;}if(intent==Intent.NONE)return;
            boolean home=intent==Intent.RETURN;
            if(!current(now)||!safe()||(home?!farForReturn()||!at(rattata,REFUGE):!exposed())||!HuntControlSlots.beginEffect(slot)){close();return;}
            writing=true;
            try{
                if(!nativeBinding(now)||!safe()||nav.method_6345()!=null||!nav.method_6357()
                    ||(home?!farForReturn()||!at(rattata,REFUGE):!exposed())){close();return;}
                if(!home&&!RECOVERY.reserve(lease.retainedWorld(),body,pokemon,world.method_8510(),120)){close();return;}
                if(!home)handler.method_14364(new class_2767(class_6880.method_40223(class_3414.method_47908(
                    class_2960.method_60655("cobblemon","pokemon.rattata.cry"))),class_3419.field_15254,
                    rattata.method_23317(),rattata.method_23318()+.25,rattata.method_23321(),.6f,1f,0L));
                launch(nav,home,now);
            }finally{writing=false;HuntControlSlots.endEffect(slot);if(closing)close();}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
}
