package origins.hangingwater.hoothoot;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.entity.PoseType;
import com.cobblemon.mod.common.api.pokemon.status.Statuses;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2767;
import net.minecraft.class_2960;
import net.minecraft.class_3414;
import net.minecraft.class_3419;
import net.minecraft.class_6880;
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
import origins.population.signed.HoothootBoundSpecimen;

/** Unregistered private positional sound under the exact Hangingwater original rock ledge. */
final class HangingwaterNativeHoothootCall {
    private static final AtomicReference<HangingwaterNativeHoothootCall> ACTIVE=new AtomicReference<>();
    private static long lastGeneration;
    private enum Hooks { NEW, INSTALLED, POISONED }
    private static Hooks managedHooks=Hooks.NEW;
    static final String COMMERCIAL_ARCHIVE="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    static final String CURRENT_ARCHIVE="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    static final String COMPOSED_ARCHIVE="860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06";
    static final String COMPOSED_REGION="70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9";
    private static boolean preparing;
    static final String ARCHIVE="7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95";
    static final String REGION="c08a400948fe4c7d681d692874602c341bd351bedbc6a23d1487758de5979469";
    record Seat(UUID deployment,UUID retainedWorld,UUID encounter,Object approval,class_7822 signed,Pokemon exactPokemon,
                String archive,String region,long generation,int until,int realm,int playerLevel) {
        boolean same(Seat b){
            return b!=null&&deployment!=null&&deployment.equals(b.deployment)&&approval==b.approval
                &&retainedWorld.equals(b.retainedWorld)&&encounter.equals(b.encounter)&&signed==b.signed
                &&exactPokemon==b.exactPokemon&&archive.equals(b.archive)&&region.equals(b.region)
                &&generation==b.generation&&until==b.until&&realm==b.realm&&playerLevel==b.playerLevel;
        }
    }
    @FunctionalInterface interface PrivateHost {
        /** Independently reviewed exact current native Hangingwater instance, original F013 managed
         * encounter and issued current Articuno participant, explicitly opted in. No I/O; no tag derives authority. */
        Seat current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,int tick);
        default boolean approvedCommercialHoothoot(MinecraftServer server,class_3218 world,class_3222 actor,
                PokemonEntity specimen,Seat exact,HoothootBoundSpecimen retained,int tick){return false;}
        default boolean approvedCurrentHoothoot(MinecraftServer server,class_3218 world,class_3222 actor,
                PokemonEntity specimen,Seat exact,HoothootBoundSpecimen retained,int tick){return false;}
        default boolean approvedComposedHoothoot(MinecraftServer server,class_3218 world,class_3222 actor,
                PokemonEntity specimen,Seat exact,HoothootBoundSpecimen retained,int tick){return false;}
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 player;
    private final class_3244 handler;
    private final class_2535 channel;
    private final PokemonEntity target;
    private final Field playChannel;
    private final PrivateHost host;
    private final Seat entered;
    private final HoothootReceiverWindow state=new HoothootReceiverWindow();
    private boolean checking;
    private int lastTick=-1;
    private final HoothootBoundSpecimen retained;
    private HuntControlSlots.Ticket control;
    private final UUID actorId,entityId,pokemonId;

    private HangingwaterNativeHoothootCall(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity p,Field f,
                    class_2535 c,PrivateHost h,Seat bound,HoothootBoundSpecimen retained){
        server=s;world=w;player=a;target=p;playChannel=f;channel=c;handler=a.field_13987;host=h;entered=bound;this.retained=retained;
        actorId=a.method_5667();entityId=p.method_5667();pokemonId=p.getPokemon().getUuid();
    }

