package origins.snowcap.snom;

import com.cobblemon.mod.common.CobblemonActivities;
import com.cobblemon.mod.common.CobblemonMemories;
import com.cobblemon.mod.common.api.pokemon.status.Statuses;
import com.cobblemon.mod.common.entity.PoseType;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.entity.pokemon.ai.tasks.WakeUpTask;
import com.cobblemon.mod.common.pokemon.status.PersistentStatusContainer;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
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

/** One explicitly enrolled Snowcap Terrace F023 wild Snom; optional native interruption of a real idle rest. */
final class SnowcapNativeSnomRest {
    private static final AtomicReference<SnowcapNativeSnomRest> ACTIVE=new AtomicReference<>();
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
    @FunctionalInterface interface PrivateEncounter {
        /** Independently reviewed native deployment, explicit current territorial opt-in and exact
         * spawned F023 encounter/instance. No tag, score, packet, proximity or spawn selector is proof.
         * Must refuse other active behavior control at the exact reviewed Snowcap shelterler assignments on this specimen; memory-only. */
        Lease current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,int tick);
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 actor;
    private final class_3244 handler;
    private final class_2535 transport;
    private final PokemonEntity snom;
    private final Field channel;
    private final PrivateEncounter authority;
    private final Lease lease;
    private final SnowcapRestResponse state=new SnowcapRestResponse();
    private volatile boolean retireRequested;
    private HuntControlSlots.Ticket control;
    private boolean checking;

