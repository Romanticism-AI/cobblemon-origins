package origins.nativeproof;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.battles.BattleStartedEvent;
import com.cobblemon.mod.common.api.events.battles.BattleEndedEvent;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.reactive.SimpleObservable;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.BattleTypes;
import com.cobblemon.mod.common.battles.actor.PlayerBattleActor;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.security.*;
import java.util.*;
import java.util.function.Consumer;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Actual stock challenge-only Woodland ordinary hunt terminal proof.
 * Distinct generation/first-engagement authority and current native scope
 * must be independently mounted. Does not spawn, reward or mount anything. */
public final class SelectedOrdinaryHuntObserver implements AutoCloseable {
    public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-TERMINAL-V1";
    public record Seat(String slot,long generation,UUID entity,UUID pokemon,UUID actor,UUID session,UUID lead,UUID battle,String generationSha,String engagementSha){}
    public interface Host {
        default boolean exactCurrent(CorrectedOriginScope scope,MinecraftServer server,class_3218 world,long tick){return false;}
        /** Must independently reread the exact already committed ordinary
         * generation and original first-engagement, never a capture-only seat. */
        default boolean exactNativeOrdinaryGeneration(CorrectedOriginScope scope,Seat seat,PokemonEntity target,Pokemon original,long tick){return false;}
        default boolean exactFirstEngagement(CorrectedOriginScope scope,Seat seat,class_3222 actor,Pokemon lead,long tick){return false;}
        default boolean independentlyAcceptedNativeStart(CorrectedOriginScope scope,Seat seat,long startTick,long now){return false;}
        default void observedNativeStart(CorrectedOriginScope scope,Seat seat,long tick){}
        /** Hand immutable actual terminal token to independent off-thread worker;
         * success is actual durable retained receipt, not a callback observation. */
        default boolean publish(Terminal terminal){return false;}
    }
    public static final class Terminal {
        private final Map<String,Object> fields;private final byte[] raw;private final String keyPin;
        private Terminal(Map<String,Object> fields,String keyPin){this.fields=Map.copyOf(fields);this.raw=terminalWire(this.fields);this.keyPin=keyPin;}
        public Map<String,Object> fields(){return fields;}public byte[] payload(){return raw.clone();}
        public byte[] seal(SecretKey key)throws GeneralSecurityException{
            if(!ModeCaptureSpawnProof.key(key)||!ModeCaptureSpawnProof.serial(key.getEncoded()).equals(keyPin))throw new GeneralSecurityException("independent corrected ordinary terminal signer required");
            return ModeCaptureSpawnProof.mac(key,raw);
        }
    }
    static byte[] terminalWire(Map<String,Object> f){
      if(!f.keySet().equals(Set.of("scope","slot","generation","entity","pokemon","actor","session","lead","battle","generationSha","engagementSha","started","ended","observed","reason","faintedAt","faced"))||!Boolean.TRUE.equals(f.get("faced"))||!"NATIVE_PVW_DEFEAT".equals(f.get("reason"))||!(f.get("faintedAt") instanceof Integer faint)||faint<0||!(f.get("generation") instanceof Long gen)||gen<1||!(f.get("started") instanceof Long start)||!(f.get("ended") instanceof Long end)||!(f.get("observed") instanceof Long obs)||start<0||start>end||end>obs||obs-end>40||end-start>12000||!(f.get("scope") instanceof Map<?,?> sc)||sc.size()!=9||!(f.get("slot") instanceof String slot)||!slot.matches("[a-z0-9-]+/bed-01"))throw new IllegalArgumentException("exact actual ordinary terminal fields");
      for(String k:List.of("actor","session","lead","entity","pokemon","battle"))if(!(f.get(k) instanceof String x)||!x.matches("[a-f0-9]{32}")||x.equals("0".repeat(32)))throw new IllegalArgumentException("exact native identity");
      for(String k:List.of("generationSha","engagementSha"))if(!(f.get(k) instanceof String x)||!FiftyRegionalAdmission.digest(x))throw new IllegalArgumentException("exact source SHA");
      return CorrectedCaptureBallFingerprint.canonical(new com.google.gson.GsonBuilder().disableHtmlEscaping().create().toJsonTree(List.of(DOMAIN,f))).getBytes(java.nio.charset.StandardCharsets.US_ASCII);
    }
    private record Live(Seat s,PokemonBattle battle,PlayerBattleActor human,PokemonBattleActor wild,BattlePokemon member,class_3222 actor,PokemonEntity entity,Pokemon original,Pokemon lead,class_7822 session,class_3244 handler,class_2535 channel,long started){}
    private record Ended(Live live,long ended,int faint){}
    private record Publication(Terminal terminal,AtomicBoolean busy,AtomicBoolean accepted){}
    private static final Map<MinecraftServer,SelectedOrdinaryHuntObserver> ACTIVE=new IdentityHashMap<>();private static boolean tickInstalled,tickPoisoned;
    private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedOrdinarySiteCatalog catalog;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43RuntimeCodeWitness.Witness code;private final Host host;private final String keyPin;private final Field transport;
    private final Map<PokemonBattle,Live> live=new IdentityHashMap<>();private final Map<PokemonBattle,Ended> ended=new IdentityHashMap<>();private final Map<PokemonBattle,Publication> pending=new IdentityHashMap<>();
    private final ExecutorService worker=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(50),r->{var t=new Thread(r,"origins-corrected-hunt-receipts");t.setDaemon(true);return t;});
    private final NativeBattleEndIngress endIngress=new NativeBattleEndIngress(PokemonBattle.class,ObservableSubscription.class,SimpleObservable.class);
    private ObservableSubscription<?> starts,ends;private boolean closed,reading;
    private SelectedOrdinaryHuntObserver(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,Host h,String pin,Field f){server=s;world=w;scope=sc;this.catalog=catalog;permit=p;this.code=code;host=h;keyPin=pin;transport=f;}
    public static synchronized SelectedOrdinaryHuntObserver armPrivate(boolean explicit,MinecraftServer server,class_3218 world,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code,Host host,String independentTerminalKeyPin){
        if(!explicit||server==null||world==null||catalog==null||catalog.slots().size()!=40||permit==null||code==null||host==null||!FiftyRegionalAdmission.digest(independentTerminalKeyPin)||!code.matches(permit)||!code.matchesActualClassOrigin(SelectedOrdinaryHuntObserver.class)||!FiftyRegionalAdmission.runtime(server,world)||!FiftyRegionalAdmission.versions()||ACTIVE.containsKey(server)||tickPoisoned)return null;
        try{
            var scope=CorrectedOriginScope.from(permit.scope());if(scope==null||!host.exactCurrent(scope,server,world,world.method_8510()))return null;
            var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var x=new SelectedOrdinaryHuntObserver(server,world,scope,catalog,permit,code,host,independentTerminalKeyPin,f);
            if(!tickInstalled){tickPoisoned=true;ServerTickEvents.END_WORLD_TICK.register(w->{var o=ACTIVE.get(w.method_8503());if(o!=null&&o.world==w)o.tick();});ServerLifecycleEvents.SERVER_STOPPING.register(s->{var o=ACTIVE.get(s);if(o!=null)o.close();});tickInstalled=true;tickPoisoned=false;}
            x.starts=CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)x::started);
            try{x.ends=CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>)x::ended);}catch(RuntimeException|LinkageError fail){x.starts.unsubscribe();x.worker.shutdown();return null;}
            ACTIVE.put(server,x);return x;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
    }
    static boolean ready(MinecraftServer s,CorrectedOriginScope scope){var x=ACTIVE.get(s);return x!=null&&x.scope.equals(scope)&&x.current(x.world.method_8510());}
    private boolean current(long now){return !closed&&ACTIVE.get(server)==this&&code.matches(permit)&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()&&world.method_8510()==now&&host.exactCurrent(scope,server,world,now);}
    private static boolean real(UUID u){return FiftyRegionalAdmission.real(u);}
    private boolean seat(Seat s,CorrectedOriginScope scope){
        if(s==null||catalog.site(s.slot())==null||s.generation()<=0||!FiftyRegionalAdmission.digest(s.generationSha())||!FiftyRegionalAdmission.digest(s.engagementSha())||s.generationSha().equals(s.engagementSha()))return false;
        var ids=Arrays.asList(s.entity(),s.pokemon(),s.actor(),s.session(),s.lead(),s.battle(),scope.world(),scope.deployment());return ids.stream().allMatch(SelectedOrdinaryHuntObserver::real)&&new HashSet<>(ids).size()==8;
    }
    private boolean original(Live x,boolean terminal){
        var b=x.battle();var r=x.original();var e=x.entity();var h=catalog.site(x.s().slot());
        if(b.getFormat().getBattleType()!=BattleTypes.INSTANCE.getSINGLES()||!b.isPvW()||b.getSide1().getActors().length!=1||b.getSide2().getActors().length!=1||b.getSide1().getActors()[0]!=x.human()||b.getSide2().getActors()[0]!=x.wild()||x.human().getEntity()!=x.actor()||x.wild().getPokemon()!=x.member()||x.member().getOriginalPokemon()!=r||e.getPokemon()!=r||!x.s().entity().equals(e.method_5667())||!x.s().pokemon().equals(r.getUuid())||!x.s().actor().equals(x.actor().method_5667())||!x.s().lead().equals(x.lead().getUuid())||!x.s().battle().equals(b.getBattleId())||r.getOwnerUUID()!=null||r.getOriginalTrainer()!=null||r.getOriginalTrainerType()!=OriginalTrainerType.NONE||r.getStoreCoordinates().get()!=null||r.isBattleClone()||e.isBattleClone()||!r.isUncatchable()||!e.isUncatchable()||r.getSpecies()==null||r.getForm()!=r.getSpecies().getStandardForm()||!h.species().equals(r.getSpecies().getResourceIdentifier().toString())||r.getLevel()!=h.level()||x.human().getPokemonList().isEmpty()||x.human().getPokemonList().getFirst().getOriginalPokemon()!=x.lead()||!x.actor().method_5667().equals(x.lead().getOwnerUUID()))return false;
        var association=x.wild().getEntity();if(association!=e&&!(terminal&&association==null&&x.member().getHealth()==0&&x.member().getFaintedAt()!=null))return false;
        return terminal||e.method_37908()==world&&e.method_5805()&&!e.method_31481()&&world.method_14190(e.method_5667())==e&&Math.abs(e.method_23317()-h.bx()-.5)<=8&&Math.abs(e.method_23318()-h.by())<=4&&Math.abs(e.method_23321()-h.bz()-.5)<=8;
    }
    private boolean session(Live x)throws ReflectiveOperationException{
        return x.actor().field_13987==x.handler()&&transport.get(x.handler())==x.channel()&&x.actor().method_45163()==x.session()&&x.s().session().equals(x.session().comp_1085())&&FiftyRegionalAdmission.actorIdentity(server,world,x.actor(),x.session(),x.channel())&&PlayerExtensionsKt.party(x.actor()).get(x.lead().getUuid())==x.lead();
    }
    private boolean free(Seat s){
        if(live.size()+ended.size()+pending.size()>=50)return false;
        for(var x:live.values())if(conflict(s,x.s()))return false;for(var x:ended.values())if(conflict(s,x.live().s()))return false;
        return pending.values().stream().noneMatch(p->{
            var t=p.terminal().fields();var ids=Set.of(FiftyRegionalAdmission.hex(s.entity()),FiftyRegionalAdmission.hex(s.pokemon()));
            return t.get("slot").equals(s.slot())||t.get("actor").equals(FiftyRegionalAdmission.hex(s.actor()))||t.get("session").equals(FiftyRegionalAdmission.hex(s.session()))||ids.contains(t.get("entity"))||ids.contains(t.get("pokemon"));
        });
    }
    private static boolean conflict(Seat a,Seat b){return a.slot().equals(b.slot())||a.actor().equals(b.actor())||a.session().equals(b.session())||a.entity().equals(b.entity())||a.entity().equals(b.pokemon())||a.pokemon().equals(b.entity())||a.pokemon().equals(b.pokemon());}
    private void started(BattleStartedEvent.Post event){
        if(closed||reading||event==null||!RenewableBattleStartIngress.nativeStack())return;reading=true;
        try{
            long now=world.method_8510();var b=event.getBattle();if(!current(now)||b==null||b.getEnded()||BattleRegistry.getBattle(b.getBattleId())!=b||live.containsKey(b)||!b.isPvW())return;
            PlayerBattleActor human=null;PokemonBattleActor wild=null;for(var a:b.getActors()){if(a.getClass()==PlayerBattleActor.class&&human==null)human=(PlayerBattleActor)a;else if(a.getClass()==PokemonBattleActor.class&&wild==null)wild=(PokemonBattleActor)a;else return;}
            if(human==null||wild==null||human.getPokemonList().isEmpty()||wild.getPokemonList().size()!=1)return;
            var a=human.getEntity();var e=wild.getEntity();var member=wild.getPokemon();if(a==null||e==null||member==null||member.getOriginalPokemon()==null||human.getPokemonList().getFirst().getOriginalPokemon()==null||a.field_13987==null||a.method_45163()==null||!b.getBattleId().equals(e.getBattleId())||BattleRegistry.getBattleByParticipatingPlayer(a)!=b)return;
            var actual=CorrectedOrdinaryFirstEngagementHost.acceptNative(server,a,e,human.getPokemonList().getFirst().getOriginalPokemon(),b,now);if(actual==null)return;var s=actual.seat();if(!seat(s,scope)||!free(s))return;
            var handler=a.field_13987;var x=new Live(s,b,human,wild,member,a,e,member.getOriginalPokemon(),human.getPokemonList().getFirst().getOriginalPokemon(),a.method_45163(),handler,(class_2535)transport.get(handler),now);
            if(!original(x,false)||!session(x)||x.original().getCurrentHealth()<=0||!host.exactNativeOrdinaryGeneration(scope,s,e,x.original(),now)||!host.exactFirstEngagement(scope,s,a,x.lead(),now)||!current(now))return;
            live.put(b,x);try{host.observedNativeStart(scope,s,now);}catch(RuntimeException|LinkageError denied){live.remove(b);}
        }catch(ReflectiveOperationException|GeneralSecurityException|RuntimeException|LinkageError denied){}finally{reading=false;}
    }
    private void ended(BattleEndedEvent event){
        if(closed||reading||event==null||!endIngress.nativeStack())return;reading=true;
        try{
            var b=event.getBattle();var x=live.remove(b);long now=world.method_8510();
            if(x==null||!current(now)||!original(x,true)||!session(x)||BattleRegistry.getBattle(b.getBattleId())!=b||!b.getEnded()||!event.isPvW()||!NativeBattleEndIngress.exactResult(event.getResult(),b.getEndResult())||!event.getWasVictory()||event.getWasCapture()||event.getWasFled()||event.getWasForfeit()||event.getWasStopped()||event.getForfeitedBy()!=null||x.member().getHealth()!=0||x.member().getFaintedAt()==null||x.member().getFaintedAt()<0||b.getWinners().size()!=1||b.getWinners().getFirst()!=x.human()||b.getLosers().size()!=1||b.getLosers().getFirst()!=x.wild()||x.human().getPokemonList().getFirst().getFacedOpponents().stream().noneMatch(p->p==x.member())||now<x.started()||now-x.started()>12000)return;
            if(!current(now)||!original(x,true)||!session(x))return;
            ended.put(b,new Ended(x,now,x.member().getFaintedAt()));
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){}finally{reading=false;}
    }
    private void tick(){
        if(closed||reading||!server.method_18854())return;reading=true;
        try{
            long now=world.method_8510();if(!current(now)){close();return;}
            live.entrySet().removeIf(q->BattleRegistry.getBattle(q.getKey().getBattleId())!=q.getKey()||now-q.getValue().started()>12000);
            for(var q:List.copyOf(ended.entrySet())){
                var t=q.getValue();var x=t.live();if(now<t.ended()||now-t.ended()>40){ended.remove(q.getKey(),t);continue;}
                if(BattleRegistry.getBattle(x.battle().getBattleId())!=null||!host.independentlyAcceptedNativeStart(scope,x.s(),x.started(),now))continue;
                if(!session(x)||!original(x,true)||x.member().getHealth()!=0||!Objects.equals(x.member().getFaintedAt(),t.faint())||!current(now)){ended.remove(q.getKey(),t);continue;}
                var s=x.s();var f=new TreeMap<String,Object>();f.put("scope",scope.fields());f.put("slot",s.slot());f.put("generation",s.generation());f.put("entity",FiftyRegionalAdmission.hex(s.entity()));f.put("pokemon",FiftyRegionalAdmission.hex(s.pokemon()));f.put("actor",FiftyRegionalAdmission.hex(s.actor()));f.put("session",FiftyRegionalAdmission.hex(s.session()));f.put("lead",FiftyRegionalAdmission.hex(s.lead()));f.put("battle",FiftyRegionalAdmission.hex(s.battle()));f.put("generationSha",s.generationSha());f.put("engagementSha",s.engagementSha());f.put("started",x.started());f.put("ended",t.ended());f.put("observed",now);f.put("reason","NATIVE_PVW_DEFEAT");f.put("faintedAt",t.faint());f.put("faced",true);
                ended.remove(q.getKey(),t);pending.put(q.getKey(),new Publication(new Terminal(f,keyPin),new AtomicBoolean(),new AtomicBoolean()));
            }
            for(var q:List.copyOf(pending.entrySet())){
                var p=q.getValue();if(p.accepted().get()||now-(Long)p.terminal().fields().get("observed")>1200){pending.remove(q.getKey(),p);continue;}
                if(!p.busy().compareAndSet(false,true))continue;
                try{worker.execute(()->{try{if(host.publish(p.terminal()))p.accepted().set(true);}catch(RuntimeException|LinkageError denied){}finally{p.busy().set(false);}});}catch(RejectedExecutionException denied){p.busy().set(false);}
            }
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){}finally{reading=false;}
    }
    @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native server thread required");closed=true;ACTIVE.remove(server,this);if(starts!=null)starts.unsubscribe();if(ends!=null)ends.unsubscribe();live.clear();ended.clear();pending.clear();worker.shutdown();}
}
