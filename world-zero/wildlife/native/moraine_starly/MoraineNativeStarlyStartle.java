package origins.moraine.starly;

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
import static origins.moraine.starly.StarlyStartleWindow.*;

/** Optional quiet-observation / startled ground retreat review, not flight, spawn or attack authority. */
final class MoraineNativeStarlyStartle {
    private static final String ARCHIVE="2403d0bb4c15849ab2471623727f72f699e5fcdad5780448aae5dd8fcc73ebbf";
    private static final String REGION="a37a6ec0986988a6b987d00c01d9d5d904249c629750d5c0e3abc0e078f30f3f";
    private static final AtomicReference<MoraineNativeStarlyStartle> ACTIVE=new AtomicReference<>();
    private static long generation;
    private static boolean preparing;
    private enum Hooks { NEW,BANK,POISONED }
    private static Hooks hooks=Hooks.NEW;
    record Lease(UUID deployment,UUID retainedWorld,UUID encounter,Object independentlyApprovedOptIn,
                 class_7822 session,Pokemon original,String archive,String region,int realm,int level,long serial,int until){
        boolean same(Lease x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)&&encounter.equals(x.encounter)
                &&independentlyApprovedOptIn==x.independentlyApprovedOptIn&&session==x.session&&original==x.original
                &&archive.equals(x.archive)&&region.equals(x.region)&&realm==x.realm&&level==x.level&&serial==x.serial&&until==x.until;
        }
    }
    @FunctionalInterface interface PrivateCandidateHost {
        /** Must separately approve F027's exact retained fragment/deployment and issued Articuno account,
         * opt-in, real unowned native managed original, and exclusive ownership. There is no installed host. */
        Lease current(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity starly,int tick);
    }
    private record Flight(class_11 path,int tick){}
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 player;
    private final PokemonEntity starly;
    private final class_3244 handler;
    private final class_2535 transport;
    private final Field channel;
    private final PrivateCandidateHost host;
    private final Lease lease;
    private final UUID account,body,pokemon;
    private final HuntControlSlots.Ticket slot;
    private final StarlyStartleWindow window=new StarlyStartleWindow();
    private boolean checking,writing,cleaning;
    private volatile boolean closing;
    private Flight flight;
    private int lastMovementCheck=-1;
    private MoraineNativeStarlyStartle(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Field f,
            class_2535 c,PrivateCandidateHost h,Lease l,HuntControlSlots.Ticket control){
        server=s;world=w;player=a;starly=g;channel=f;transport=c;host=h;lease=l;slot=control;handler=a.field_13987;
        account=a.method_5667();body=g.method_5667();pokemon=l.original().getUuid();
    }
    static synchronized MoraineNativeStarlyStartle arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h){
        if(!requested||s==null||w==null||a==null||g==null||h==null||!s.method_18854()||ACTIVE.get()!=null||preparing||hooks==Hooks.POISONED)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||a.field_13987==null||!original(w,g)||!at(g,BED)||!terrain(w))return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var c=(class_2535)f.get(a.field_13987);
            if(!securePlayer(s,w,a,a.field_13987,c,a.method_45163()))return null;
            int now=s.method_3780();
            var l=h.current(s,w,a,g,now);
            if(!valid(l,now)||l.serial()<=generation||l.session()!=a.method_45163()||l.original()!=g.getPokemon())return null;
            var control=HuntControlSlots.reserve(HuntControlSlots.Kind.MORAINE_STARLY,new HuntControlSlots.Scope(
                s,w,a,a.field_13987,l.session(),g,l.original(),l.deployment(),a.method_5667(),g.method_5667(),l.original().getUuid()));
            if(control==null)return null;
            var self=new MoraineNativeStarlyStartle(s,w,a,g,f,c,h,l,control);
            boolean committed=false;
            try{
                if(!self.current(now))return null;
                if(hooks==Hooks.NEW){hooks=Hooks.POISONED;register();hooks=Hooks.BANK;}
                committed=self.current(now)&&ACTIVE.compareAndSet(null,self);
                if(committed)generation=l.serial();
                return committed?self:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    private static void register(){
        ServerTickEvents.START_WORLD_TICK.register(w->{var a=ACTIVE.get();if(a!=null)a.beforeWorldMovement(w);});
        ServerTickEvents.END_WORLD_TICK.register(w->{var a=ACTIVE.get();if(a!=null)a.endWorldTick(w);});
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{var a=ACTIVE.get();if(a!=null&&a.handler==h&&a.server==s)a.close();});
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{var a=ACTIVE.get();if(a!=null&&a.world==w&&(e==a.player||e==a.starly))a.close();});
        ServerLivingEntityEvents.AFTER_DEATH.register((e,source)->{var a=ACTIVE.get();if(a!=null&&(e==a.player||e==a.starly))a.close();});
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{var a=ACTIVE.get();if(a!=null&&a.server==s)a.close();});
    }
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    private static boolean valid(Lease l,int t){
        return l!=null&&id(l.deployment())&&id(l.retainedWorld())&&id(l.encounter())&&l.independentlyApprovedOptIn()!=null
            &&l.session()!=null&&l.original()!=null&&ARCHIVE.equals(l.archive())&&REGION.equals(l.region())
            &&l.realm()==1&&l.level()>=3&&l.level()<=10&&l.serial()>0&&t>=0&&l.until()>t&&l.until()-(long)t<=240;
    }
    private boolean nativeBinding(int t)throws ReflectiveOperationException{
        return !closing&&server.method_3780()==t&&HuntControlSlots.current(slot)&&runtime(server,world)
            &&channel.get(handler)==transport&&securePlayer(server,world,player,handler,transport,lease.session())
            &&account.equals(player.method_5667())&&original(world,starly)&&lease.original()==starly.getPokemon()
            &&body.equals(starly.method_5667())&&pokemon.equals(starly.getPokemon().getUuid())&&valid(lease,t)&&terrain(world);
    }
    private boolean current(int t)throws ReflectiveOperationException{
        if(checking||closing)return false;
        checking=true;
        try{return nativeBinding(t)&&lease.same(host.current(server,world,player,starly,t))&&nativeBinding(t);}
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
    private static boolean original(class_3218 w,PokemonEntity g){
        var p=g.getPokemon();
        return g.method_37908()==w&&w.method_14190(g.method_5667())==g&&!g.method_31481()&&g.method_5805()
            &&g.getBattleId()==null&&!g.isBattling()&&!g.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==3
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()&&p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:starly".equals(p.getSpecies().getResourceIdentifier().toString());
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
    private static final Tread[] COURSE={new Tread(-1642,93,-573,"minecraft:andesite"),new Tread(-1642,93,-574,"minecraft:andesite"),new Tread(-1642,93,-575,"minecraft:andesite"),new Tread(-1642,93,-576,"minecraft:andesite"),new Tread(-1642,92,-577,"minecraft:tuff"),new Tread(-1642,92,-578,"minecraft:tuff"),new Tread(-1642,92,-579,"minecraft:tuff"),new Tread(-1642,92,-580,"minecraft:tuff"),new Tread(-1642,92,-581,"minecraft:tuff"),new Tread(-1642,92,-582,"minecraft:tuff"),new Tread(-1642,92,-583,"minecraft:polished_andesite"),new Tread(-1641,92,-583,"minecraft:polished_andesite")};
    private static final Tread[] EAST={new Tread(-1641,92,-583,"minecraft:polished_andesite"),new Tread(-1640,92,-583,"minecraft:tuff"),new Tread(-1639,92,-583,"minecraft:tuff"),new Tread(-1638,92,-583,"minecraft:tuff"),new Tread(-1637,92,-583,"minecraft:tuff"),new Tread(-1636,92,-583,"minecraft:tuff"),new Tread(-1635,92,-583,"minecraft:tuff"),new Tread(-1634,92,-583,"minecraft:andesite"),new Tread(-1633,92,-583,"minecraft:andesite"),new Tread(-1632,92,-583,"minecraft:andesite"),new Tread(-1631,91,-583,"minecraft:andesite"),new Tread(-1630,91,-583,"minecraft:andesite"),new Tread(-1629,91,-583,"minecraft:andesite"),new Tread(-1629,91,-584,"minecraft:andesite"),new Tread(-1629,91,-585,"minecraft:andesite"),new Tread(-1629,91,-586,"minecraft:andesite"),new Tread(-1629,91,-587,"minecraft:tuff"),new Tread(-1629,92,-588,"minecraft:tuff"),new Tread(-1629,92,-589,"minecraft:tuff"),new Tread(-1629,92,-590,"minecraft:tuff"),new Tread(-1629,93,-591,"minecraft:tuff"),new Tread(-1629,93,-592,"minecraft:tuff"),new Tread(-1629,94,-593,"minecraft:tuff"),new Tread(-1629,94,-594,"minecraft:tuff"),new Tread(-1629,94,-595,"minecraft:tuff"),new Tread(-1629,95,-596,"minecraft:tuff"),new Tread(-1629,95,-597,"minecraft:tuff"),new Tread(-1629,96,-598,"minecraft:tuff"),new Tread(-1629,96,-599,"minecraft:tuff"),new Tread(-1629,97,-600,"minecraft:tuff"),new Tread(-1629,97,-601,"minecraft:tuff"),new Tread(-1629,97,-602,"minecraft:tuff"),new Tread(-1629,97,-603,"minecraft:tuff"),new Tread(-1629,97,-604,"minecraft:tuff"),new Tread(-1629,98,-605,"minecraft:tuff"),new Tread(-1629,98,-606,"minecraft:tuff"),new Tread(-1629,98,-607,"minecraft:tuff"),new Tread(-1629,97,-608,"minecraft:tuff"),new Tread(-1629,96,-609,"minecraft:tuff"),new Tread(-1629,95,-610,"minecraft:tuff"),new Tread(-1628,95,-610,"minecraft:tuff"),new Tread(-1628,94,-611,"minecraft:tuff"),new Tread(-1627,94,-611,"minecraft:tuff"),new Tread(-1627,93,-612,"minecraft:tuff"),new Tread(-1626,93,-612,"minecraft:tuff"),new Tread(-1626,92,-613,"minecraft:tuff"),new Tread(-1625,92,-613,"minecraft:tuff"),new Tread(-1625,91,-614,"minecraft:tuff"),new Tread(-1625,90,-615,"minecraft:tuff"),new Tread(-1625,89,-616,"minecraft:tuff"),new Tread(-1625,89,-617,"minecraft:andesite"),new Tread(-1625,89,-618,"minecraft:andesite")};
    private static final Tread[] WEST={new Tread(-1641,92,-583,"minecraft:polished_andesite"),new Tread(-1642,92,-583,"minecraft:polished_andesite"),new Tread(-1643,92,-583,"minecraft:polished_andesite"),new Tread(-1644,92,-583,"minecraft:polished_andesite"),new Tread(-1645,93,-583,"minecraft:tuff"),new Tread(-1646,93,-583,"minecraft:tuff"),new Tread(-1647,93,-583,"minecraft:tuff"),new Tread(-1648,93,-583,"minecraft:tuff"),new Tread(-1649,93,-583,"minecraft:tuff"),new Tread(-1650,93,-583,"minecraft:tuff"),new Tread(-1651,93,-583,"minecraft:tuff"),new Tread(-1652,92,-583,"minecraft:tuff"),new Tread(-1653,92,-583,"minecraft:tuff"),new Tread(-1654,92,-583,"minecraft:tuff"),new Tread(-1655,92,-583,"minecraft:tuff"),new Tread(-1656,92,-583,"minecraft:tuff"),new Tread(-1657,92,-583,"minecraft:tuff"),new Tread(-1657,92,-584,"minecraft:tuff"),new Tread(-1657,92,-585,"minecraft:tuff"),new Tread(-1657,92,-586,"minecraft:tuff"),new Tread(-1657,92,-587,"minecraft:tuff"),new Tread(-1657,92,-588,"minecraft:tuff"),new Tread(-1657,92,-589,"minecraft:tuff"),new Tread(-1657,92,-590,"minecraft:tuff"),new Tread(-1658,92,-590,"minecraft:tuff"),new Tread(-1658,92,-591,"minecraft:tuff"),new Tread(-1658,92,-592,"minecraft:tuff"),new Tread(-1658,93,-593,"minecraft:tuff"),new Tread(-1658,93,-594,"minecraft:tuff"),new Tread(-1658,93,-595,"minecraft:tuff"),new Tread(-1658,94,-596,"minecraft:tuff"),new Tread(-1658,94,-597,"minecraft:tuff"),new Tread(-1658,95,-598,"minecraft:tuff"),new Tread(-1658,95,-599,"minecraft:tuff"),new Tread(-1658,96,-600,"minecraft:tuff"),new Tread(-1658,96,-601,"minecraft:tuff"),new Tread(-1658,97,-602,"minecraft:tuff"),new Tread(-1658,97,-603,"minecraft:tuff"),new Tread(-1658,98,-604,"minecraft:tuff"),new Tread(-1658,98,-605,"minecraft:tuff"),new Tread(-1658,99,-606,"minecraft:snow_block"),new Tread(-1658,98,-607,"minecraft:snow_block"),new Tread(-1658,97,-608,"minecraft:snow_block"),new Tread(-1658,96,-609,"minecraft:snow_block"),new Tread(-1658,95,-610,"minecraft:snow_block"),new Tread(-1658,94,-611,"minecraft:snow_block"),new Tread(-1659,94,-611,"minecraft:snow_block"),new Tread(-1659,93,-612,"minecraft:snow_block"),new Tread(-1660,93,-612,"minecraft:snow_block"),new Tread(-1660,92,-613,"minecraft:snow_block"),new Tread(-1660,91,-614,"minecraft:snow_block"),new Tread(-1660,90,-615,"minecraft:snow_block"),new Tread(-1660,90,-616,"minecraft:snow_block"),new Tread(-1660,90,-617,"minecraft:andesite"),new Tread(-1660,90,-618,"minecraft:andesite")};
    private static boolean terrain(class_3218 w){
        for(var route:List.of(COURSE,EAST,WEST))for(var q:route)if(!tread(w,q.x(),q.y(),q.z(),q.floor()))return false;
        for(int x=-1643;x<=-1641;x++)for(int z=-574;z<=-572;z++)
            if(!tread(w,x,93,z,"minecraft:andesite"))return false;
        return tread(w,-1642,93,-571,"minecraft:andesite");
    }
    private static boolean at(PokemonEntity g,Cell c){
        return g.method_24828()&&centered(g.method_23317(),g.method_23318(),g.method_23321(),c);
    }
    private boolean contact(){
        return player.method_24828()&&starly.method_24828()&&starly.method_5968()==null
            &&approach(player.method_23317(),player.method_23318(),player.method_23321())
            &&player.method_6057(starly)&&starly.method_6057(player)
            &&PlayerLookup.tracking(starly).stream().anyMatch(p->p==player);
    }
    private boolean safe(){
        var box=starly.method_5829();
        if(!starly.method_24828()||starly.method_5968()!=null||!terrain(world)
            ||box.field_1323< -1642||box.field_1320> -1641||box.field_1321< -573||box.field_1324> -570
            ||box.field_1322<92.9||box.field_1322>93.1||box.field_1325>94.2
            ||box.field_1320-box.field_1323>.951||box.field_1324-box.field_1321>.951)return false;
        var volume=new class_238(-1642.35,92.8,-573.35,-1640.65,95.1,-569.65);
        if(!world.method_8333(starly,volume,e->e instanceof class_1309&&e.method_5805()).isEmpty())return false;
        for(var p:world.method_18456()){
            if(!p.method_5805())continue;
            double x=p.method_23317(),z=p.method_23321();
            double dx=x-Math.clamp(x,-1642.,-1641.),dz=z-Math.clamp(z,-573.,-570.);
            if(Math.abs(p.method_23318()-Y)<3&&Math.hypot(dx,dz)<1.65)return false;
        }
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
            if(!original(world,starly)||starly.getPokemon()!=lease.original()){flight=null;return true;}
            var nav=starly.getNavigation();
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
    /** Explicit future approved callback; no auto initializer or new spawn. */
    void beforeWorldMovement(class_3218 actualWorld){
        if(actualWorld!=world||!server.method_18854())return;
        if(closing){close();return;}
        var own=flight;if(own==null)return;
        try{
            int t=server.method_3780();
            if(t==lastMovementCheck)return;
            boolean contiguous=t-(long)lastMovementCheck==1;lastMovementCheck=t;
            if(!current(t)){close();return;}
            var nav=starly.getNavigation();
            if(nav.method_6345()!=own.path()||nav.method_6357()){
                // Stop only our exact path, not a replaced stock path.
                close();return;
            }
            if(!contiguous||t-(long)own.tick()>20||!safe()||!contact()||player.method_5715()){close();}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
    void endWorldTick(class_3218 actualWorld){
        if(actualWorld!=world||!server.method_18854()||ACTIVE.get()!=this||checking||writing)return;
        if(closing){close();return;}
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            if(flight!=null){
                var nav=starly.getNavigation();
                if(at(starly,REFUGE)||nav.method_6345()!=flight.path()||nav.method_6357())close();
                return;
            }
            var nav=starly.getNavigation();
            if(!nav.method_6357()||nav.method_6345()!=null||nav.method_6355()!=null||starly.method_5968()!=null){close();return;}
            var move=window.tick(now,contact(),player.method_5715(),at(starly,BED));
            if(move==Decision.NONE){if(window.finished())close();return;}
            if(!current(now)||!safe()||!HuntControlSlots.beginEffect(slot)){close();return;}
            writing=true;
            try{
                if(!nativeBinding(now)||!safe()||nav.method_6345()!=null||!nav.method_6357()||!contact()
                    ||player.method_5715()||!at(starly,BED)){close();return;}
                if(move==Decision.WARNING){
                    handler.method_14364(new class_2767(class_6880.method_40223(class_3414.method_47908(
                        class_2960.method_60655("cobblemon","pokemon.starly.cry"))),class_3419.field_15254,
                        starly.method_23317(),starly.method_23318()+.45,starly.method_23321(),.6f,1f,0L));
                    return;
                }
                var path=new class_11(new ArrayList<>(List.of(node(BED),node(MIDDLE),node(REFUGE))),
                    new class_2338(REFUGE.x(),Y,REFUGE.z()),true);
                flight=new Flight(path,now);lastMovementCheck=now;
                boolean launched=nav.method_6334(path,.65);
                if(nav.method_6345()!=path){flight=null;close();}
                else if(!launched)close();
            }finally{
                writing=false;
                HuntControlSlots.endEffect(slot);
                if(closing)close();
            }
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
}