    /** Explicit private supervisor boundary, no initializer or auto JOIN. One armed observation. */
    static synchronized HangingwaterNativeHoothootCall arm(boolean requested,MinecraftServer s,class_3218 w,
                    class_3222 actor,PokemonEntity p,PrivateHost host){
        return arm(requested,s,w,actor,p,host,null);
    }
    static synchronized HangingwaterNativeHoothootCall armManaged(boolean requested,MinecraftServer s,class_3218 w,
                    class_3222 actor,PokemonEntity p,PrivateHost host,HoothootBoundSpecimen retained){
        if(retained==null||retained.currentMap()||retained.commercialMap()||managedHooks==Hooks.POISONED)return null;
        return arm(requested,s,w,actor,p,host,retained);
    }
    static synchronized HangingwaterNativeHoothootCall armManagedCurrent(boolean requested,MinecraftServer s,class_3218 w,
                    class_3222 actor,PokemonEntity p,PrivateHost host,HoothootBoundSpecimen retained){
        if(retained==null||!retained.currentMap()||retained.commercialMap()||managedHooks==Hooks.POISONED)return null;
        return arm(requested,s,w,actor,p,host,retained);
    }
    static synchronized HangingwaterNativeHoothootCall armManagedCommercial(boolean requested,MinecraftServer s,class_3218 w,
                    class_3222 actor,PokemonEntity p,PrivateHost host,HoothootBoundSpecimen retained){
        if(retained==null||!retained.commercialMap()||managedHooks==Hooks.POISONED)return null;
        return arm(requested,s,w,actor,p,host,retained);
    }
    private static HangingwaterNativeHoothootCall arm(boolean requested,MinecraftServer s,class_3218 w,
                    class_3222 actor,PokemonEntity p,PrivateHost host,HoothootBoundSpecimen retained){
        if(!requested||s==null||w==null||actor==null||p==null||host==null||!s.method_18854()
            ||ACTIVE.get()!=null||preparing)return null;
        preparing=true;
        try{
            if(!privateWorld(s,w)||!pins())return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            var handler=actor.field_13987;
            if(f.getType()!=class_2535.class||!f.trySetAccessible()||handler==null)return null;
            var channel=(class_2535)f.get(handler);
            var signed=actor.method_45163();
            if(!validTransport(s,w,actor,handler,channel,signed)||!original(w,p))return null;
            var lease=host.current(s,w,actor,p,s.method_3780());
            if(!validSeat(lease,signed,p,w,s.method_3780(),retained!=null,retained!=null&&retained.currentMap(),retained!=null&&retained.commercialMap())||lease.generation()<=lastGeneration
                ||retained!=null&&!managedApproved(host,s,w,actor,p,lease,retained,s.method_3780()))return null;
            var a=new HangingwaterNativeHoothootCall(s,w,actor,p,f,channel,host,lease,retained);
            if(!a.exact())return null;
            a.control=HuntControlSlots.reserve(HuntControlSlots.Kind.RECEIVER_HOOT,
                new HuntControlSlots.Scope(s,w,actor,handler,signed,p,lease.exactPokemon(),lease.deployment(),
                    actor.method_5667(),p.method_5667(),lease.exactPokemon().getUuid()));
            if(a.control==null)return null;
            boolean committed=false;
            try{
                if(retained!=null&&managedHooks==Hooks.NEW){
                    managedHooks=Hooks.POISONED;HoothootManagedLifecycle.register();managedHooks=Hooks.INSTALLED;
                }
                lastGeneration=lease.generation();
                committed=a.exact()&&HuntControlSlots.current(a.control)&&ACTIVE.compareAndSet(null,a);
                return committed?a:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(a.control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    void close(){
        HuntControlSlots.markClosing(control);
        ACTIVE.compareAndSet(this,null);
        HuntControlSlots.finishRelease(control);
    }
    private static boolean validSeat(Seat x,class_7822 signed,PokemonEntity p,class_3218 w,int tick,boolean managed,boolean currentMap,boolean commercialMap){
        return x!=null&&x.approval()!=null&&x.generation()>0&&x.signed()==signed
            &&x.exactPokemon()==p.getPokemon()&&real(x.deployment())&&real(x.retainedWorld())
            &&real(x.encounter())&&mapPins(managed,currentMap,commercialMap,x.archive(),x.region())
            &&x.realm()==1&&x.playerLevel()>=4&&x.playerLevel()<=10&&w.method_8510()>=0&&tick>=0&&x.until()>tick
            &&x.until()-(long)tick<=240;
    }
    static boolean mapPins(boolean managed,String archive,String region){
        return mapPins(managed,false,archive,region);
    }
    static boolean mapPins(boolean managed,boolean currentMap,String archive,String region){
        return mapPins(managed,currentMap,false,archive,region);
    }
    static boolean mapPins(boolean managed,boolean currentMap,boolean commercialMap,String archive,String region){
        if(commercialMap)return managed&&!currentMap&&COMMERCIAL_ARCHIVE.equals(archive)&&"5d2fa29c0a167d52b5617491651d0a53cb4dd46735222b2d695fbd4c95192e2c".equals(region);
        if(currentMap)return managed&&CURRENT_ARCHIVE.equals(archive)&&COMPOSED_REGION.equals(region);
        return managed?COMPOSED_ARCHIVE.equals(archive)&&COMPOSED_REGION.equals(region):ARCHIVE.equals(archive)&&REGION.equals(region);
    }
    private static boolean managedApproved(PrivateHost host,MinecraftServer s,class_3218 w,class_3222 a,
            PokemonEntity e,Seat exact,HoothootBoundSpecimen held,int tick){
        if(held==null||exact==null||e.getPokemon()!=exact.exactPokemon())return false;
        long saved=w.method_8510();
        return held.matches(exact.deployment(),exact.retainedWorld(),e.method_5667(),exact.exactPokemon().getUuid(),
                exact.archive(),exact.region(),saved)
            &&(held.commercialMap()?host.approvedCommercialHoothoot(s,w,a,e,exact,held,tick):held.currentMap()?host.approvedCurrentHoothoot(s,w,a,e,exact,held,tick):host.approvedComposedHoothoot(s,w,a,e,exact,held,tick))&&w.method_8510()==saved&&s.method_3780()==tick
            &&held.matches(exact.deployment(),exact.retainedWorld(),e.method_5667(),exact.exactPokemon().getUuid(),
                exact.archive(),exact.region(),saved);
    }
    static void managedTick(class_3218 w){var a=ACTIVE.get();
        if(a!=null&&a.retained!=null&&a.world==w&&a.server.method_18854())a.tick();}
    static void managedDisconnect(class_3244 h,MinecraftServer s){var a=ACTIVE.get();
        if(a!=null&&a.retained!=null&&a.server==s&&a.handler==h)a.close();}
    static void managedUnload(net.minecraft.class_1297 e,class_3218 w){var a=ACTIVE.get();
        if(a!=null&&a.retained!=null&&a.world==w&&(e==a.player||e==a.target))a.close();}
    static void managedDeath(net.minecraft.class_1309 e){var a=ACTIVE.get();
        if(a!=null&&a.retained!=null&&(e==a.player||e==a.target))a.close();}
    static void managedStop(MinecraftServer s){var a=ACTIVE.get();
        if(a!=null&&a.retained!=null&&a.server==s)a.close();}
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private static boolean privateWorld(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        return cfg.field_16813&&cfg.field_39018&&cfg.field_16805&&!cfg.field_16818&&!cfg.field_16819&&!cfg.field_16806
            &&!cfg.field_44985&&"127.0.0.1".equals(cfg.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(cfg.field_16820)&&s.method_3760().method_14614();
    }
    private static boolean validTransport(MinecraftServer s,class_3218 w,class_3222 a,class_3244 h,class_2535 c,class_7822 signed){
        if(h==null||c==null||signed==null||signed.method_51466()||!real(signed.comp_1085())||a.field_13987!=h
            ||h.method_32311()!=a||a.method_45163()!=signed||a.method_37908()!=w||a.method_31481()||!a.method_5805()
            ||a.field_13974.method_14257()!=class_1934.field_9216||!c.method_10758()
            ||!c.method_10771()||c.method_10756())return false;
        var profile=a.method_7334();
        var mgr=s.method_3760();
        var peer=c.method_10755();
        return profile!=null&&a.method_5667().equals(profile.getId())&&mgr.method_14602(a.method_5667())==a
            &&mgr.method_14587(profile)&&!mgr.method_14569(profile)
            &&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
    }
    private static boolean original(class_3218 w,PokemonEntity target){
        var p=target.getPokemon();
        if(p==null||target.method_37908()!=w||w.method_14190(target.method_5667())!=target
            ||target.method_31481()||!target.method_5805()||target.getBattleId()!=null||target.isBattling()
            ||target.isBattleClone()||p.isBattleClone()||p.getOwnerUUID()!=null||p.getOriginalTrainer()!=null
            ||p.getOriginalTrainerType()!=OriginalTrainerType.NONE||p.getStoreCoordinates().get()!=null
            ||p.getCurrentHealth()<1||!p.isUncatchable()||p.getLevel()!=4
            ||p.getSpecies()==null||p.getForm()!=p.getSpecies().getStandardForm())return false;
        return p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:hoothoot".equals(p.getSpecies().getResourceIdentifier().toString())&&nativeBedPose(target);
    }
    private boolean exact(){
        if(checking||(control!=null&&!HuntControlSlots.current(control)))return false;
        checking=true;
        try{
            int tick=server.method_3780();
            if(!privateWorld(server,world)||playChannel.get(handler)!=channel||!exactLoadedBed(world)||retained!=null&&(!world.method_8398().method_12123(-1672>>4,-1628>>4)
                    ||!match(world,-1672,101,-1628,"minecraft:andesite"))
                ||!validTransport(server,world,player,handler,channel,entered.signed())||!original(world,target))return false;
            var now=host.current(server,world,player,target,tick);
            return entered.same(now)&&validSeat(now,entered.signed(),target,world,tick,retained!=null,retained!=null&&retained.currentMap(),retained!=null&&retained.commercialMap())
                &&(retained==null||managedApproved(host,server,world,player,target,now,retained,tick))&&server.method_3780()==tick
                &&player.field_13987==handler&&playChannel.get(handler)==channel&&actorId.equals(player.method_5667())
                &&entityId.equals(target.method_5667())&&pokemonId.equals(target.getPokemon().getUuid())
                &&original(world,target)&&validTransport(server,world,player,handler,channel,entered.signed());
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return false;}
        finally{checking=false;}
    }
    private static boolean pins(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String ver){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->ver.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean nativeBedPose(PokemonEntity p){
        var nav=p.getNavigation();
        if(!p.method_24828()||p.method_5968()!=null||nav.method_6345()!=null||!nav.method_6357())return false;
        var b=p.method_5829();
        return HoothootReceiverWindow.body(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);
    }
    private static boolean exactLoadedBed(class_3218 w){
        return dry(w,-1675,102,-1635,"minecraft:andesite")
            &&dry(w,-1669,100,-1624,"minecraft:andesite")&&dry(w,-1669,100,-1625,"minecraft:andesite")
            &&dry(w,-1670,100,-1625,"minecraft:andesite")&&dry(w,-1670,100,-1626,"minecraft:andesite")
            &&w.method_8398().method_12123(-1671>>4,-1629>>4)
            &&match(w,-1675,105,-1635,"minecraft:calcite")&&match(w,-1671,101,-1629,"minecraft:andesite");
    }
    private static boolean dry(class_3218 w,int x,int y,int z,String material){
        if(!w.method_8398().method_12123(x>>4,z>>4))return false;
        if(!match(w,x,y-1,z,material))return false;
        for(int h=y;h<y+3;h++)if(!w.method_8320(new class_2338(x,h,z)).method_26215())return false;
        return true;
    }
    private static boolean match(class_3218 w,int x,int y,int z,String block){
        var actual=w.method_8320(new class_2338(x,y,z)).method_26204();
        return block.equals(class_7923.field_41175.method_10221(actual).toString());
    }
    private HoothootReceiverWindow.Frame frame(int tick){
        double x=player.method_23317(),z=player.method_23321();
        int tread=HoothootReceiverWindow.tread(x,player.method_23318(),z);
        var status=target.getPokemon().getStatus();
        double eye=target.method_23320();
        boolean awake=eye>=102.55&&eye<=102.70&&target.getCurrentPoseType()==PoseType.STAND
            &&(status==null||status.getStatus()!=Statuses.SLEEP);
        return new HoothootReceiverWindow.Frame(tick,world.method_8532(),tread,tread>=0,
            player.method_24828()&&!player.method_5624()&&!player.method_5715(),awake,
            PlayerLookup.tracking(target).stream().anyMatch(p->p==player),
            player.method_6057(target),x,z);
    }

    /** Only the independently authorized host can drive this; off-thread reads never mutate the candidate. */
    void tick(){
        if(!server.method_18854())return;
        try{
            if(!exact()){if(!checking)close();return;}
            int now=server.method_3780();
            if(now==lastTick)return;
            if(now<lastTick){close();return;}
            lastTick=now;
            var observed=frame(now);
            var cue=state.sample(observed);
            if(cue==HoothootReceiverWindow.Cue.RETIRE){close();return;}
            if(cue!=HoothootReceiverWindow.Cue.HOOT)return;
            if(ACTIVE.get()!=this||!exact()||server.method_3780()!=now||!observed.equals(frame(now))
                ||ACTIVE.get()!=this||!HuntControlSlots.beginEffect(control)){close();return;}
            try{
                if(ACTIVE.get()==this&&HuntControlSlots.current(control))
                    handler.method_14364(new class_2767(class_6880.method_40223(
                        class_3414.method_47908(class_2960.method_60655("cobblemon","pokemon.hoothoot.ambient"))),
                        class_3419.field_15254,target.method_23317(),target.method_23318()+.55,
                        target.method_23321(),.55f,1f,0xF013L));
            }finally{HuntControlSlots.endEffect(control);close();}
        }catch(RuntimeException|LinkageError unavailable){close();}
    }
}
