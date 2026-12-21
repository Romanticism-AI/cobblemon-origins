package origins.reedlock.weedle;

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
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;
import origins.hunt.control.HuntControlReturnWindow;
import origins.population.signed.WeedleFinalBoundSpecimen;

/** Optional F062 territorial String Shot response, not an attack, damage, spawn, loot or installed host. */
final class ReedlockNativeWeedleThread {
    private static final int THREAD_TICKS=30, RECOVERY_TICKS=120;
    private static final HuntControlReturnWindow RETURN=new HuntControlReturnWindow();
    private static final AtomicReference<ReedlockNativeWeedleThread> ACTIVE=new AtomicReference<>();
    enum Hooks { NEW,BANK,POISONED }
    private static Hooks hooks=Hooks.NEW;
    private static long serial;
    private static boolean preparing;
    record Lease(UUID deployment,UUID retainedWorld,UUID encounter,Object reviewedOptIn,
                class_7822 session,Pokemon original,String archive,String region,int realm,int level,long generation,int until){
        boolean same(Lease x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)&&encounter.equals(x.encounter)
                &&reviewedOptIn==x.reviewedOptIn&&session==x.session&&original==x.original&&archive.equals(x.archive)
                &&region.equals(x.region)&&realm==x.realm&&level==x.level&&generation==x.generation&&until==x.until;
        }
    }
    @FunctionalInterface interface PrivateHost {
        /** Separately reviewed exact Zapdos deployment, managed original, issued current profile and explicit thread opt-in. */
        Lease current(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity l,int tick);
        default boolean approvedCommercialWeedle(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity l,
                Lease exact,WeedleFinalBoundSpecimen retained,int tick){return false;}
        default boolean approvedCurrentWeedle(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity l,
                Lease exact,WeedleFinalBoundSpecimen retained,int tick){return false;}
        default boolean approvedFinalWeedle(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity l,
                Lease exact,WeedleFinalBoundSpecimen retained,int tick){return false;}
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 actor;
    private final PokemonEntity weedle;
    private final class_3244 handler;
    private final class_2535 transport;
    private final Field channel;
    private final PrivateHost host;
    private final Lease lease;
    private final WeedleFinalBoundSpecimen retained;
    private final HuntControlSlots.Ticket slot;
    private final UUID account,body,pokemon;
    private final WeedleThreadWindow state=new WeedleThreadWindow();
    private boolean checking,writing;
    private volatile boolean closed;
    private ReedlockNativeWeedleThread(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity l,Field field,
            class_2535 c,PrivateHost h,Lease scope,HuntControlSlots.Ticket exclusive,WeedleFinalBoundSpecimen retained){
        server=s;world=w;actor=a;weedle=l;handler=a.field_13987;transport=c;channel=field;host=h;lease=scope;slot=exclusive;this.retained=retained;
        account=a.method_5667();body=l.method_5667();pokemon=scope.original().getUuid();
    }
    static synchronized ReedlockNativeWeedleThread arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity l,PrivateHost h){
        return arm(requested,s,w,a,l,h,null);
    }
    static synchronized ReedlockNativeWeedleThread armFinal(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity l,PrivateHost h,WeedleFinalBoundSpecimen retained){
        if(retained==null||!retained.finalMap()||retained.currentMap()||retained.commercialMap())return null;
        return arm(requested,s,w,a,l,h,retained);
    }
    static synchronized ReedlockNativeWeedleThread armCurrent(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity l,PrivateHost h,WeedleFinalBoundSpecimen retained){
        if(retained==null||!retained.currentMap()||retained.finalMap()||retained.commercialMap())return null;
        return arm(requested,s,w,a,l,h,retained);
    }
    static synchronized ReedlockNativeWeedleThread armCommercial(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity l,PrivateHost h,WeedleFinalBoundSpecimen retained){
        if(retained==null||!retained.commercialMap())return null;
        return arm(requested,s,w,a,l,h,retained);
    }
    private static ReedlockNativeWeedleThread arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity l,PrivateHost h,WeedleFinalBoundSpecimen retained){
        if(!requested||s==null||w==null||a==null||l==null||h==null||!s.method_18854()||ACTIVE.get()!=null
            ||preparing||hooks==Hooks.POISONED)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||a.field_13987==null||!original(w,l))return null;
            var field=class_8609.class.getDeclaredField("field_45013");
            if(field.getType()!=class_2535.class||!field.trySetAccessible())return null;
            var c=(class_2535)field.get(a.field_13987);
            if(!securePlayer(s,w,a,a.field_13987,c,a.method_45163()))return null;
            int tick=s.method_3780();
            var lease=h.current(s,w,a,l,tick);
            if(!valid(lease,tick,retained!=null,retained!=null&&retained.currentMap(),retained!=null&&retained.commercialMap())||retained!=null&&!finalApproved(h,s,w,a,l,lease,retained,tick)||lease.generation()<=serial||lease.session()!=a.method_45163()||lease.original()!=l.getPokemon())return null;
            if(!terrain(w)||!bed(l)||!RETURN.available(lease.retainedWorld(),l.method_5667(),lease.original().getUuid(),w.method_8510()))return null;
            var control=HuntControlSlots.reserve(HuntControlSlots.Kind.REEDLOCK_WEEDLE,new HuntControlSlots.Scope(
                s,w,a,a.field_13987,lease.session(),l,lease.original(),lease.deployment(),a.method_5667(),l.method_5667(),lease.original().getUuid()));
            if(control==null)return null;
            var self=new ReedlockNativeWeedleThread(s,w,a,l,field,c,h,lease,control,retained);
            boolean committed=false;
            try{
                if(!self.current(tick))return null;
                serial=lease.generation();
                if(hooks==Hooks.NEW){hooks=Hooks.POISONED;register();hooks=Hooks.BANK;}
                committed=self.current(tick)&&ACTIVE.compareAndSet(null,self);
                return committed?self:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    private static void register(){
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((victim,source,amount)->{
            var a=ACTIVE.get();
            if(a!=null&&(victim==a.weedle||victim==a.actor))a.close();
            return true; // never cancel, modify or counter a genuine attack
        });
        ServerLivingEntityEvents.AFTER_DEATH.register((e,s)->endOnEntity(e));
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var self=ACTIVE.get();if(self!=null&&w==self.world&&(e==self.weedle||e==self.actor))self.close();
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var self=ACTIVE.get();if(self!=null&&s==self.server&&h==self.handler)self.close();
        });
        ServerTickEvents.END_WORLD_TICK.register(w->{
            var self=ACTIVE.get();if(self!=null&&w==self.world&&self.server.method_18854())self.tick();
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{
            var self=ACTIVE.get();if(self!=null&&s==self.server)self.close();
        });
    }
    private static void endOnEntity(class_1309 e){
        var a=ACTIVE.get();if(a!=null&&(e==a.actor||e==a.weedle))a.close();
    }
    void close(){
        closed=true;
        HuntControlSlots.markClosing(slot);
        ACTIVE.compareAndSet(this,null);
        HuntControlSlots.finishRelease(slot); // no lingering path to stop and no status removal
    }
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    private static boolean valid(Lease l,int t,boolean finalMap,boolean currentMap,boolean commercialMap){
        return l!=null&&id(l.deployment())&&id(l.retainedWorld())&&id(l.encounter())&&l.reviewedOptIn()!=null&&l.session()!=null
            &&l.original()!=null&&(commercialMap?WeedleThreadHabitat.commercialPins(l.archive(),l.region()):currentMap?WeedleThreadHabitat.currentPins(l.archive(),l.region()):finalMap?WeedleThreadHabitat.finalPins(l.archive(),l.region()):WeedleThreadHabitat.pins(l.archive(),l.region()))&&l.realm()==2&&l.level()>=3&&l.level()<=10
            &&l.generation()>0&&t>=0&&l.until()>t&&l.until()-(long)t<=240;
    }
    private boolean nativeBinding(int t)throws ReflectiveOperationException{
        return !closed&&HuntControlSlots.current(slot)&&server.method_3780()==t&&runtime(server,world)&&channel.get(handler)==transport
            &&securePlayer(server,world,actor,handler,transport,lease.session())&&account.equals(actor.method_5667())
            &&original(world,weedle)&&lease.original()==weedle.getPokemon()&&body.equals(weedle.method_5667())
            &&pokemon.equals(weedle.getPokemon().getUuid())&&valid(lease,t,retained!=null,retained!=null&&retained.currentMap(),retained!=null&&retained.commercialMap())&&(retained==null||retained.matches(lease.deployment(),lease.retainedWorld(),body,pokemon,lease.archive(),lease.region(),world.method_8510()))&&terrain(world);
    }
    private static boolean finalApproved(PrivateHost h,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity l,
            Lease exact,WeedleFinalBoundSpecimen held,int tick){
        if(l.getPokemon()!=exact.original())return false;
        long saved=w.method_8510();
        return held.matches(exact.deployment(),exact.retainedWorld(),l.method_5667(),exact.original().getUuid(),
                exact.archive(),exact.region(),saved)&&(held.commercialMap()?h.approvedCommercialWeedle(s,w,a,l,exact,held,tick):held.currentMap()?h.approvedCurrentWeedle(s,w,a,l,exact,held,tick):h.approvedFinalWeedle(s,w,a,l,exact,held,tick))
            &&w.method_8510()==saved&&s.method_3780()==tick&&held.matches(exact.deployment(),exact.retainedWorld(),
                l.method_5667(),exact.original().getUuid(),exact.archive(),exact.region(),saved);
    }
    private boolean current(int t)throws ReflectiveOperationException{
        if(closed||checking)return false;
        checking=true;
        try{return nativeBinding(t)&&lease.same(host.current(server,world,actor,weedle,t))
            &&(retained==null||finalApproved(host,server,world,actor,weedle,lease,retained,t))&&nativeBinding(t);}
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
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==3
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()&&p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:weedle".equals(p.getSpecies().getResourceIdentifier().toString());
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
    private static boolean terrain(class_3218 w){
        for(var q:WeedleThreadHabitat.TREADS)
            if(!tread(w,q.x(),q.y(),q.z(),q.floor()))return false;
        for(var q:WeedleThreadHabitat.RAYS)
            if(!w.method_8398().method_12123(q.x()>>4,q.z()>>4)
                ||!w.method_8320(new class_2338(q.x(),q.y(),q.z())).method_26215())return false;
        return true;
    }
    private static boolean bed(PokemonEntity l){
        return l.method_24828()&&WeedleThreadHabitat.bed(l.method_23317(),l.method_23318(),l.method_23321());
    }
    private WeedleThreadWindow.Zone zone(){
        return WeedleThreadHabitat.zone(actor.method_23317(),actor.method_23318(),actor.method_23321());
    }
    private boolean exposed(){
        return bed(weedle)&&actor.method_24828()&&weedle.method_5968()==null
            &&actor.method_6057(weedle)&&weedle.method_6057(actor)
            &&PlayerLookup.tracking(weedle).stream().anyMatch(x->x==actor)
            &&world.method_18456().stream().noneMatch(x->x!=actor&&WeedleThreadHabitat.near(x.method_23317(),x.method_23318(),x.method_23321()));
    }
    private void tick(){
        if(checking||writing||closed)return;
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            var step=state.advance(now,zone(),exposed());
            if(step==WeedleThreadWindow.Intent.NONE){if(state.finished())close();return;}
            if(!exposed()||zone()==WeedleThreadWindow.Zone.OUTSIDE||!HuntControlSlots.beginEffect(slot)){state.abort();return;}
            writing=true;
            try{
                if(!nativeBinding(now)||!exposed()||zone()!=(step==WeedleThreadWindow.Intent.WARN?WeedleThreadWindow.Zone.FRINGE:WeedleThreadWindow.Zone.INNER)){state.abort();return;}
                if(!RETURN.reserve(lease.retainedWorld(),body,pokemon,world.method_8510(),RECOVERY_TICKS)){state.abort();return;}
                if(step==WeedleThreadWindow.Intent.WARN){
                    handler.method_14364(new class_2767(class_6880.method_40223(class_3414.method_47908(
                        class_2960.method_60655("cobblemon","pokemon.weedle.cry"))),class_3419.field_15254,
                        weedle.method_23317(),weedle.method_23318()+.55,weedle.method_23321(),.65f,1f,0L));
                    return;
                }
                if(!actor.method_6059(class_1294.field_5909)){
                    boolean accepted=actor.method_37222(new class_1293(class_1294.field_5909,THREAD_TICKS,0,false,true,true),weedle);
                    var live=actor.method_6112(class_1294.field_5909);
                    if(!origins.hunt.control.NativeWildStatusReceipt.exact(accepted,live,class_1294.field_5909,THREAD_TICKS,0))close();
                }
                close();
            }finally{
                writing=false;
                HuntControlSlots.endEffect(slot);
            }
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
}
