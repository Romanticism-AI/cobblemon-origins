package origins.rushwater.pursuit;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_7;
import net.minecraft.class_9;
import net.minecraft.class_11;
import net.minecraft.class_238;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;
import origins.population.signed.RushwaterBoundOriginal;
import static origins.rushwater.pursuit.RushwaterTerritory.*;

/** One explicitly enrolled Rushwater F059: actual native ground pursuit, never battle or damage. */
final class RushwaterNativePursuit {
    private static final AtomicReference<RushwaterNativePursuit> ACTIVE=new AtomicReference<>();
    private enum Installed { NEW, BANK, POISONED }
    private static Installed installed=Installed.NEW;
    private static boolean preparing;
    private static long generation;
    record Lease(UUID deployment,UUID encounter,Object optIn,class_7822 session,Pokemon nativeSpecimen,
                 long generation,int expires) {
        boolean same(Lease x){
            return x!=null&&deployment.equals(x.deployment)&&encounter.equals(x.encounter)&&optIn==x.optIn
                &&session==x.session&&nativeSpecimen==x.nativeSpecimen&&generation==x.generation&&expires==x.expires;
        }
    }
    record CurrentBinding(UUID retainedWorld,RushwaterBoundOriginal held,long boundSavedTick,String archive,String region,int realm,int level){}
    record CommercialBinding(UUID retainedWorld,RushwaterBoundOriginal held,long boundSavedTick,String archive,String region,int realm,int level){}
    @FunctionalInterface interface PrivateEncounter {
        /** Independently reviewed native deployment, explicit current territorial opt-in and exact
         * spawned F059 encounter/instance. No tag, score, packet, proximity or spawn selector is proof.
         * Must refuse other active behavior controller assignments on this specimen; memory-only. */
        Lease current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,int tick);
        default boolean approvedCurrentMap(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,Lease exact,CurrentBinding binding,int tick){return false;}
        default boolean approvedCommercialMap(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,Lease exact,CommercialBinding binding,int tick){return false;}
    }
    private record Flight(class_11 path,Cell start,Cell end,int startTick){}
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 actor;
    private final class_3244 handler;
    private final class_2535 transport;
    private final PokemonEntity bird;
    private final Field channel;
    private final PrivateEncounter authority;
    private final Lease lease;
    private final CurrentBinding currentBinding;
    private final CommercialBinding commercialBinding;
    private final RushwaterTerritory state=new RushwaterTerritory();
    private volatile boolean retireRequested;
    private HuntControlSlots.Ticket control;
    private boolean checking,writing,cleaning;
    private Flight flight;

    private RushwaterNativePursuit(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity b,Field f,
                    class_2535 c,PrivateEncounter h,Lease l,CurrentBinding currentBinding,CommercialBinding commercialBinding){
        server=s;world=w;actor=a;handler=a.field_13987;transport=c;bird=b;channel=f;authority=h;lease=l;this.currentBinding=currentBinding;this.commercialBinding=commercialBinding;
    }
    static synchronized RushwaterNativePursuit arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,
                    PokemonEntity b,PrivateEncounter h){
        return arm(requested,s,w,a,b,h,null,null);
    }
    static synchronized RushwaterNativePursuit armCurrent(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,
                    PokemonEntity b,PrivateEncounter h,CurrentBinding binding){
        if(binding==null)return null;
        return arm(requested,s,w,a,b,h,binding,null);
    }
    static synchronized RushwaterNativePursuit armCommercial(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity b,PrivateEncounter h,CommercialBinding binding){
        if(binding==null)return null;
        return arm(requested,s,w,a,b,h,null,binding);
    }
    private static RushwaterNativePursuit arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,
                    PokemonEntity b,PrivateEncounter h,CurrentBinding binding,CommercialBinding commercial){
        if(!requested||s==null||w==null||a==null||b==null||h==null||!s.method_18854()||ACTIVE.get()!=null
            ||installed==Installed.POISONED||preparing)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||!exactBankLoaded(w)||a.field_13987==null||!original(w,b))return null;
            var field=class_8609.class.getDeclaredField("field_45013");
            if(field.getType()!=class_2535.class||!field.trySetAccessible())return null;
            var socket=(class_2535)field.get(a.field_13987);
            int tick=s.method_3780();
            if(!securePlayer(s,w,a,a.field_13987,socket,a.method_45163()))return null;
            var lease=h.current(s,w,a,b,tick);
            if(!valid(lease,tick)||lease.generation()<=generation)return null;
            var own=new RushwaterNativePursuit(s,w,a,b,field,socket,h,lease,binding,commercial);
            if(!own.current(tick))return null;
            own.control=HuntControlSlots.reserve(HuntControlSlots.Kind.RUSHWATER_PURSUIT,
                new HuntControlSlots.Scope(s,w,a,own.handler,lease.session(),b,lease.nativeSpecimen(),lease.deployment(),
                    a.method_5667(),b.method_5667(),lease.nativeSpecimen().getUuid()));
            if(own.control==null)return null;
            boolean committed=false;
            try{
                generation=lease.generation();
                if(installed==Installed.NEW){
                    installed=Installed.POISONED;
                    events();
                    installed=Installed.BANK;
                }
                committed=own.current(tick)&&HuntControlSlots.current(own.control)&&ACTIVE.compareAndSet(null,own);
                return committed?own:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(own.control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    private static void events(){
        ServerTickEvents.START_WORLD_TICK.register(w->{
            var self=ACTIVE.get();
            if(self!=null&&self.world==w&&self.server.method_18854())self.beforeMovement();
        });
        ServerTickEvents.END_SERVER_TICK.register(s->{
            var self=ACTIVE.get();if(self!=null&&self.server==s&&s.method_18854())self.tick();
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var self=ACTIVE.get();if(self!=null&&self.server==s&&self.handler==h)self.close();
        });
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var self=ACTIVE.get();if(self!=null&&self.world==w&&(self.bird==e||self.actor==e))self.close();
        });
        ServerLivingEntityEvents.AFTER_DEATH.register((e,d)->{
            var self=ACTIVE.get();if(self!=null&&(self.bird==e||self.actor==e))self.close();
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{
            var self=ACTIVE.get();if(self!=null&&self.server==s)self.close();
        });
        ServerLifecycleEvents.SERVER_STOPPED.register(s->{
            var self=ACTIVE.get();if(self!=null&&self.server==s&&ACTIVE.compareAndSet(self,null))
                HuntControlSlots.finishRelease(self.control);
        });
    }
    void close(){
        retireRequested=true;
        HuntControlSlots.markClosing(control);
        if(server.method_18854()&&!writing&&!cleaning)retire();
    }
    private void retire(){
        // Keep the collision fence until our own navigator is conclusively disowned.
        // The tick bank may retry a failed stop, or the exact SERVER_STOPPED releases it.
        if(!releaseNavigation())return;
        if(ACTIVE.compareAndSet(this,null))HuntControlSlots.finishRelease(control);
    }
    private boolean releaseNavigation(){
        var old=flight;
        if(old==null)return true;
        if(cleaning)return false;
        cleaning=true;
        try{
            if(!original(world,bird)||bird.getPokemon()!=lease.nativeSpecimen()){
                flight=null; // scope now belongs to different native authority/handoff.
                return true;
            }
            var nav=bird.getNavigation();
            if(nav.method_6345()==old.path())nav.method_6340();
            if(nav.method_6345()==old.path()&&!nav.method_6357())return false;
            flight=null;
            return true;
        }catch(RuntimeException|LinkageError unavailable){return false;}
        finally{cleaning=false;}
    }
    private boolean beginNative(){
        if(retireRequested||ACTIVE.get()!=this||!HuntControlSlots.beginEffect(control))return false;
        writing=true;
        return true;
    }
    private void endNative(){
        writing=false;
        HuntControlSlots.endEffect(control);
        if(retireRequested)retire();
    }
    private static boolean valid(Lease l,int tick){
        return l!=null&&id(l.deployment())&&id(l.encounter())&&l.optIn()!=null&&l.session()!=null&&l.nativeSpecimen()!=null
            &&l.generation()>0&&tick>=0&&l.expires()>tick&&l.expires()-(long)tick<=240;
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    static boolean profile(int realm,int level){return realm==2&&level>=1&&level<=10;}
    private boolean boundCurrent(int tick){
        if(currentBinding==null)return true;
        var b=currentBinding;var held=b.held();long saved=world.method_8510();
        return held!=null&&held.currentMap()&&id(b.retainedWorld())&&profile(b.realm(),b.level())&&RushwaterNativeMelee.mapPins(true,b.archive(),b.region())
            &&held.matchesCurrent(lease.deployment(),b.retainedWorld(),bird.method_5667(),lease.nativeSpecimen().getUuid(),b.boundSavedTick(),saved,b.archive(),b.region())
            &&exactBankLoaded(world)&&authority.approvedCurrentMap(server,world,actor,bird,lease,b,tick)
            &&world.method_8510()==saved&&server.method_3780()==tick
            &&original(world,bird)&&bird.getPokemon()==lease.nativeSpecimen()
            &&securePlayer(server,world,actor,handler,transport,lease.session())
            &&held.matchesCurrent(lease.deployment(),b.retainedWorld(),bird.method_5667(),lease.nativeSpecimen().getUuid(),b.boundSavedTick(),saved,b.archive(),b.region());
    }
    private boolean boundCommercial(int tick){
        if(commercialBinding==null)return true;
        var b=commercialBinding;var held=b.held();long saved=world.method_8510();
        return held!=null&&held.commercialMap()&&id(b.retainedWorld())&&profile(b.realm(),b.level())&&RushwaterNativeMelee.mapPins(false,true,b.archive(),b.region())
            &&held.matchesCommercial(lease.deployment(),b.retainedWorld(),bird.method_5667(),lease.nativeSpecimen().getUuid(),b.boundSavedTick(),saved,b.archive(),b.region())
            &&exactBankLoaded(world)&&authority.approvedCommercialMap(server,world,actor,bird,lease,b,tick)
            &&world.method_8510()==saved&&server.method_3780()==tick
            &&original(world,bird)&&bird.getPokemon()==lease.nativeSpecimen()
            &&securePlayer(server,world,actor,handler,transport,lease.session())
            &&held.matchesCommercial(lease.deployment(),b.retainedWorld(),bird.method_5667(),lease.nativeSpecimen().getUuid(),b.boundSavedTick(),saved,b.archive(),b.region());
    }
    private boolean current(int tick){
        if(checking||retireRequested||(control!=null&&!HuntControlSlots.current(control)))return false;
        checking=true;
        try{
            if(!runtime(server,world)||channel.get(handler)!=transport||!securePlayer(server,world,actor,handler,transport,lease.session())
                ||!original(world,bird)||bird.getPokemon()!=lease.nativeSpecimen()||!valid(lease,tick))return false;
            var audit=authority.current(server,world,actor,bird,tick);
            return lease.same(audit)&&server.method_3780()==tick&&!retireRequested&&boundCurrent(tick)&&boundCommercial(tick);
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return false;}
        finally{checking=false;}
    }
    static boolean runtime(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        return cfg.field_16813&&cfg.field_39018&&cfg.field_16805&&!cfg.field_16818&&!cfg.field_16819&&!cfg.field_16806
            &&!cfg.field_44985&&"127.0.0.1".equals(cfg.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(cfg.field_16820)&&s.method_3760().method_14614();
    }
    static boolean securePlayer(MinecraftServer s,class_3218 w,class_3222 a,class_3244 h,class_2535 c,class_7822 signed){
        if(h==null||c==null||signed==null||signed.method_51466()||!id(signed.comp_1085())||a.field_13987!=h
            ||h.method_32311()!=a||a.method_45163()!=signed||a.method_37908()!=w||a.method_31481()||!a.method_5805()
            ||a.field_13974.method_14257()!=class_1934.field_9216||PlayerExtensionsKt.isInBattle(a)
            ||!c.method_10758()||!c.method_10771()||c.method_10756())return false;
        var profile=a.method_7334();var mgr=s.method_3760();var peer=c.method_10755();
        return profile!=null&&a.method_5667().equals(profile.getId())&&mgr.method_14602(a.method_5667())==a
            &&mgr.method_14587(profile)&&!mgr.method_14569(profile)
            &&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
    }
    static boolean original(class_3218 w,PokemonEntity bird){
        var p=bird.getPokemon();
        return bird.method_37908()==w&&w.method_14190(bird.method_5667())==bird&&!bird.method_31481()&&bird.method_5805()
            &&bird.getBattleId()==null&&!bird.isBattling()&&!bird.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==2
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()
            &&"cobblemon:spearow".equals(p.getSpecies().getResourceIdentifier().toString());
    }
    static boolean versions(){
        return mod("minecraft","1.21.1")&&mod("fabricloader","0.20.1")
            &&mod("fabric-api","0.116.19+1.21.1")&&mod("cobblemon","1.8.4+1.21.1");
    }
    private static boolean mod(String id,String pinned){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->pinned.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static Point pt(net.minecraft.class_1297 e){return new Point(e.method_23317(),e.method_23318(),e.method_23321());}
    private Frame frame(int tick){
        Point p=pt(actor),b=pt(bird);
        boolean near=territorial(p)&&territorial(b)&&actor.method_24828()&&bird.method_24828()&&bird.method_5968()==null;
        return new Frame(tick,near,near&&actor.method_6057(bird)&&bird.method_6057(actor),p,b);
    }
    static boolean exactBankLoaded(class_3218 w){
        for(int x=MIN_X;x<=MAX_X;x++)for(int z=MIN_Z;z<=MAX_Z;z++)if(!dry(w,new Cell(x,z)))return false;
        return true;
    }
    static boolean dry(class_3218 w,Cell cell){
        int x=cell.x(),z=cell.z();
        if(!cell.inside()||!w.method_8398().method_12123(x>>4,z>>4))return false;
        var floor=w.method_8320(new class_2338(x,Y-1,z)).method_26204();
        if(!"minecraft:tuff".equals(class_7923.field_41175.method_10221(floor).toString()))return false;
        for(int y=Y;y<Y+3;y++)if(!w.method_8320(new class_2338(x,y,z)).method_26215())return false;
        return true;
    }
    private boolean safe(Cell from,Cell to,Frame f){
        if(!dry(world,from)||!dry(world,to)||Math.abs(from.x()-to.x())+Math.abs(from.z()-to.z())!=1
            ||!personalSpace(f.actor(),f.specimen(),to))return false;
        double x0=Math.min(from.x(),to.x()),x1=Math.max(from.x(),to.x())+1;
        double z0=Math.min(from.z(),to.z()),z1=Math.max(from.z(),to.z())+1;
        // Verify safety across the swept lane, including nonparticipants.
        var volume=new class_238(x0-.8,Y-.2,z0-.8,x1+.8,Y+2.4,z1+.8);
        var bounds=bird.method_5829();
        return bounds.field_1323>=x0-.49&&bounds.field_1320<=x1+.49&&bounds.field_1321>=z0-.49
            &&bounds.field_1324<=z1+.49
            &&world.method_8333(bird,volume,e->e instanceof class_1309&&e.method_5805()).isEmpty();
    }
    private static class_9 node(Cell p){
        var x=new class_9(p.x(),Y,p.z());
        x.field_41=class_7.field_12; // WALKABLE; do not invoke Omni path search or a flying path type.
        return x;
    }
    private void beforeMovement(){
        var own=flight;
        if(own==null)return;
        if(checking||writing||cleaning){close();return;}
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            var nav=bird.getNavigation();
            if(nav.method_6345()!=own.path()){
                flight=null; // Another native owner replaced it; do not stop its route.
                state.interruptedBeforeMovement(now);
                return;
            }
            var observed=frame(now); // Already-native targets make frame.current false.
            if(!state.keepBeforeMovement(observed,own.startTick())||nav.method_6357()
                ||!safe(own.start(),own.end(),observed)){
                state.interruptedBeforeMovement(now);
                if(!releaseNavigation())close();
            }
        }catch(RuntimeException|LinkageError unavailable){close();}
    }
    private void tick(){
        if(!server.method_18854()||checking)return;
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            var observed=frame(now);
            var mode=state.tick(observed);
            var nav=bird.getNavigation();
            if(flight!=null){
                var own=flight;
                if(nav.method_6345()!=own.path()){flight=null;return;}
                if(nav.method_6357()||mode==Mode.RELEASE||!contact(observed)||now-(long)own.startTick()>10
                    ||!safe(own.start(),own.end(),observed))
                    if(!releaseNavigation())close();
                return;
            }
            if(mode!=Mode.STALK||retireRequested||ACTIVE.get()!=this||!nav.method_6357()||nav.method_6345()!=null
                ||nav.method_6355()!=null)return;
            var to=RushwaterTerritory.next(observed,(from,dest)->safe(from,dest,observed));
            if(to==null||!current(now)||!observed.equals(frame(now))||retireRequested||ACTIVE.get()!=this)return;
            var from=observed.specimen().feet();
            if(!safe(from,to,observed)||nav.method_6345()!=null||!nav.method_6357()||nav.method_6355()!=null)return;
            var path=new class_11(new ArrayList<>(List.of(node(from),node(to))),new class_2338(to.x(),Y,to.z()),true);
            if(!beginNative())return;
            try{
                if(!HuntControlSlots.current(control)||retireRequested)return;
                flight=new Flight(path,from,to,now);
                boolean started=nav.method_6334(path,.65);
                if(nav.method_6345()!=path)flight=null;
                else if(!started&&!releaseNavigation())close();
            }finally{endNative();}
        }catch(RuntimeException|LinkageError unavailable){close();}
    }
}
