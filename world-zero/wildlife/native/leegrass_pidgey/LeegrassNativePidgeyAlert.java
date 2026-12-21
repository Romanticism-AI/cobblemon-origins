package origins.leegrass.pidgey;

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
import origins.population.signed.PidgeyBoundSpecimen;
import origins.population.signed.CommercialBoundSpecimen;
import static origins.leegrass.pidgey.PidgeyAlertWindow.*;

/** Optional directional running-approach private alert / bounded ground retreat review, not flight, spawn or attack authority. */
final class LeegrassNativePidgeyAlert {
    private static final String ARCHIVE="255d9f797b99ac151f10de2326340f41421f990aa870b37198b20741afc16a20";
    private static final String PHYSICAL_ARCHIVE="a15f9af3e6057a825393a6b7847829b346c21881a5ae8fd90dfa29741b640301";
    private static final String COMBINED_ARCHIVE="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    private static final String COMMERCIAL_ARCHIVE="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    enum MapScope { BASE,PHYSICAL,COMBINED,COMMERCIAL }
    private static final String REGION="1ceb4123cdc3f199a30c55bcfb20c1f1124e36e42bdef57f86631d9e595ced37";
    private static final AtomicReference<LeegrassNativePidgeyAlert> ACTIVE=new AtomicReference<>();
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
        /** Must separately approve F004's exact retained fragment/deployment and issued Zapdos account,
         * opt-in, real unowned native managed original, and exclusive ownership. There is no installed host. */
        Lease current(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity pidgey,int tick);
        default boolean approvedPhysicalMap(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity pidgey,Lease exact,int tick){return false;}
        default boolean approvedCombinedMap(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity pidgey,Lease exact,int tick){return false;}
        default boolean approvedCommercialMap(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity pidgey,Lease exact,int tick){return false;}
        default boolean approvedCommercialRecovery(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity pidgey,Lease exact,int tick){return false;}
        default boolean approvedRefugeRecovery(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity pidgey,Lease exact,int tick){return false;}
    }
    private record Flight(class_11 path,int tick,boolean home){}
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 player;
    private final PokemonEntity pidgey;
    private final class_3244 handler;
    private final class_2535 transport;
    private final Field channel;
    private final PrivateCandidateHost host;
    private final Lease lease;
    private final MapScope mapScope;
    private final PidgeyBoundSpecimen bound;
    private final CommercialBoundSpecimen commercial;
    private final boolean recoveryOnly;
    private boolean recoveryStarted;
    private final UUID account,body,pokemon;
    private final HuntControlSlots.Ticket slot;
    private final PidgeyAlertWindow window=new PidgeyAlertWindow();
    private final PidgeyQuietReturn quietReturn=new PidgeyQuietReturn();
    private boolean checking,writing,cleaning;
    private volatile boolean closing;
    private Flight flight;
    private int lastMovementCheck=-1;
    private LeegrassNativePidgeyAlert(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Field f,
            class_2535 c,PrivateCandidateHost h,Lease l,HuntControlSlots.Ticket control,MapScope mapScope,PidgeyBoundSpecimen bound,CommercialBoundSpecimen commercial,boolean recoveryOnly){
        server=s;world=w;player=a;pidgey=g;channel=f;transport=c;host=h;lease=l;slot=control;this.mapScope=mapScope;this.bound=bound;this.commercial=commercial;this.recoveryOnly=recoveryOnly;handler=a.field_13987;
        account=a.method_5667();body=g.method_5667();pokemon=l.original().getUuid();
    }
    static synchronized LeegrassNativePidgeyAlert arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h){
        return arm(requested,s,w,a,g,h,MapScope.BASE,null,null,false);
    }
    static synchronized LeegrassNativePidgeyAlert armPhysical(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h){
        return arm(requested,s,w,a,g,h,MapScope.PHYSICAL,null,null,false);
    }
    static synchronized LeegrassNativePidgeyAlert armCombined(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h){
        // Former proof-only entry cannot bypass the new durable combined holder.
        return null;
    }
    static synchronized LeegrassNativePidgeyAlert armCombinedBound(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h,PidgeyBoundSpecimen bound){
        return arm(requested,s,w,a,g,h,MapScope.COMBINED,bound,null,false);
    }
    /** Separate recovery-only admission after independently verified interruption.
     * It cannot issue an alert, outbound path or new specimen. */
    static synchronized LeegrassNativePidgeyAlert armCombinedRecovery(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h,PidgeyBoundSpecimen bound){
        return arm(requested,s,w,a,g,h,MapScope.COMBINED,bound,null,true);
    }
    static synchronized LeegrassNativePidgeyAlert armCommercialBound(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h,CommercialBoundSpecimen commercial){
        return arm(requested,s,w,a,g,h,MapScope.COMMERCIAL,null,commercial,false);
    }
    static synchronized LeegrassNativePidgeyAlert armCommercialRecovery(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h,CommercialBoundSpecimen commercial){
        return arm(requested,s,w,a,g,h,MapScope.COMMERCIAL,null,commercial,true);
    }
    private static boolean custody(MapScope scope,PidgeyBoundSpecimen bound,CommercialBoundSpecimen commercial,class_3218 w,PokemonEntity g,Lease l){
        if(scope==MapScope.COMMERCIAL)return bound==null&&commercial!=null&&commercial.matches(l.deployment(),l.retainedWorld(),"F004",g.method_5667(),l.original().getUuid(),l.archive(),l.region(),w.method_8510());
        if(commercial!=null)return false;
        if(scope!=MapScope.COMBINED)return bound==null;
        return bound!=null&&bound.matches(l.deployment(),l.retainedWorld(),g.method_5667(),l.original().getUuid(),
            l.archive(),l.region(),w.method_8510());
    }
    private static boolean mapApproval(MapScope scope,PrivateCandidateHost h,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int t){
        return switch(scope){
            case BASE -> true;
            case PHYSICAL -> h.approvedPhysicalMap(s,w,a,g,l,t);
            case COMBINED -> h.approvedCombinedMap(s,w,a,g,l,t);
            case COMMERCIAL -> h.approvedCommercialMap(s,w,a,g,l,t);
        };
    }
    private static boolean recoveryApproval(MapScope scope,PrivateCandidateHost h,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int t){
        return scope==MapScope.COMMERCIAL?h.approvedCommercialRecovery(s,w,a,g,l,t):h.approvedRefugeRecovery(s,w,a,g,l,t);
    }
    private static LeegrassNativePidgeyAlert arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h,MapScope mapScope,PidgeyBoundSpecimen bound,CommercialBoundSpecimen commercial,boolean recoveryOnly){
        if(!requested||mapScope==MapScope.COMBINED&&bound==null||mapScope==MapScope.COMMERCIAL&&commercial==null||s==null||w==null||a==null||g==null||h==null||!s.method_18854()||ACTIVE.get()!=null||preparing||hooks==Hooks.POISONED)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||a.field_13987==null||!original(w,g)||!at(g,recoveryOnly?REFUGE:BED)||!terrain(w))return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var c=(class_2535)f.get(a.field_13987);
            if(!securePlayer(s,w,a,a.field_13987,c,a.method_45163()))return null;
            int now=s.method_3780();
            var l=h.current(s,w,a,g,now);
            if(!valid(l,now,mapScope)||!custody(mapScope,bound,commercial,w,g,l)||!mapApproval(mapScope,h,s,w,a,g,l,now)||recoveryOnly&&!recoveryApproval(mapScope,h,s,w,a,g,l,now)||l.serial()<=generation||l.session()!=a.method_45163()||l.original()!=g.getPokemon())return null;
            var control=HuntControlSlots.reserve(HuntControlSlots.Kind.LEEGRASS_PIDGEY,new HuntControlSlots.Scope(
                s,w,a,a.field_13987,l.session(),g,l.original(),l.deployment(),a.method_5667(),g.method_5667(),l.original().getUuid()));
            if(control==null)return null;
            var self=new LeegrassNativePidgeyAlert(s,w,a,g,f,c,h,l,control,mapScope,bound,commercial,recoveryOnly);
            boolean committed=false;
            try{
                if(!self.current(now)||recoveryOnly&&(!self.safe()||!self.farForReturn()||!self.idleAtRefuge()))return null;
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
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{var a=ACTIVE.get();if(a!=null&&a.world==w&&(e==a.player||e==a.pidgey))a.close();});
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e,source,amount)->{var a=ACTIVE.get();if(a!=null&&(e==a.player||e==a.pidgey))a.close();return true;});
        ServerLivingEntityEvents.AFTER_DEATH.register((e,source)->{var a=ACTIVE.get();if(a!=null&&(e==a.player||e==a.pidgey))a.close();});
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{var a=ACTIVE.get();if(a!=null&&a.server==s)a.close();});
    }
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    private static boolean valid(Lease l,int t,MapScope mapScope){
        return l!=null&&id(l.deployment())&&id(l.retainedWorld())&&id(l.encounter())&&l.independentlyApprovedOptIn()!=null
            &&l.session()!=null&&l.original()!=null&&mapPins(mapScope,l.archive(),l.region())
            &&l.realm()==2&&l.level()>=2&&l.level()<=10&&l.serial()>0&&t>=0&&l.until()>t&&l.until()-(long)t<=240;
    }
    static boolean mapPins(MapScope mapScope,String archive,String local){return mapScope!=null&&switch(mapScope){case BASE -> ARCHIVE.equals(archive);case PHYSICAL -> PHYSICAL_ARCHIVE.equals(archive);case COMBINED -> COMBINED_ARCHIVE.equals(archive);case COMMERCIAL -> COMMERCIAL_ARCHIVE.equals(archive);}&&REGION.equals(local);}
    private boolean nativeBinding(int t)throws ReflectiveOperationException{
        return !closing&&server.method_3780()==t&&HuntControlSlots.current(slot)&&runtime(server,world)
            &&channel.get(handler)==transport&&securePlayer(server,world,player,handler,transport,lease.session())
            &&account.equals(player.method_5667())&&original(world,pidgey)&&lease.original()==pidgey.getPokemon()
            &&body.equals(pidgey.method_5667())&&pokemon.equals(pidgey.getPokemon().getUuid())&&valid(lease,t,mapScope)&&custody(mapScope,bound,commercial,world,pidgey,lease)&&terrain(world);
    }
    private boolean current(int t)throws ReflectiveOperationException{
        if(checking||closing)return false;
        checking=true;
        try{return nativeBinding(t)&&lease.same(host.current(server,world,player,pidgey,t))
            &&mapApproval(mapScope,host,server,world,player,pidgey,lease,t)
            &&(!recoveryOnly||recoveryApproval(mapScope,host,server,world,player,pidgey,lease,t))&&nativeBinding(t);}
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
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==2
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()&&p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:pidgey".equals(p.getSpecies().getResourceIdentifier().toString());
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
    private static final Tread[] TREADS={
        new Tread(749,72,403,"minecraft:moss_block"),
        new Tread(750,72,403,"minecraft:moss_block"),
        new Tread(751,72,403,"minecraft:moss_block"),
        new Tread(752,72,403,"minecraft:moss_block"),
        new Tread(753,72,403,"minecraft:moss_block"),
        new Tread(754,72,403,"minecraft:moss_block"),
        new Tread(755,72,403,"minecraft:moss_block"),
        new Tread(755,72,404,"minecraft:moss_block"),
        new Tread(755,72,405,"minecraft:moss_block"),
        new Tread(754,72,404,"minecraft:moss_block"),
        new Tread(754,72,405,"minecraft:moss_block"),
        new Tread(754,72,406,"minecraft:moss_block"),
        new Tread(755,72,406,"minecraft:moss_block"),
        new Tread(756,72,404,"minecraft:moss_block"),
        new Tread(756,72,405,"minecraft:moss_block"),
        new Tread(756,72,406,"minecraft:moss_block"),
        new Tread(757,72,405,"minecraft:moss_block")};
    private static final class_2338[] RAYS={
        new class_2338(749,73,403),
        new class_2338(750,73,403),
        new class_2338(751,73,404),
        new class_2338(752,73,404),
        new class_2338(752,72,404),
        new class_2338(753,72,404),
        new class_2338(754,72,405),
        new class_2338(755,72,405),
        new class_2338(751,73,403),
        new class_2338(753,73,404),
        new class_2338(754,72,404),
        new class_2338(752,73,403),
        new class_2338(753,73,403),
        new class_2338(754,73,404),
        new class_2338(754,73,403),
        new class_2338(755,73,404),
        new class_2338(755,72,404),
        new class_2338(755,73,403),
        new class_2338(755,73,405)};
    private static boolean terrain(class_3218 w){
        for(var q:TREADS)if(!tread(w,q.x(),q.y(),q.z(),q.floor()))return false;
        for(var q:RAYS)if(!w.method_8398().method_12123(q.method_10263()>>4,q.method_10260()>>4)
            ||!w.method_8320(q).method_26215())return false;
        return true;
    }
    private static boolean at(PokemonEntity g,Cell c){
        return g.method_24828()&&centered(g.method_23317(),g.method_23318(),g.method_23321(),c);
    }
    private boolean contact(){
        return player.method_24828()&&pidgey.method_24828()&&pidgey.method_5968()==null
            &&approach(player.method_23317(),player.method_23318(),player.method_23321())
            &&player.method_6057(pidgey)&&pidgey.method_6057(player)
            &&PlayerLookup.tracking(pidgey).stream().anyMatch(p->p==player);
    }
    private boolean safe(){
        var box=pidgey.method_5829();
        if(!pidgey.method_24828()||pidgey.method_5968()!=null||!terrain(world)
            ||box.field_1323<755||box.field_1320>758||box.field_1321<405||box.field_1324>406
            ||box.field_1322<71.9||box.field_1322>72.1||box.field_1325>72.9
            ||box.field_1320-box.field_1323>.501||box.field_1324-box.field_1321>.501
            ||box.field_1325-box.field_1322>.701)return false;
        var volume=new class_238(754.7,71.8,404.7,758.3,74,406.3);
        if(!world.method_8333(pidgey,volume,e->e instanceof class_1309&&e.method_5805()).isEmpty())return false;
        for(var p:world.method_18456()){
            if(!p.method_5805())continue;
            double x=p.method_23317(),z=p.method_23321();
            double dx=x-Math.clamp(x,755.,758.),dz=z-Math.clamp(z,405.,406.);
            if(Math.abs(p.method_23318()-Y)<3&&Math.hypot(dx,dz)<1.40)return false;
            if(p!=player&&Math.abs(p.method_23318()-Y)<4&&Math.hypot(x-755.5,z-405.5)<8)return false;
        }
        return true;
    }
    private boolean idleAtRefuge(){
        var nav=pidgey.getNavigation();
        return at(pidgey,REFUGE)&&nav.method_6357()&&nav.method_6345()==null&&nav.method_6355()==null&&pidgey.method_5968()==null;
    }
    private boolean farForReturn(){
        for(var p:world.method_18456()){
            if(p.method_5805()&&Math.abs(p.method_23318()-Y)<4
                &&Math.hypot(p.method_23317()-755.5,p.method_23321()-405.5)<4.5)return false;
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
            if(!original(world,pidgey)||pidgey.getPokemon()!=lease.original()){flight=null;return true;}
            var nav=pidgey.getNavigation();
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
        boolean launched=nav.method_6334(path,.65);
        if(nav.method_6345()!=path){flight=null;close();}
        else if(!launched)close();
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
            var nav=pidgey.getNavigation();
            if(nav.method_6345()!=own.path()||nav.method_6357()){
                // Stop only our exact path, not a replaced stock path.
                close();return;
            }
            if(!contiguous||t-(long)own.tick()>20||!safe()||own.home()&&!farForReturn()){close();}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
    void endWorldTick(class_3218 actualWorld){
        if(actualWorld!=world||!server.method_18854()||ACTIVE.get()!=this||checking||writing)return;
        if(closing){close();return;}
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            if(flight!=null){
                var nav=pidgey.getNavigation();
                var own=flight;
                if(at(pidgey,own.home()?BED:REFUGE)){
                    if(own.home()){close();return;}
                    // A foreign path is never taken over, even if the bird
                    // happened to reach the refuge. A normal completed/idle
                    // owned path may begin the quiet window.
                    if(nav.method_6345()!=own.path()&&(nav.method_6345()!=null||!nav.method_6357()||nav.method_6355()!=null)){
                        close();return;
                    }
                    if(!safe()||!stop()||!quietReturn.begin(now)){close();return;}
                    return;
                }
                if(nav.method_6345()!=own.path()||nav.method_6357())close();
                return;
            }
            var nav=pidgey.getNavigation();
            if(!nav.method_6357()||nav.method_6345()!=null||nav.method_6355()!=null||pidgey.method_5968()!=null){close();return;}
            if(recoveryOnly&&!recoveryStarted){
                recoveryStarted=true;
                if(!idleAtRefuge()||!safe()||!farForReturn()||!quietReturn.begin(now))close();
                return;
            }
            if(quietReturn.pending()){
                var d=quietReturn.tick(now,at(pidgey,REFUGE),safe(),farForReturn());
                if(d==PidgeyQuietReturn.Decision.ABORT){close();return;}
                if(d==PidgeyQuietReturn.Decision.WAIT)return;
                if(!current(now)||!safe()||!farForReturn()||!HuntControlSlots.beginEffect(slot)){close();return;}
                writing=true;
                try{
                    if(!nativeBinding(now)||!safe()||!farForReturn()||!at(pidgey,REFUGE)||nav.method_6345()!=null||!nav.method_6357()){
                        close();return;
                    }
                    launch(nav,true,now);
                }finally{
                    writing=false;HuntControlSlots.endEffect(slot);if(closing)close();
                }
                return;
            }
            if(recoveryOnly){close();return;} // no alert or outbound path ever
            var move=window.tick(now,contact(),player.method_5624(),at(pidgey,BED),player.method_23317());
            if(move==Decision.NONE){if(window.finished())close();return;}
            if(!current(now)||!safe()||!HuntControlSlots.beginEffect(slot)){close();return;}
            writing=true;
            try{
                if(!nativeBinding(now)||!safe()||nav.method_6345()!=null||!nav.method_6357()||!contact()
                    ||!player.method_5624()||!at(pidgey,BED)){close();return;}
                if(move==Decision.WARNING){
                    handler.method_14364(new class_2767(class_6880.method_40223(class_3414.method_47908(
                        class_2960.method_60655("cobblemon","pokemon.pidgey.cry"))),class_3419.field_15254,
                        pidgey.method_23317(),pidgey.method_23318()+.45,pidgey.method_23321(),.6f,1f,0L));
                    return;
                }
                launch(nav,false,now);
            }finally{
                writing=false;
                HuntControlSlots.endEffect(slot);
                if(closing)close();
            }
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
}
