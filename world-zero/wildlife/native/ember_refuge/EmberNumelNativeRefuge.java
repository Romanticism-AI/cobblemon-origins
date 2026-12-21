package origins.ember.refuge;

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
import net.minecraft.class_1282;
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
import net.minecraft.class_8111;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;
import origins.population.signed.CurrentBoundSpecimen;
import origins.population.signed.CommercialBoundSpecimen;
import static origins.ember.refuge.NumelRefugeDecision.*;

/** One explicitly enrolled Ember Scrape F078: actual defensive retreat, no combat writer. */
final class EmberNumelNativeRefuge {
    private static final AtomicReference<EmberNumelNativeRefuge> ACTIVE=new AtomicReference<>();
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
    record CurrentBinding(UUID retainedWorld,CurrentBoundSpecimen held,String archive,String region,int realm,int level){}
    record CommercialBinding(UUID retainedWorld,CommercialBoundSpecimen held,String archive,String region,int realm,int level){}
    @FunctionalInterface interface PrivateEncounter {
        /** Independently reviewed native deployment, explicit current territorial opt-in and exact
         * spawned F078 encounter/instance at the exact independently reviewed Ember bench. No tag, score, packet, proximity or spawn selector is proof.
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
    private final PokemonEntity numel;
    private final Field channel;
    private final PrivateEncounter authority;
    private final Lease lease;
    private final CurrentBinding currentBinding;
    private final CommercialBinding commercialBinding;
    private final NumelRefugeDecision state=new NumelRefugeDecision();
    private volatile boolean retireRequested;
    private HuntControlSlots.Ticket control;
    private boolean checking,writing,cleaning;
    private Flight flight;
    private int expectedIndex;

    private EmberNumelNativeRefuge(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity b,Field f,
                    class_2535 c,PrivateEncounter h,Lease l,CurrentBinding currentBinding,CommercialBinding commercialBinding){
        server=s;world=w;actor=a;handler=a.field_13987;transport=c;numel=b;channel=f;authority=h;lease=l;this.currentBinding=currentBinding;this.commercialBinding=commercialBinding;
    }
    static synchronized EmberNumelNativeRefuge arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,
                    PokemonEntity b,PrivateEncounter h){
        return arm(requested,s,w,a,b,h,null,null);
    }
    static synchronized EmberNumelNativeRefuge armCurrent(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,
                    PokemonEntity b,PrivateEncounter h,CurrentBinding binding){
        if(binding==null)return null;
        return arm(requested,s,w,a,b,h,binding,null);
    }
    static synchronized EmberNumelNativeRefuge armCommercial(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity b,PrivateEncounter h,CommercialBinding binding){
        if(binding==null)return null;
        return arm(requested,s,w,a,b,h,null,binding);
    }
    private static EmberNumelNativeRefuge arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,
                    PokemonEntity b,PrivateEncounter h,CurrentBinding binding,CommercialBinding commercial){
        if(!requested||s==null||w==null||a==null||b==null||h==null||!s.method_18854()||ACTIVE.get()!=null
            ||installed==Installed.POISONED||preparing)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||!exactRefugeLoaded(w)||a.field_13987==null||!original(w,b))return null;
            var field=class_8609.class.getDeclaredField("field_45013");
            if(field.getType()!=class_2535.class||!field.trySetAccessible())return null;
            var socket=(class_2535)field.get(a.field_13987);
            int tick=s.method_3780();
            if(!securePlayer(s,w,a,a.field_13987,socket,a.method_45163()))return null;
            var lease=h.current(s,w,a,b,tick);
            if(!valid(lease,tick)||lease.generation()<=generation)return null;
            var own=new EmberNumelNativeRefuge(s,w,a,b,field,socket,h,lease,binding,commercial);
            if(!own.current(tick))return null;
            own.control=HuntControlSlots.reserve(HuntControlSlots.Kind.EMBER_REFUGE,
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
        ServerLivingEntityEvents.ALLOW_DAMAGE.register(EmberNumelNativeRefuge::before);
        ServerLivingEntityEvents.AFTER_DAMAGE.register(EmberNumelNativeRefuge::after);
        ServerTickEvents.END_SERVER_TICK.register(s->{
            var self=ACTIVE.get();if(self!=null&&self.server==s&&s.method_18854())self.tick();
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var self=ACTIVE.get();if(self!=null&&self.server==s&&self.handler==h)self.close();
        });
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var self=ACTIVE.get();if(self!=null&&self.world==w&&(self.numel==e||self.actor==e))self.close();
        });
        ServerLivingEntityEvents.AFTER_DEATH.register((e,d)->{
            var self=ACTIVE.get();if(self!=null&&(self.numel==e||self.actor==e))self.close();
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
            if(!original(world,numel)||numel.getPokemon()!=lease.nativeSpecimen()){
                flight=null; // scope now belongs to different native authority/handoff.
                return true;
            }
            var nav=numel.getNavigation();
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
    static boolean profile(int realm,int level){return realm==3&&level>=1&&level<=10;}
    private boolean boundCurrent(int tick){
        if(currentBinding==null)return true;
        var b=currentBinding;var held=b.held();long saved=world.method_8510();
        return held!=null&&id(b.retainedWorld())&&profile(b.realm(),b.level())&&"02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7".equals(b.archive())
            &&"dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7".equals(b.region())
            &&held.matches(lease.deployment(),b.retainedWorld(),"F078",numel.method_5667(),lease.nativeSpecimen().getUuid(),b.archive(),b.region(),saved)
            &&exactRefugeLoaded(world)&&authority.approvedCurrentMap(server,world,actor,numel,lease,b,tick)
            &&world.method_8510()==saved&&server.method_3780()==tick
            &&original(world,numel)&&numel.getPokemon()==lease.nativeSpecimen()
            &&securePlayer(server,world,actor,handler,transport,lease.session())
            &&held.matches(lease.deployment(),b.retainedWorld(),"F078",numel.method_5667(),lease.nativeSpecimen().getUuid(),b.archive(),b.region(),saved);
    }
    private boolean boundCommercial(int tick){
        if(commercialBinding==null)return true;
        var b=commercialBinding;var held=b.held();long saved=world.method_8510();
        return held!=null&&id(b.retainedWorld())&&profile(b.realm(),b.level())&&"31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9".equals(b.archive())
            &&"dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7".equals(b.region())
            &&held.matches(lease.deployment(),b.retainedWorld(),"F078",numel.method_5667(),lease.nativeSpecimen().getUuid(),b.archive(),b.region(),saved)
            &&exactRefugeLoaded(world)&&authority.approvedCommercialMap(server,world,actor,numel,lease,b,tick)
            &&world.method_8510()==saved&&server.method_3780()==tick
            &&original(world,numel)&&numel.getPokemon()==lease.nativeSpecimen()
            &&securePlayer(server,world,actor,handler,transport,lease.session())
            &&held.matches(lease.deployment(),b.retainedWorld(),"F078",numel.method_5667(),lease.nativeSpecimen().getUuid(),b.archive(),b.region(),saved);
    }
    private boolean current(int tick){
        if(checking||retireRequested||(control!=null&&!HuntControlSlots.current(control)))return false;
        checking=true;
        try{
            if(!runtime(server,world)||channel.get(handler)!=transport||!securePlayer(server,world,actor,handler,transport,lease.session())
                ||!original(world,numel)||numel.getPokemon()!=lease.nativeSpecimen()||!valid(lease,tick))return false;
            var audit=authority.current(server,world,actor,numel,tick);
            return lease.same(audit)&&server.method_3780()==tick&&!retireRequested&&boundCurrent(tick)&&boundCommercial(tick);
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return false;}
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
    private static boolean original(class_3218 w,PokemonEntity numel){
        var p=numel.getPokemon();
        return numel.method_37908()==w&&w.method_14190(numel.method_5667())==numel&&!numel.method_31481()&&numel.method_5805()
            &&numel.getBattleId()==null&&!numel.isBattling()&&!numel.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==2
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()
            &&"cobblemon:numel".equals(p.getSpecies().getResourceIdentifier().toString());
    }
    private static boolean versions(){
        return mod("minecraft","1.21.1")&&mod("fabricloader","0.20.1")
            &&mod("fabric-api","0.116.19+1.21.1")&&mod("cobblemon","1.8.4+1.21.1");
    }
    private static boolean mod(String id,String pinned){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->pinned.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static Point pt(net.minecraft.class_1297 e){return new Point(e.method_23317(),e.method_23318(),e.method_23321());}
    private boolean contact(){
        return NumelRefugeDecision.contact(pt(actor),pt(numel))&&actor.method_24828()&&numel.method_24828()
            &&numel.method_5968()==null&&actor.method_6057(numel)&&numel.method_6057(actor);
    }
    private boolean direct(class_1282 d){
        return d!=null&&d.method_49708(class_8111.field_42320)&&d.method_5526()==actor&&d.method_5529()==actor;
    }
    private static boolean before(class_1309 victim,class_1282 d,float amount){
        var a=ACTIVE.get();
        if(a==null||a.numel!=victim||!a.server.method_18854())return true;
        try{
            int tick=a.server.method_3780();
            if(a.checking){a.state.interfere(tick);return true;}
            float hp=victim.method_6032();
            if(!a.current(tick)){a.close();return true;}
            a.state.before(tick,d,hp,amount,a.direct(d)&&a.contact()&&index(pt(a.numel))==0&&ACTIVE.get()==a
                &&Float.floatToIntBits(hp)==Float.floatToIntBits(victim.method_6032()));
        }catch(RuntimeException|LinkageError unavailable){a.close();}
        return true;
    }
    private static void after(class_1309 victim,class_1282 d,float base,float dealt,boolean blocked){
        var a=ACTIVE.get();
        if(a==null||a.numel!=victim||!a.server.method_18854())return;
        try{
            int tick=a.server.method_3780();
            if(a.checking){a.state.interfere(tick);return;}
            if(!a.state.awaiting(tick))return;
            float hp=victim.method_6032();
            if(!a.current(tick)){a.close();return;}
            boolean before=a.state.engaged();
            a.state.after(tick,d,hp,base,dealt,blocked,a.direct(d)&&a.contact()&&index(pt(a.numel))==0
                &&ACTIVE.get()==a&&Float.floatToIntBits(hp)==Float.floatToIntBits(victim.method_6032()));
            if(!before&&a.state.engaged())a.expectedIndex=0;
        }catch(RuntimeException|LinkageError unavailable){a.close();}
    }
    private static boolean exactRefugeLoaded(class_3218 w){
        for(var p:ROUTE)if(!tread(w,p))return false;
        return true;
    }
    private static boolean tread(class_3218 w,Cell p){
        int x=p.x(),z=p.z();
        if(!ROUTE.contains(p)||!w.method_8398().method_12123(x>>4,z>>4))return false;
        var floor=w.method_8320(new class_2338(x,Y-1,z)).method_26204();
        if(!"minecraft:blackstone".equals(class_7923.field_41175.method_10221(floor).toString()))return false;
        for(int y=Y;y<Y+3;y++)if(!w.method_8320(new class_2338(x,y,z)).method_26215())return false;
        return true;
    }
    private boolean safe(Cell from,Cell to,Point player,Point actorPos,boolean starting){
        if(!tread(world,from)||!tread(world,to)||ROUTE.indexOf(to)!=ROUTE.indexOf(from)+1
            ||!(starting?goesAway(player,actorPos,to):continuesAway(player,actorPos,to)))return false;
        // Actual Numel collision envelope must fit entirely on these two freshly confirmed cells,
        // even while between nodes. Check space for other living entities along the moving body.
        double x0=Math.min(from.x(),to.x()),x1=Math.max(from.x(),to.x())+1;
        double z0=Math.min(from.z(),to.z()),z1=Math.max(from.z(),to.z())+1;
        var b=numel.method_5829();
        double halfX=(b.field_1320-b.field_1323)/2,halfZ=(b.field_1324-b.field_1321)/2;
        if(!Double.isFinite(halfX+halfZ)||halfX<0||halfZ<0||halfX>.49||halfZ>.49
            ||b.field_1323<x0||b.field_1320>x1||b.field_1321<z0||b.field_1324>z1
            ||b.field_1322<Y-.15||b.field_1325>Y+3)return false;
        var volume=new class_238(x0-.4,Y-.15,z0-.4,x1+.4,Y+2.4,z1+.4);
        return world.method_8333(numel,volume,e->e instanceof class_1309&&e.method_5805()).isEmpty();
    }
    private static class_9 node(Cell p){
        var v=new class_9(p.x(),Y,p.z());
        v.field_41=class_7.field_12; // pinned WALKABLE, not potential flight or lava.
        return v;
    }
    private void tick(){
        if(!server.method_18854()||checking)return;
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            boolean visible=contact();
            var action=state.tick(now,visible);
            var nav=numel.getNavigation();
            if(flight!=null){
                var own=flight;
                var path=nav.method_6345();
                if(path!=own.path()||nav.method_6357()){
                    flight=null;
                    // A foreign path never advances our state. Native null can count as
                    // normal completion only when navigation is idle and the exact leaf was reached.
                    if((path!=null&&path!=own.path())||!nav.method_6357()||ROUTE.indexOf(own.start())!=expectedIndex
                        ||!own.end().equals(pt(numel).feet()))state.stop(now);
                    else expectedIndex++;
                    return;
                }
                if(action==Action.RELEASE||!state.engaged()||!visible||now-(long)own.startTick()>11
                    ||!safe(own.start(),own.end(),pt(actor),pt(numel),false)){
                    state.stop(now);
                    if(!releaseNavigation())close();
                }
                return;
            }
            if(retireRequested||ACTIVE.get()!=this)return;
            if(action==Action.BRACE_AWAY){
                if(index(pt(numel))==0&&nav.method_6345()==null&&nav.method_6357()&&numel.method_5968()==null){
                    if(!beginNative())return;
                    try{
                        if(HuntControlSlots.current(control)&&!retireRequested)
                            numel.method_5951(actor,27f,12f); // look only; no broadcast.
                    }finally{endNative();}
                }else state.stop(now);
                return;
            }
            if(action!=Action.RETREAT||!visible)return;
            var old=pt(numel);
            var at=pt(actor);
            var i=index(old);
            if(i!=expectedIndex||i<0||i==ROUTE.size()-1||nav.method_6345()!=null||!nav.method_6357()||nav.method_6355()!=null){
                state.stop(now);return;
            }
            var from=ROUTE.get(i);var to=ROUTE.get(i+1);
            if(!safe(from,to,at,old,true)||!current(now)||retireRequested||ACTIVE.get()!=this
                ||!old.equals(pt(numel))||!at.equals(pt(actor))||!contact()||!safe(from,to,at,old,true)){
                state.stop(now);return;
            }
            if(nav.method_6345()!=null||!nav.method_6357()||nav.method_6355()!=null){state.stop(now);return;}
            var path=new class_11(new ArrayList<>(List.of(node(from),node(to))),new class_2338(to.x(),Y,to.z()),true);
            if(!beginNative())return;
            try{
                if(!HuntControlSlots.current(control)||retireRequested)return;
                flight=new Flight(path,from,to,now);
                boolean requested=nav.method_6334(path,.58);
                if(nav.method_6345()!=path){flight=null;state.stop(now);}
                else if(!requested){state.stop(now);if(!releaseNavigation())close();}
            }finally{endNative();}
        }catch(RuntimeException|LinkageError unavailable){close();}
    }
}
