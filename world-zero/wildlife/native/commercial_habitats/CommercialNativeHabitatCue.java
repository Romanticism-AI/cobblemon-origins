package origins.commercial.habitats;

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
import net.minecraft.class_2394;
import net.minecraft.class_8111;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;
import origins.population.signed.NewCommercialBoundSpecimen;
import origins.population.signed.HoverCommercialBoundSpecimen;
import origins.hunt.control.HuntControlReturnWindow;

/** Exact private stock cue only; no spawn, combat, damage, movement, capture or reward writer. */
final class CommercialNativeHabitatCue {
    private static final AtomicReference<CommercialNativeHabitatCue> ACTIVE=new AtomicReference<>();
    private static final HuntControlReturnWindow RECOVERY=new HuntControlReturnWindow();
    private static long generation;private static boolean preparing;
    private enum Hooks{NEW,BANK,POISONED}private static Hooks hooks=Hooks.NEW;
    record Lease(UUID deployment,UUID retainedWorld,UUID encounter,Object optIn,class_7822 session,Pokemon original,
            String family,String archive,String region,int realm,int level,long serial,int until){
        boolean same(Lease l){return l!=null&&deployment.equals(l.deployment)&&retainedWorld.equals(l.retainedWorld)
            &&encounter.equals(l.encounter)&&optIn==l.optIn&&session==l.session&&original==l.original&&family.equals(l.family)
            &&archive.equals(l.archive)&&region.equals(l.region)&&realm==l.realm&&level==l.level&&serial==l.serial&&until==l.until;}
    }
    @FunctionalInterface interface PrivateHost{
        /** Independent current retained native specimen and authenticated issued profile; no installed implementation. */
        Lease current(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,int tick);
        default boolean approvedBagon(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int t){return false;}
        default boolean approvedVanillite(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int t){return false;}
        default boolean approvedMachop(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int t){return false;}
    }
    record CueReceipt(String family,String archive,String region,UUID retainedWorld,UUID actor,UUID entity,UUID pokemon,int tick,int particlePackets){
        boolean exact(CommercialHabitat h){return h!=null&&h.family.equals(family)&&h.pins(archive,region)&&tick>=0&&particlePackets==4;}
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final PokemonEntity target;private final class_3244 handler;private final class_2535 transport;private final Field channel;
    private final PrivateHost host;private final Lease lease;private final CommercialHabitat habitat;private final NewCommercialBoundSpecimen bound;private final HoverCommercialBoundSpecimen hoverBound;
    private final HuntControlSlots.Ticket slot;private final UUID account,body,pokemon;
    private final HabitatCueWindow window;
    private boolean checking,writing;private volatile boolean closed;private volatile CueReceipt receipt;
    private double lastX,lastY,lastZ;private boolean sampled;
    private CommercialNativeHabitatCue(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Field f,class_2535 c,
            PrivateHost h,Lease l,HuntControlSlots.Ticket control,CommercialHabitat habitat,NewCommercialBoundSpecimen bound,HoverCommercialBoundSpecimen hoverBound){
        server=s;world=w;actor=a;target=g;channel=f;transport=c;host=h;lease=l;slot=control;this.habitat=habitat;this.bound=bound;this.hoverBound=hoverBound;
        window=new HabitatCueWindow(habitat);handler=a.field_13987;account=a.method_5667();body=g.method_5667();pokemon=l.original().getUuid();
    }
    static synchronized CommercialNativeHabitatCue armBagon(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h){
        return null; // old proof-only entry cannot bypass durable custody
    }
    static synchronized CommercialNativeHabitatCue armVanillite(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h){
        return null; // proof-only path cannot bypass actual B and natural hover
    }
    static synchronized CommercialNativeHabitatCue armMachop(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h){
        return null; // old proof-only entry cannot bypass durable custody
    }
    static synchronized CommercialNativeHabitatCue armBagonBound(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h,NewCommercialBoundSpecimen bound){
        return arm(requested,s,w,a,g,h,CommercialHabitat.BAGON,bound,null);
    }
    static synchronized CommercialNativeHabitatCue armMachopBound(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h,NewCommercialBoundSpecimen bound){
        return arm(requested,s,w,a,g,h,CommercialHabitat.MACHOP,bound,null);
    }
    static synchronized CommercialNativeHabitatCue armVanilliteBound(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h,HoverCommercialBoundSpecimen bound){
        return arm(requested,s,w,a,g,h,CommercialHabitat.VANILLITE,null,bound);
    }
    private static boolean held(CommercialHabitat habitat,NewCommercialBoundSpecimen bound,HoverCommercialBoundSpecimen hover,class_3218 w,PokemonEntity g,Lease l){
        if(habitat.hover)return bound==null&&hover!=null&&hover.matches(l.deployment(),l.retainedWorld(),habitat.family,g.method_5667(),l.original().getUuid(),l.archive(),l.region(),w.method_8510());
        return hover==null&&bound!=null&&bound.matches(l.deployment(),l.retainedWorld(),habitat.family,g.method_5667(),l.original().getUuid(),l.archive(),l.region(),w.method_8510());
    }
    private static boolean approved(CommercialHabitat habitat,PrivateHost h,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Lease l,int t){
        return switch(habitat){
            case BAGON -> h.approvedBagon(s,w,a,g,l,t);
            case VANILLITE -> h.approvedVanillite(s,w,a,g,l,t);
            case MACHOP -> h.approvedMachop(s,w,a,g,l,t);
        };
    }
    private static CommercialNativeHabitatCue arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PrivateHost h,CommercialHabitat habitat,NewCommercialBoundSpecimen bound,HoverCommercialBoundSpecimen hoverBound){
        if(!requested||(habitat.hover?hoverBound==null||bound!=null:bound==null||hoverBound!=null)||s==null||w==null||a==null||g==null||h==null||!s.method_18854()||ACTIVE.get()!=null||preparing||hooks==Hooks.POISONED)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||a.field_13987==null||!original(w,g,habitat)||!terrain(w,habitat)||!bed(g,habitat))return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var c=(class_2535)f.get(a.field_13987);
            if(!securePlayer(s,w,a,a.field_13987,c,a.method_45163()))return null;
            int now=s.method_3780();var l=h.current(s,w,a,g,now);
            if(!valid(l,now,habitat)||!held(habitat,bound,hoverBound,w,g,l)||!approved(habitat,h,s,w,a,g,l,now)||l.serial()<=generation
                ||l.session()!=a.method_45163()||l.original()!=g.getPokemon()
                ||!RECOVERY.available(l.retainedWorld(),g.method_5667(),l.original().getUuid(),w.method_8510()))return null;
            var control=HuntControlSlots.reserve(HuntControlSlots.Kind.COMMERCIAL_HABITAT_CUE,new HuntControlSlots.Scope(
                s,w,a,a.field_13987,l.session(),g,l.original(),l.deployment(),a.method_5667(),g.method_5667(),l.original().getUuid()));
            if(control==null)return null;
            var self=new CommercialNativeHabitatCue(s,w,a,g,f,c,h,l,control,habitat,bound,hoverBound);boolean committed=false;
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
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e,source,amount)->{var a=ACTIVE.get();if(a!=null&&(e==a.actor||e==a.target))a.close();return true;});
        ServerLivingEntityEvents.AFTER_DEATH.register((e,source)->{var a=ACTIVE.get();if(a!=null&&(e==a.actor||e==a.target))a.close();});
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{var a=ACTIVE.get();if(a!=null&&w==a.world&&(e==a.actor||e==a.target))a.close();});
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{var a=ACTIVE.get();if(a!=null&&a.handler==h&&a.server==s)a.close();});
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{var a=ACTIVE.get();if(a!=null&&a.server==s)a.close();});
    }
    void close(){closed=true;HuntControlSlots.markClosing(slot);ACTIVE.compareAndSet(this,null);HuntControlSlots.finishRelease(slot);}
    CueReceipt receipt(){return receipt;}
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    private static boolean valid(Lease l,int t,CommercialHabitat h){return l!=null&&id(l.deployment())&&id(l.retainedWorld())&&id(l.encounter())&&l.optIn()!=null
        &&l.session()!=null&&l.original()!=null&&h.family.equals(l.family())&&h.pins(l.archive(),l.region())&&h.playerLevel(l.realm(),l.level())
        &&l.serial()>0&&t>=0&&l.until()>t&&l.until()-(long)t<=240;}
    private boolean nativeBinding(int t)throws ReflectiveOperationException{
        return !closed&&HuntControlSlots.current(slot)&&server.method_3780()==t&&runtime(server,world)
            &&channel.get(handler)==transport&&securePlayer(server,world,actor,handler,transport,lease.session())
            &&account.equals(actor.method_5667())&&original(world,target,habitat)&&lease.original()==target.getPokemon()
            &&body.equals(target.method_5667())&&pokemon.equals(target.getPokemon().getUuid())&&valid(lease,t,habitat)&&held(habitat,bound,hoverBound,world,target,lease)&&terrain(world,habitat)&&bed(target,habitat);
    }
    private boolean current(int t)throws ReflectiveOperationException{
        if(closed||checking)return false;checking=true;
        try{return nativeBinding(t)&&lease.same(host.current(server,world,actor,target,t))&&approved(habitat,host,server,world,actor,target,lease,t)&&nativeBinding(t);}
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
    private static boolean original(class_3218 w,PokemonEntity l,CommercialHabitat h){
        var p=l.getPokemon();
        return l.method_37908()==w&&w.method_14190(l.method_5667())==l&&!l.method_31481()&&l.method_5805()
            &&l.getBattleId()==null&&!l.isBattling()&&!l.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==h.level
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()&&p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&("cobblemon:"+h.species).equals(p.getSpecies().getResourceIdentifier().toString());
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
    private static boolean terrain(class_3218 w,CommercialHabitat h){
        for(var q:h.treads)if(!tread(w,q.x(),q.y(),q.z(),q.floor()))return false;
        for(var q:h.rays)if(!w.method_8398().method_12123(q.x()>>4,q.z()>>4)||!w.method_8320(new class_2338(q.x(),q.y(),q.z())).method_26215())return false;
        return true;
    }
    private static boolean bed(PokemonEntity g,CommercialHabitat h){
        var b=g.method_5829();var p=h.bed;
        return (!h.hover||g.canFly()&&!g.canWalk()&&g.isFlying())&&h.bedPose(g.method_23317(),g.method_23318(),g.method_23321(),g.method_24828())
            &&Double.isFinite(b.field_1323+b.field_1320+b.field_1321+b.field_1324+b.field_1322+b.field_1325)
            &&b.field_1320>b.field_1323&&b.field_1324>b.field_1321&&b.field_1325>b.field_1322
            &&b.field_1320-b.field_1323<=h.width+.021&&b.field_1324-b.field_1321<=h.width+.021&&b.field_1325-b.field_1322<=h.height+.021
            &&b.field_1323>=p.x()-1&&b.field_1320<=p.x()+2&&b.field_1321>=p.z()-1&&b.field_1324<=p.z()+2
            &&b.field_1322>=p.y()-.12&&b.field_1325<=p.y()+2.1;
    }
    private HabitatCueWindow.Zone zone(){
        if(!actor.method_24828())return HabitatCueWindow.Zone.ELSEWHERE;
        double x=actor.method_23317(),y=actor.method_23318(),z=actor.method_23321();
        return CommercialHabitat.feet(habitat.cue,x,y,z)?HabitatCueWindow.Zone.CUE
            :CommercialHabitat.feet(habitat.exit,x,y,z)?HabitatCueWindow.Zone.EXIT
            :habitat.transit(x,y,z)?HabitatCueWindow.Zone.TRANSIT:HabitatCueWindow.Zone.ELSEWHERE;
    }
    private boolean safe(){
        if(!bed(target,habitat)||target.method_5968()!=null||!actor.method_6057(target)||!target.method_6057(actor)
            ||!PlayerLookup.tracking(target).stream().anyMatch(p->p==actor))return false;
        for(var p:world.method_18456())if(p!=actor&&p.method_5805()&&Math.abs(p.method_23318()-habitat.bed.y())<4
            &&Math.hypot(p.method_23317()-habitat.bed.x()-.5,p.method_23321()-habitat.bed.z()-.5)<9)return false;
        var nav=target.getNavigation();return nav.method_6357()&&nav.method_6345()==null&&nav.method_6355()==null;
    }
    private int cue(){
        var key=class_2960.method_60655("minecraft",habitat.particle);
        var kind=class_7923.field_41180.method_10223(key);
        if(!(kind instanceof class_2394 particle)||!key.equals(class_7923.field_41180.method_10221(kind)))return 0;
        handler.method_14364(new class_2767(class_6880.method_40223(class_3414.method_47908(
            class_2960.method_60655("cobblemon","pokemon."+habitat.species+".cry"))),class_3419.field_15254,
            target.method_23317(),target.method_23318()+.6,target.method_23321(),.55f,1f,0L));
        int n=0;
        for(int i=0;i<4;i++)if(world.method_14166(actor,particle,false,target.method_23317()-.3+i*.2,
                target.method_23318()+.65,target.method_23321(),1,0,0,0,0))n++;
        return n;
    }
    private void tick(){
        if(closed||checking||writing)return;
        try{
            int now=server.method_3780();if(!current(now)){close();return;}
            double x=actor.method_23317(),y=actor.method_23318(),z=actor.method_23321();
            boolean still=!sampled||Math.abs(y-lastY)<=.035&&Math.hypot(x-lastX,z-lastZ)<=.035;
            lastX=x;lastY=y;lastZ=z;sampled=true;
            var action=window.sample(now,zone(),actor.method_5715(),actor.method_5624(),still,safe());
            if(action==HabitatCueWindow.Decision.END){close();return;}
            if(action==HabitatCueWindow.Decision.WAIT)return;
            if(!current(now)||!safe()||zone()!=HabitatCueWindow.Zone.CUE||!HuntControlSlots.beginEffect(slot)){close();return;}
            writing=true;
            try{
                if(!nativeBinding(now)||!safe()||zone()!=HabitatCueWindow.Zone.CUE
                    ||!window.consume(now)||!RECOVERY.reserve(lease.retainedWorld(),body,pokemon,world.method_8510(),120)){close();return;}
                int n=cue();
                receipt=new CueReceipt(habitat.family,lease.archive(),lease.region(),lease.retainedWorld(),account,body,pokemon,now,n);
                close();
            }finally{writing=false;HuntControlSlots.endEffect(slot);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
}
