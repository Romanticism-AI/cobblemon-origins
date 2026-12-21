package origins.rushwater.pursuit;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.util.UUID;
import java.util.WeakHashMap;
import java.util.concurrent.atomic.AtomicReference;
import net.minecraft.class_238;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_8111;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;
import origins.population.signed.RushwaterBoundOriginal;

/** Private proposed F059 melee, unregistered; this is not a normal native attack AI or public activation. */
final class RushwaterNativeMelee implements AutoCloseable {
    private static final String ARCHIVE="7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95";
    private static final String COMMERCIAL_ARCHIVE="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    private static final String CURRENT_ARCHIVE="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    private static final String CURRENT_REGION="276c7e039bb76a6d43912e0b763a7049880fb72bafacb878a3f1236044905318";
    private static final String REGION="e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd";
    private static final AtomicReference<RushwaterNativeMelee> ACTIVE=new AtomicReference<>();
    private static final WeakHashMap<MinecraftServer,Integer> COOLDOWN=new WeakHashMap<>();
    private static boolean preparing;
    private static long lastGeneration;
    record Permission(UUID deployment,UUID retainedWorld,UUID encounter,UUID account,UUID entityId,UUID pokemonId,
            long boundSavedTick,RushwaterBoundOriginal bound,Object independentAttackApproval,class_7822 session,Pokemon pokemon,
            String archive,String region,int realm,int level,long generation,int until){
        boolean same(Permission x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)
                &&encounter.equals(x.encounter)&&account.equals(x.account)&&entityId.equals(x.entityId)
                &&pokemonId.equals(x.pokemonId)&&archive.equals(x.archive)&&region.equals(x.region)
                &&independentAttackApproval==x.independentAttackApproval&&session==x.session&&pokemon==x.pokemon
                &&bound==x.bound&&boundSavedTick==x.boundSavedTick&&realm==x.realm&&level==x.level&&generation==x.generation&&until==x.until;
        }
    }
    @FunctionalInterface interface PrivateHost {
        /** Must supply actual retained signed population B + fleet lock and independently verify same active world,
         * one-time generation, issued current Zapdos profile, and explicit attack (not scouting/pursuit) opt-in.
         * No current host exists. This is never an input packet, JOIN marker, score, tag, or world name alone. */
        Permission current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity bird,int tick);
        default boolean approvedCommercialMap(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity bird,Permission exact,int tick){return false;}
        default boolean approvedCurrentMap(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity bird,Permission exact,int tick){return false;}
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 actor;
    private final PokemonEntity bird;
    private final class_3244 handler;
    private final class_2535 transport;
    private final Field channel;
    private final PrivateHost host;
    private final Permission permission;
    private final boolean currentMap,commercialMap;
    private final HuntControlSlots.Ticket slot;
    private final RushwaterContactWindow window=new RushwaterContactWindow();
    private volatile boolean closed;
    private boolean reading,ticking;
    private RushwaterNativeMelee(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity b,Field field,
            class_2535 c,PrivateHost h,Permission p,HuntControlSlots.Ticket control,boolean currentMap,boolean commercialMap){
        server=s;world=w;actor=a;bird=b;handler=a.field_13987;channel=field;transport=c;host=h;permission=p;slot=control;this.currentMap=currentMap;this.commercialMap=commercialMap;
    }
    static synchronized RushwaterNativeMelee arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity b,PrivateHost h){
        return arm(requested,s,w,a,b,h,false,false);
    }
    static synchronized RushwaterNativeMelee armCurrent(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity b,PrivateHost h){
        return arm(requested,s,w,a,b,h,true,false);
    }
    static synchronized RushwaterNativeMelee armCommercial(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity b,PrivateHost h){
        return arm(requested,s,w,a,b,h,false,true);
    }
    private static RushwaterNativeMelee arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity b,PrivateHost h,boolean currentMap,boolean commercialMap){
        if(!requested||s==null||w==null||a==null||b==null||h==null||!s.method_18854()
            ||ACTIVE.get()!=null||preparing)return null;
        preparing=true;
        try{
            if(!RushwaterNativePursuit.runtime(s,w)||!RushwaterNativePursuit.versions()
                ||!RushwaterNativePursuit.exactBankLoaded(w)||!RushwaterNativePursuit.original(w,b)||a.field_13987==null)return null;
            var field=class_8609.class.getDeclaredField("field_45013");
            if(field.getType()!=class_2535.class||!field.trySetAccessible())return null;
            var channel=(class_2535)field.get(a.field_13987);
            if(!RushwaterNativePursuit.securePlayer(s,w,a,a.field_13987,channel,a.method_45163()))return null;
            int tick=s.method_3780();
            var p=h.current(s,w,a,b,tick);
            if(!matches(p,w,a,b,tick,currentMap,commercialMap)||currentMap&&!h.approvedCurrentMap(s,w,a,b,p,tick)||commercialMap&&!h.approvedCommercialMap(s,w,a,b,p,tick)||p.generation()<=lastGeneration)return null;
            var control=HuntControlSlots.reserve(HuntControlSlots.Kind.RUSHWATER_MELEE,
                new HuntControlSlots.Scope(s,w,a,a.field_13987,p.session(),b,p.pokemon(),p.deployment(),
                    p.account(),p.entityId(),p.pokemonId()));
            if(control==null)return null;
            var candidate=new RushwaterNativeMelee(s,w,a,b,field,channel,h,p,control,currentMap,commercialMap);
            boolean committed=false;
            try{
                committed=candidate.current(tick)&&ACTIVE.compareAndSet(null,candidate);
                if(committed)lastGeneration=p.generation();
                return committed?candidate:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    private static boolean matches(Permission p,class_3218 w,class_3222 a,PokemonEntity b,int tick,boolean currentMap,boolean commercialMap){
        return p!=null&&id(p.deployment())&&id(p.retainedWorld())&&id(p.encounter())&&id(p.account())
            &&id(p.entityId())&&id(p.pokemonId())&&p.independentAttackApproval()!=null&&p.generation()>0
            &&p.realm()==2&&p.level()>=2&&p.level()<=10&&p.session()!=null&&p.session()==a.method_45163()
            &&p.pokemon()!=null&&p.pokemon()==b.getPokemon()&&p.account().equals(a.method_5667())
            &&p.entityId().equals(b.method_5667())&&p.pokemonId().equals(p.pokemon().getUuid())
            &&mapPins(currentMap,commercialMap,p.archive(),p.region())
            &&p.bound()!=null&&(commercialMap?p.bound().matchesCommercial(p.deployment(),p.retainedWorld(),p.entityId(),p.pokemonId(),p.boundSavedTick(),w.method_8510(),p.archive(),p.region()):currentMap?p.bound().matchesCurrent(p.deployment(),p.retainedWorld(),p.entityId(),p.pokemonId(),
                p.boundSavedTick(),w.method_8510(),p.archive(),p.region()):p.bound().matches(p.deployment(),p.retainedWorld(),p.entityId(),p.pokemonId(),p.boundSavedTick(),w.method_8510()))
            &&tick>=0&&p.until()>tick&&p.until()-(long)tick<=180;
    }
    static boolean mapPins(boolean currentMap,String archive,String region){return currentMap?CURRENT_ARCHIVE.equals(archive)&&CURRENT_REGION.equals(region):ARCHIVE.equals(archive)&&REGION.equals(region);}
    static boolean mapPins(boolean currentMap,boolean commercialMap,String archive,String region){return commercialMap?!currentMap&&COMMERCIAL_ARCHIVE.equals(archive)&&CURRENT_REGION.equals(region):mapPins(currentMap,archive,region);}
    private boolean nativeBinding(int now)throws ReflectiveOperationException{
        return !closed&&server.method_3780()==now&&HuntControlSlots.current(slot)
            &&RushwaterNativePursuit.runtime(server,world)&&RushwaterNativePursuit.original(world,bird)
            &&channel.get(handler)==transport&&RushwaterNativePursuit.securePlayer(server,world,actor,handler,transport,permission.session())
            &&matches(permission,world,actor,bird,now,currentMap,commercialMap)&&(!(currentMap||commercialMap)||RushwaterNativePursuit.exactBankLoaded(world));
    }
    private boolean current(int now)throws ReflectiveOperationException{
        if(closed||reading||!HuntControlSlots.current(slot))return false;
        reading=true;
        try{
            if(!nativeBinding(now))return false;
            return permission.same(host.current(server,world,actor,bird,now))&&(!currentMap||host.approvedCurrentMap(server,world,actor,bird,permission,now))&&(!commercialMap||host.approvedCommercialMap(server,world,actor,bird,permission,now))&&nativeBinding(now);
        }finally{reading=false;}
    }
    private static boolean feet(net.minecraft.class_1297 entity){
        return entity.method_24828()&&RushwaterContactWindow.core(entity.method_23317(),entity.method_23318(),entity.method_23321());
    }
    private boolean contact(){
        if(!feet(actor)||!feet(bird)||actor.method_5655()||actor.method_6032()<8f||!Float.isFinite(actor.method_6032())
            ||bird.method_5968()!=null||!bird.getNavigation().method_6357()||bird.getNavigation().method_6345()!=null
            ||!actor.method_6057(bird)||!bird.method_6057(actor)
            ||!RushwaterContactWindow.range(actor.method_23317()-bird.method_23317(),actor.method_23321()-bird.method_23321()))return false;
        double x=actor.method_23317(),z=actor.method_23321();
        int fx=(int)Math.floor(x),fz=(int)Math.floor(z);
        for(int a=fx-1;a<=fx+1;a++)for(int b=fz-1;b<=fz+1;b++)
            if(!RushwaterNativePursuit.dry(world,new RushwaterTerritory.Cell(a,b)))return false;
        int bx=(int)Math.floor(bird.method_23317()),bz=(int)Math.floor(bird.method_23321());
        return RushwaterNativePursuit.dry(world,new RushwaterTerritory.Cell(bx,bz))
            &&world.method_8333(actor,new class_238(x-1.65,69.85,z-1.65,x+1.65,72.5,z+1.65),
                e->e!=bird&&e instanceof net.minecraft.class_1309&&e.method_5805()).isEmpty();
    }
    private static synchronized int cooldown(MinecraftServer s){return COOLDOWN.getOrDefault(s,0);}
    private static synchronized void spend(MinecraftServer s,int tick){COOLDOWN.put(s,tick+RushwaterContactWindow.COOLDOWN);}
    /** The missing independently approved supervisor must call each end-world tick and close on teardown. */
    void endWorldTick(class_3218 actualWorld){
        if(actualWorld!=world||closed||ACTIVE.get()!=this||!server.method_18854()||ticking||reading)return;
        ticking=true;
        try{
            int tick=server.method_3780();
            if(!current(tick)){close();return;}
            if(!window.consume(tick,contact(),cooldown(server)))return;
            if(!current(tick)||!contact()||!HuntControlSlots.beginEffect(slot))return;
            try{
                if(!nativeBinding(tick)||!contact())return;
                var source=world.method_48963().method_48812(bird);
                if(!source.method_49708(class_8111.field_42360)||source.method_5526()!=bird||source.method_5529()!=bird)return;
                spend(server,tick); // before external native callbacks, even if protection cancels damage
                actor.method_5643(source,1f);
            }finally{HuntControlSlots.endEffect(slot);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
        finally{ticking=false;}
    }
    @Override public void close(){
        closed=true;
        HuntControlSlots.markClosing(slot);
        ACTIVE.compareAndSet(this,null);
        HuntControlSlots.finishRelease(slot);
    }
}
