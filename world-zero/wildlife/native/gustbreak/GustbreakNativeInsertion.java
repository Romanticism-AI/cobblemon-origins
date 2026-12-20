package origins.gustbreak;

import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.atomic.AtomicReferenceArray;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1297;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;

/** Explicit private one-shot native add + actual Fabric ENTITY_LOAD proof, never auto-started. */
final class GustbreakNativeInsertion {
    private static final AtomicReference<GustbreakNativeInsertion> ACTIVE=new AtomicReference<>();
    private enum Listeners { NEW, INSTALLED, POISONED }
    private static Listeners listeners=Listeners.NEW;
    private static boolean preparing;
    enum Result { NOT_READY, FENCED, QUEUED_B }
    interface PrivateIssuer {
        // These two checks must independently attest the actual retained save/exact region and
        // current issued Zapdos participant opted into this exact private insertion. No tags/packets.
        Object retained(MinecraftServer s,class_3218 w,UUID durableWorld,String region,long savedTick);
        GustbreakPopulation.Bed demand(class_3218 w,class_3222 actor,GustbreakPopulation.Habitat h);
    }
    private record Borrowed(class_3222 actor,class_3244 handler,class_2535 channel,class_7822 signed,
                    GustbreakPopulation.Habitat site,PokemonEntity entity,Pokemon pokemon,
                    GustbreakQueuedBinding.Ticket ticket){}
    private final MinecraftServer server;
    private final class_3218 world;
    private final GustbreakQueuedBinding queue;
    private final PrivateIssuer issuer;
    private final Object review;
    private final Field transport;
    private final GustbreakInsertionCorrelation correlation=new GustbreakInsertionCorrelation();
    /** Private constructor: only a confirmed synchronous native add can supply it.
     * Same-JVM evidence; not a save/restart token, participant grant, or permission to repair P. */
    static final class PositiveAdd {
        private final GustbreakPendingJoin.Witness evidence;
        private PositiveAdd(GustbreakPendingJoin.Witness e){evidence=e;}
        GustbreakPendingJoin.Witness read(){return evidence;}
        @Override public String toString(){return "[Gustbreak insertion evidence; no authority]";}
    }
    private final AtomicReferenceArray<PositiveAdd> lastPositive=new AtomicReferenceArray<>(
        GustbreakPopulation.Habitat.values().length);

    private volatile Borrowed request;
    private volatile boolean revoked;
    private boolean inspecting;

    private GustbreakNativeInsertion(MinecraftServer s,class_3218 w,GustbreakQueuedBinding j,PrivateIssuer i,
                    Object r,Field f){server=s;world=w;queue=j;issuer=i;review=r;transport=f;}

    static synchronized GustbreakNativeInsertion arm(boolean requested,MinecraftServer s,class_3218 w,
                    GustbreakQueuedBinding j,PrivateIssuer i){
        if(!requested||s==null||w==null||j==null||i==null||!j.available()||!s.method_18854()
            ||preparing||ACTIVE.get()!=null||listeners==Listeners.POISONED)return null;
        preparing=true;
        try{
            if(!privateRuntime(s,w)||!pins())return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            long t=w.method_8510();
            var verified=t<0?null:i.retained(s,w,j.retainedWorld,GustbreakPopulation.REGION,t);
            if(verified==null||w.method_8510()!=t||!j.attachOnce())return null;
            var instance=new GustbreakNativeInsertion(s,w,j,i,verified,f);
            boolean owns=false;
            try{
                if(listeners==Listeners.NEW){
                    listeners=Listeners.POISONED;
                    register();
                    listeners=Listeners.INSTALLED;
                }
                owns=instance.current(t)&&ACTIVE.compareAndSet(null,instance);
                return owns?instance:null;
            }finally{if(!owns)instance.close();}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
        finally{preparing=false;}
    }
    private static void register(){
        ServerEntityEvents.ENTITY_LOAD.register(GustbreakNativeInsertion::nativeLoaded);
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var a=ACTIVE.get();if(a!=null&&a.server.method_18854())a.correlation.unloaded(w,e);
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var a=ACTIVE.get();var x=a==null?null:a.request;
            if(x!=null&&a.server==s&&x.handler()==h)a.close();
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{
            var a=ACTIVE.get();if(a!=null&&a.server==s)a.close();
        });
    }
    void close(){
        revoked=true;
        var x=request;
        if(x!=null)queue.abandon(x.ticket());
        ACTIVE.compareAndSet(this,null);
        queue.requestClose();
    }

