package origins.backswale.psyduck;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.net.messages.client.animation.PlayPosableAnimationPacket;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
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

/** One optional stock spatial animation packet, private to an authorized quiet Zapdos observer. */
final class BackswaleNativePsyduckCry {
    private static final AtomicReference<BackswaleNativePsyduckCry> ACTIVE=new AtomicReference<>();
    private enum Registration { NEW, INSTALLED, POISONED }
    private static Registration registration=Registration.NEW;
    private static long lastGeneration;
    private static boolean preparing;
    static final String ARCHIVE="85a317f46d36be5f0c59758fdcd92b354bc0899adeb4f24b170bb878d3a173e2";
    static final String REGION="1720f2ee1037248a58862fe2beb3f8ce3a7768ff23bb58d8d381942d9dafe8b6";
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
        /** Real independent map/instance review, an already approved original private F005 managed
         * encounter and current issued Zapdos participant with explicit opt-in. This source creates
         * none of those; an ordinary nearby Psyduck, local tags or archived geometry do not qualify. */
        Seat current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,int tick);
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
    private final PsyduckQuietWatch state=new PsyduckQuietWatch();
    private boolean checking;
    private HuntControlSlots.Ticket control;
    private final UUID actorId,entityId,pokemonId;

    private BackswaleNativePsyduckCry(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity p,Field f,
                    class_2535 c,PrivateHost h,Seat bound){
        server=s;world=w;player=a;target=p;playChannel=f;channel=c;handler=a.field_13987;host=h;entered=bound;
        actorId=a.method_5667();entityId=p.method_5667();pokemonId=p.getPokemon().getUuid();
    }

    /** Explicit private supervisor boundary, no initializer or auto JOIN. One armed observation. */
    static synchronized BackswaleNativePsyduckCry arm(boolean requested,MinecraftServer s,class_3218 w,
                    class_3222 actor,PokemonEntity p,PrivateHost host){
        if(!requested||s==null||w==null||actor==null||p==null||host==null||!s.method_18854()
            ||ACTIVE.get()!=null||preparing||registration==Registration.POISONED)return null;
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
            if(!validSeat(lease,signed,p,w,s.method_3780())||lease.generation()<=lastGeneration)return null;
            var a=new BackswaleNativePsyduckCry(s,w,actor,p,f,channel,host,lease);
            if(!a.exact())return null;
            a.control=HuntControlSlots.reserve(HuntControlSlots.Kind.BACKSWALE_CRY,
                new HuntControlSlots.Scope(s,w,actor,handler,signed,p,lease.exactPokemon(),lease.deployment(),
                    actor.method_5667(),p.method_5667(),lease.exactPokemon().getUuid()));
            if(a.control==null)return null;
            boolean committed=false;
            try{
                lastGeneration=lease.generation();
                if(registration==Registration.NEW){
                    registration=Registration.POISONED;
                    register();
                    registration=Registration.INSTALLED;
                }
                committed=a.exact()&&HuntControlSlots.current(a.control)&&ACTIVE.compareAndSet(null,a);
                return committed?a:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(a.control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    private static void register(){
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var a=ACTIVE.get();if(a!=null&&a.world==w&&(a.target==e||a.player==e))a.retire();
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var a=ACTIVE.get();if(a!=null&&a.server==s&&a.handler==h)a.retire();
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{
            var a=ACTIVE.get();if(a!=null&&a.server==s)a.retire();
        });
        ServerTickEvents.END_SERVER_TICK.register(s->{
            var a=ACTIVE.get();if(a!=null&&a.server==s&&s.method_18854())a.tick();
        });
    }
    void retire(){
        HuntControlSlots.markClosing(control);
        if(ACTIVE.compareAndSet(this,null))HuntControlSlots.finishRelease(control);
    }
    private static boolean validSeat(Seat x,class_7822 signed,PokemonEntity p,class_3218 w,int tick){
        return x!=null&&x.approval()!=null&&x.generation()>0&&x.signed()==signed
            &&x.exactPokemon()==p.getPokemon()&&real(x.deployment())&&real(x.retainedWorld())
            &&real(x.encounter())&&ARCHIVE.equals(x.archive())&&REGION.equals(x.region())
            &&x.realm()==2&&x.playerLevel()>=3&&x.playerLevel()<=10&&w.method_8510()>=0&&tick>=0&&x.until()>tick
            &&x.until()-(long)tick<=240;
    }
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
            ||p.getCurrentHealth()<1||!p.isUncatchable()||p.getLevel()!=3
            ||p.getSpecies()==null||p.getForm()!=p.getSpecies().getStandardForm())return false;
        return p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:psyduck".equals(p.getSpecies().getResourceIdentifier().toString())&&nativeBedPose(target);
    }
    private boolean exact(){
        if(checking||(control!=null&&!HuntControlSlots.current(control)))return false;
        checking=true;
        try{
            int tick=server.method_3780();
            if(!privateWorld(server,world)||playChannel.get(handler)!=channel||!exactLoadedBed(world)
                ||!validTransport(server,world,player,handler,channel,entered.signed())||!original(world,target))return false;
            var now=host.current(server,world,player,target,tick);
            return entered.same(now)&&validSeat(now,entered.signed(),target,world,tick)&&server.method_3780()==tick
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
        return PsyduckQuietWatch.body(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);
    }
    private static boolean exactLoadedBed(class_3218 w){
        for(int x=1314;x<=1316;x++)for(int z=343;z<=345;z++)if(!clay(w,x,61,z))return false;
        return clay(w,1305,65,337);
    }
    private static boolean clay(class_3218 w,int x,int y,int z){
        if(!w.method_8398().method_12123(x>>4,z>>4))return false;
        var block=w.method_8320(new class_2338(x,y-1,z)).method_26204();
        if(!"minecraft:clay".equals(class_7923.field_41175.method_10221(block).toString()))return false;
        for(int h=y;h<y+3;h++)if(!w.method_8320(new class_2338(x,h,z)).method_26215())return false;
        return true;
    }
    private static boolean atLookout(double x,double y,double z){
        return Math.abs(x-1305.5)<=.45&&Math.abs(y-65)<=.12&&Math.abs(z-337.5)<=.45;
    }
    private PsyduckQuietWatch.Frame frame(int tick){
        double x=player.method_23317(),y=player.method_23318(),z=player.method_23321();
        var look=player.method_5828(1f);
        boolean aiming=PsyduckQuietWatch.aims(target.method_23317()-x,target.method_23320()-player.method_23320(),
            target.method_23321()-z,look.field_1352,look.field_1351,look.field_1350);
        return new PsyduckQuietWatch.Frame(tick,atLookout(x,y,z),tracked(),player.method_24828(),player.method_5715(),
            player.method_5624(),aiming,player.method_6057(target)&&target.method_6057(player),x,y,z);
    }
    private boolean tracked(){return PlayerLookup.tracking(target).stream().anyMatch(p->p==player);}
    private static boolean validCue(PsyduckQuietWatch.Frame f){
        return f.seat()&&f.tracking()&&f.grounded()&&f.crouched()&&!f.sprinting()&&f.looking()&&f.sight();
    }
    private void tick(){
        try{
            if(!exact()){if(!checking)retire();return;}
            int now=server.method_3780();
            var observed=frame(now);
            var action=state.sample(observed);
            if(action==PsyduckQuietWatch.Step.RETIRE){retire();return;}
            if(action!=PsyduckQuietWatch.Step.CRY)return;
            if(ACTIVE.get()!=this||!exact()||server.method_3780()!=now||!validCue(observed)||!observed.equals(frame(now))
                ||ACTIVE.get()!=this||!HuntControlSlots.beginEffect(control)){retire();return;}
            try{
                if(ACTIVE.get()==this&&HuntControlSlots.current(control))
                    new PlayPosableAnimationPacket(target.method_5628(),Set.of("cry"),List.of()).sendToPlayer(player);
            }finally{HuntControlSlots.endEffect(control);retire();}
        }catch(RuntimeException|LinkageError unavailable){retire();}
    }
}