    private SnowcapNativeSnomRest(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity b,Field f,
                    class_2535 c,PrivateEncounter h,Lease l){
        server=s;world=w;actor=a;handler=a.field_13987;transport=c;snom=b;channel=f;authority=h;lease=l;
    }
    static synchronized SnowcapNativeSnomRest arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,
                    PokemonEntity b,PrivateEncounter h){
        if(!requested||s==null||w==null||a==null||b==null||h==null||!s.method_18854()||ACTIVE.get()!=null
            ||installed==Installed.POISONED||preparing)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||!exactSnowBed(w)||a.field_13987==null||!original(w,b))return null;
            var field=class_8609.class.getDeclaredField("field_45013");
            if(field.getType()!=class_2535.class||!field.trySetAccessible())return null;
            var socket=(class_2535)field.get(a.field_13987);
            int tick=s.method_3780();
            if(!securePlayer(s,w,a,a.field_13987,socket,a.method_45163()))return null;
            var lease=h.current(s,w,a,b,tick);
            if(!valid(lease,tick)||lease.generation()<=generation)return null;
            var own=new SnowcapNativeSnomRest(s,w,a,b,field,socket,h,lease);
            if(!own.current(tick))return null;
            own.control=HuntControlSlots.reserve(HuntControlSlots.Kind.SNOWCAP_REST,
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
        ServerTickEvents.END_SERVER_TICK.register(s->{
            var self=ACTIVE.get();if(self!=null&&self.server==s&&s.method_18854())self.tick();
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var self=ACTIVE.get();if(self!=null&&self.server==s&&self.handler==h)self.close();
        });
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var self=ACTIVE.get();if(self!=null&&self.world==w&&(self.snom==e||self.actor==e))self.close();
        });
        ServerLivingEntityEvents.AFTER_DEATH.register((e,d)->{
            var self=ACTIVE.get();if(self!=null&&(self.snom==e||self.actor==e))self.close();
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{
            var self=ACTIVE.get();if(self!=null&&self.server==s)self.close();
        });
    }
    void close(){
        // Terminal callbacks have no world writes, regardless of calling thread.
        retireRequested=true;
        HuntControlSlots.markClosing(control);
        if(ACTIVE.compareAndSet(this,null))HuntControlSlots.finishRelease(control);
    }
    private static boolean valid(Lease l,int tick){
        return l!=null&&id(l.deployment())&&id(l.encounter())&&l.optIn()!=null&&l.session()!=null&&l.nativeSpecimen()!=null
            &&l.generation()>0&&tick>=0&&l.expires()>tick&&l.expires()-(long)tick<=240;
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private boolean current(int tick){
        if(checking||retireRequested||(control!=null&&!HuntControlSlots.current(control)))return false;
        checking=true;
        try{
            if(!runtime(server,world)||channel.get(handler)!=transport||!securePlayer(server,world,actor,handler,transport,lease.session())
                ||!original(world,snom)||snom.getPokemon()!=lease.nativeSpecimen()||!valid(lease,tick))return false;
            var audit=authority.current(server,world,actor,snom,tick);
            return lease.same(audit)&&server.method_3780()==tick&&!retireRequested;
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
    private static boolean original(class_3218 w,PokemonEntity snom){
        var p=snom.getPokemon();
        return snom.method_37908()==w&&w.method_14190(snom.method_5667())==snom&&!snom.method_31481()&&snom.method_5805()
            &&snom.getBattleId()==null&&!snom.isBattling()&&!snom.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getStoreCoordinates().get()==null&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==5
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()
            &&"cobblemon:snom".equals(p.getSpecies().getResourceIdentifier().toString());
    }
    private static boolean versions(){
        return mod("minecraft","1.21.1")&&mod("fabricloader","0.20.1")
            &&mod("fabric-api","0.116.19+1.21.1")&&mod("cobblemon","1.8.4+1.21.1");
    }
    private static boolean mod(String id,String pinned){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->pinned.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private record Tread(int x,int y,int z){}
    private static final List<Tread> NEAR=List.of(new Tread(-1842,144,-1880),new Tread(-1843,143,-1880),
        new Tread(-1844,143,-1880),new Tread(-1845,142,-1880),new Tread(-1846,142,-1880),
        new Tread(-1847,142,-1880),new Tread(-1847,142,-1881),
        new Tread(-1848,142,-1881),new Tread(-1846,142,-1881),
        new Tread(-1848,142,-1882),new Tread(-1846,142,-1882));
    private static boolean exactSnowBed(class_3218 w){
        for(int x=-1848;x<=-1846;x++)for(int z=-1883;z<=-1881;z++)
            if(!snow(w,new Tread(x,142,z)))return false;
        return true;
    }
    private static boolean snow(class_3218 w,Tread p){
        if(!w.method_8398().method_12123(p.x()>>4,p.z()>>4))return false;
        var floor=w.method_8320(new class_2338(p.x(),p.y()-1,p.z())).method_26204();
        if(!"minecraft:snow_block".equals(class_7923.field_41175.method_10221(floor).toString()))return false;
        for(int y=p.y();y<p.y()+3;y++)if(!w.method_8320(new class_2338(p.x(),y,p.z())).method_26215())return false;
        return true;
    }
    private PersistentStatusContainer idleSleep(){
        var p=snom.getPokemon();
        if(p!=lease.nativeSpecimen()||p.getStoreCoordinates().get()!=null||snom.getBattleId()!=null||snom.isBattling()
            ||snom.getCurrentPoseType()!=PoseType.SLEEP||snom.method_5968()!=null||!snom.method_24828())return null;
        double x=snom.method_23317(),y=snom.method_23318(),z=snom.method_23321();
        if(x < -1847||x>=-1846||Math.abs(y-142)>.14||z < -1882||z>=-1881)return null;
        var brain=snom.method_18868();
        var status=p.getStatus();
        return status!=null&&status.getStatus()==Statuses.SLEEP
            &&brain.method_18906(CobblemonActivities.POKEMON_SLEEPING_ACTIVITY)
            &&Boolean.TRUE.equals(brain.method_18904(CobblemonMemories.POKEMON_SLEEPING).orElse(false))
            ?status:null;
    }
    private void tick(){
        if(!server.method_18854()||checking)return;
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            var sleep=idleSleep();
            double x=actor.method_23317(),y=actor.method_23318(),z=actor.method_23321();
            var step=new Tread((int)Math.floor(x),(int)Math.floor(y+.05),(int)Math.floor(z));
            boolean onRoute=Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)
                &&Math.abs(y-step.y())<=.15&&NEAR.contains(step)&&snow(world,step);
            if(!state.observe(new SnowcapRestResponse.Sample(now,sleep,sleep!=null&&actor.method_6057(snom),
                actor.method_24828(),onRoute,actor.method_5624(),actor.method_5715(),x,z,snom.method_23317(),snom.method_23321())))return;
            if(ACTIVE.get()!=this||retireRequested||!current(now)||idleSleep()!=sleep||!exactSnowBed(world)
                ||!actor.method_24828()||!actor.method_5624()||actor.method_5715()||!actor.method_6057(snom)
                ||x!=actor.method_23317()||y!=actor.method_23318()||z!=actor.method_23321()||!snow(world,step))return;
            // Use the pinned native idle task instead of mutating status, pose, memory or activity
            // ourselves. The helper attempts only an existing wild noncombat natural-rest episode.
            if(!HuntControlSlots.beginEffect(control))return;
            try{
                if(ACTIVE.get()==this&&HuntControlSlots.current(control)&&!retireRequested)
                    WakeUpTask.INSTANCE.create().method_18922(world,snom,world.method_8510());
            }finally{HuntControlSlots.endEffect(control);}
        }catch(RuntimeException|LinkageError unavailable){close();}
    }
}