    /** Explicit private operator request for a supplied already prepared original, never a search or creation. */
    GustbreakQueuedBinding.Ticket offer(class_3222 who,GustbreakPopulation.Habitat site,PokemonEntity fresh,int delay){
        if(revoked||inspecting||!server.method_18854()||ACTIVE.get()!=this||request!=null
            ||who==null||site==null||fresh==null||delay<6||delay>24)return null;
        inspecting=true;
        try{
            long now=world.method_8510();
            var handler=who.field_13987;
            if(handler==null)return null;
            var channel=(class_2535)transport.get(handler);
            var signed=who.method_45163();
            var specimen=fresh.getPokemon();
            if(!current(now)||!seat(who,handler,channel,signed,site,now)||!original(site,fresh,specimen,false)
                ||!landingClear(site,fresh)||world.method_8510()!=now||revoked)return null;
            var ticket=queue.submit(site,now,now+delay,fresh.method_5667(),specimen.getUuid());
            if(ticket==null)return null;
            request=new Borrowed(who,handler,channel,signed,site,fresh,specimen,ticket);
            if(revoked||ACTIVE.get()!=this){queue.abandon(ticket);return null;}
            return ticket;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
        finally{inspecting=false;}
    }

    /** The private host may call this explicitly at the selected saved tick. No scheduled tick handler. */
    Result attempt(GustbreakQueuedBinding.Ticket ticket){
        var x=request;
        if(revoked||inspecting||!server.method_18854()||ACTIVE.get()!=this||x==null||x.ticket()!=ticket)return Result.FENCED;
        long now=world.method_8510();
        if(now<ticket.savedTick)return Result.NOT_READY;
        if(now>ticket.savedTick||!queue.claim(ticket,now)){queue.abandon(ticket);request=null;return Result.FENCED;}
        inspecting=true;
        GustbreakInsertionCorrelation.Expected frame=null;
        try{
            if(!current(now)||!seat(x.actor(),x.handler(),x.channel(),x.signed(),x.site(),now)
                ||!original(x.site(),x.entity(),x.pokemon(),false)||!landingClear(x.site(),x.entity())
                ||!ticket.entity.equals(x.entity().method_5667())||!ticket.pokemon.equals(x.pokemon().getUuid())
                ||world.method_8510()!=now||revoked||ACTIVE.get()!=this)return Result.FENCED;
            frame=new GustbreakInsertionCorrelation.Expected(world,x.entity(),x.pokemon(),ticket.entity,ticket.pokemon,now);
            if(!correlation.begin(frame))return Result.FENCED;
            boolean inserted=world.method_18768(x.entity()); // exactly one native add, never reissued
            boolean nativeOriginal=!revoked&&ACTIVE.get()==this&&world.method_8510()==now
                &&original(x.site(),x.entity(),x.pokemon(),true)&&current(now)
                &&seat(x.actor(),x.handler(),x.channel(),x.signed(),x.site(),now)
                &&original(x.site(),x.entity(),x.pokemon(),true)&&world.method_8510()==now;
            if(!correlation.finish(frame,inserted,nativeOriginal))return Result.FENCED;
            lastPositive.set(x.site().ordinal(),new PositiveAdd(new GustbreakPendingJoin.Witness(queue.retainedWorld,
                x.site(),now,server,world,x.entity(),x.pokemon(),ticket.entity,ticket.pokemon)));
            return queue.queueBound(ticket,now,ticket.entity,ticket.pokemon)?Result.QUEUED_B:Result.FENCED;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return Result.FENCED;}
        finally{
            if(frame!=null)correlation.finish(frame,false,false);
            queue.abandon(ticket); // preserves B already queued; otherwise keeps durable P quarantined
            request=null;inspecting=false;
        }
    }
    /** Read-only diagnostic access, including after explicit shutdown of this candidate. */
    PositiveAdd observedAdd(class_3218 actualWorld,GustbreakPopulation.Habitat site){
        return site!=null&&actualWorld==world&&server.method_18854()?lastPositive.get(site.ordinal()):null;
    }
    private static void nativeLoaded(class_1297 e,class_3218 w){
        var a=ACTIVE.get();
        if(a==null||!a.server.method_18854()||!a.inspecting||a.request==null)return;
        if(!(e instanceof PokemonEntity p))return;
        try{
            var mon=p.getPokemon();
            a.correlation.loaded(w,p,mon,p.method_5667(),mon==null?null:mon.getUuid(),w.method_8510());
        }catch(RuntimeException|LinkageError denied){
            a.correlation.unloaded(w,e); // poison only the exact active candidate; never disrupt Minecraft's add
        }
    }
    private boolean current(long now){
        return !revoked&&privateRuntime(server,world)&&queue.available()&&world.method_8510()==now
            &&issuer.retained(server,world,queue.retainedWorld,GustbreakPopulation.REGION,now)==review;
    }
    private boolean seat(class_3222 a,class_3244 h,class_2535 c,class_7822 signed,GustbreakPopulation.Habitat site,long tick)
            throws ReflectiveOperationException {
        if(c==null||signed==null||signed.method_51466()||!real(signed.comp_1085())||a.field_13987!=h
            ||h.method_32311()!=a||a.method_45163()!=signed||a.method_37908()!=world||a.method_31481()||!a.method_5805()
            ||a.field_13974.method_14257()!=class_1934.field_9216||transport.get(h)!=c||!c.method_10758()
            ||!c.method_10771()||c.method_10756())return false;
        var p=a.method_7334();var manager=server.method_3760();var addr=c.method_10755();
        if(p==null||!a.method_5667().equals(p.getId())||manager.method_14602(a.method_5667())!=a
            ||!manager.method_14587(p)||manager.method_14569(p)
            ||!(addr instanceof InetSocketAddress ip)||ip.getAddress()==null||!ip.getAddress().isLoopbackAddress())
            return false;
        double x=a.method_23317()-site.x-.5,y=a.method_23318()-site.y,z=a.method_23321()-site.z-.5;
        double distance=x*x+y*y+z*z;
        var b=issuer.demand(world,a,site);
        var d=b==null?null:b.demand();
        return distance>=16&&distance<=196&&b!=null&&b.worldTick()==tick&&b.allTerritoryLoaded()&&b.exactSurveyedBed()
            &&d!=null&&a.method_5667().equals(d.player())&&d.session()==signed&&d.realm()==2
            &&d.level()>=6&&d.level()<=10&&d.currentIssued()&&d.aliveAdventure()&&!d.entrySafe()
            &&Double.isFinite(d.bedDistance())&&Math.abs(Math.sqrt(distance)-d.bedDistance())<=.001;
    }
    private boolean original(GustbreakPopulation.Habitat h,PokemonEntity e,Pokemon p,boolean added){
        if(e==null||p==null||e.getPokemon()!=p||e.method_37908()!=world||!real(e.method_5667())||!real(p.getUuid())
            ||(added?world.method_14190(e.method_5667())!=e:world.method_14190(e.method_5667())!=null)
            ||p.getSpecies()==null||p.getSpecies().getResourceIdentifier()==null
            ||PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())!=p.getSpecies()
            ||!h.species.equals(p.getSpecies().getResourceIdentifier().toString())||p.getForm()!=p.getSpecies().getStandardForm()
            ||p.getLevel()!=h.level||p.getCurrentHealth()<1||!e.method_5805()||e.method_31481()||e.isBattleClone()
            ||p.isBattleClone()||e.getBattleId()!=null||e.isBattling()||!p.isUncatchable()
            ||p.getOwnerUUID()!=null||p.getStoreCoordinates().get()!=null||p.getOriginalTrainer()!=null
            ||p.getOriginalTrainerType()!=OriginalTrainerType.NONE)return false;
        return Math.abs(e.method_23317()-(h.x+.5))<=.125&&Math.abs(e.method_23318()-h.y)<=.125
            &&Math.abs(e.method_23321()-(h.z+.5))<=.125;
    }
    private boolean landingClear(GustbreakPopulation.Habitat h,PokemonEntity original){
        // All actual occupied-territory chunk indices, including inclusive edges.
        for(int cx=(h.x-18)>>4;cx<=(h.x+18)>>4;cx++)for(int cz=(h.z-18)>>4;cz<=(h.z+18)>>4;cz++)
            if(!world.method_8398().method_12123(cx,cz))return false;
        var floor=world.method_8320(new class_2338(h.x,h.y-1,h.z)).method_26204();
        if(!("minecraft:"+h.support).equals(class_7923.field_41175.method_10221(floor).toString()))return false;
        for(int x=h.x-1;x<=h.x+1;x++)for(int z=h.z-1;z<=h.z+1;z++)for(int y=h.y;y<h.y+3;y++)
            if(!world.method_8320(new class_2338(x,y,z)).method_26215())return false;
        var b=original.method_5829();
        if(!(b.field_1323>=h.x-1&&b.field_1320<=h.x+2&&b.field_1321>=h.z-1&&b.field_1324<=h.z+2
            &&b.field_1322>=h.y-.125&&b.field_1325<=h.y+3))return false;
        var territory=new class_238(h.x-18,h.y-6,h.z-18,h.x+19,h.y+7,h.z+19);
        var landing=new class_238(h.x-1.5,h.y-.1,h.z-1.5,h.x+2.5,h.y+3,h.z+2.5);
        return world.method_8333(original,territory,e->e instanceof PokemonEntity&&e.method_5805()).isEmpty()
            &&world.method_8333(original,landing,e->e instanceof class_1309&&e.method_5805()).isEmpty();
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private static boolean privateRuntime(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var p=d.method_16705();
        return p.field_16813&&p.field_39018&&p.field_16805&&!p.field_16818&&!p.field_16819&&!p.field_16806
            &&!p.field_44985&&"127.0.0.1".equals(p.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(p.field_16820)&&s.method_3760().method_14614();
    }
    private static boolean pins(){
        return mod("minecraft","1.21.1")&&mod("fabricloader","0.20.1")&&mod("fabric-api","0.116.19+1.21.1")
            &&mod("cobblemon","1.8.4+1.21.1");
    }
    private static boolean mod(String k,String v){
        return FabricLoader.getInstance().getModContainer(k)
            .map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
}
