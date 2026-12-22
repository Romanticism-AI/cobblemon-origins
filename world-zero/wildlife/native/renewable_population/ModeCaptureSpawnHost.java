package origins.nativeproof;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import com.cobblemon.mod.common.item.PokeBallItem;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.gustbreak.GustbreakInsertionCorrelation;

/** Dormant exact stage33 capture-only placement and original custody. No default
 * host, key, startup hook, paid stock writer, or ordinary PvW authority.
 * Native Uncatchable flag NEVER changes; an opted-in stock projectile must
 * separately satisfy the actual catchability redirect and actual hit observer. */
public final class ModeCaptureSpawnHost implements AutoCloseable {
    public static final String MARKER="origins_stage33_capture_mode_v2";
    /** Required actual transformed target interfaces; no caller bool can replace these. */
    public interface CatchabilityMounted{}
    public interface ChallengeMounted{}
    public interface UseMounted{}
    public interface ThrowMounted{}
    public interface FailureMounted{}
    public interface MissMounted{}
    public interface PickupMounted{}
    private static final IdentityHashMap<MinecraftServer,ModeCaptureSpawnHost> ACTIVE=new IdentityHashMap<>();
    private enum Hooks{NEW,INSTALLED,POISONED}
    private static Hooks hooks=Hooks.NEW;
    public interface Host extends FiftyRegionalAdmission.Host {
        default FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return null;}
        default boolean noLegacyOrPilotNativeAuthority(MinecraftServer s,class_3218 w){return false;}
        default FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long tick){return null;}
        default byte[] stageTag(FiftyRegionalAdmission.StageReview r){return null;}
        default long nextCaptureGeneration(MinecraftServer s,class_3218 w,String slot,long tick){return 0;}
        default ModeCaptureSpawnProof.PaidSeal paidReservation(MinecraftServer s,class_3218 w,class_3222 actor,String slot,long generation,long tick){return null;}
        /** Separate source stock custody: actual selected slot and exact stack,
         * reservation must already be durable and unfunded ordinary throws rejected. */
        default boolean exactPaidSelected(MinecraftServer s,class_3218 w,class_3222 actor,ModeCaptureSpawnProof.Paid paid,int slot,class_1799 stack,long tick){return false;}
        /** Publish immutable evidence to off-thread worker; never call game APIs there. */
        default void observedPrepared(Prepared prepared){}
        default void observedBound(Bound bound){}
        default ModeCaptureSpawnProof.AckSeal preparedAck(MinecraftServer s,class_3218 w,Prepared p,long tick){return null;}
        default ModeCaptureSpawnProof.AckSeal boundAck(MinecraftServer s,class_3218 w,Bound b,long tick){return null;}
        default ModeCaptureNativeObserver.Seat observedDurableCaptureSeat(ModeCaptureSpawnProof.Identity identity,long tick){return null;}
        default byte[] captureWitnessTag(ModeCaptureNativeObserver.Seat seat){return null;}
        default boolean independentCaptureSeat(ModeCaptureSpawnProof.Identity i,long tick){return false;}
        /** Legacy callback is not sufficient for exact V2 retirement; retained for source compatibility. */
        default boolean independentlyRetired(ModeCaptureSpawnProof.Identity identity,long tick){return false;}
        default ModeCaptureSpawnProof.RetirementSeal retiredAck(MinecraftServer s,class_3218 w,Bound b,long tick){return null;}
        default void outcome(ModeCaptureNativeObserver.Token token){}
        default void observedPaidDebit(ModeCaptureNativeObserver.PaidDebitToken token){}
        default void missedPickup(ModeCaptureNativeObserver.MissToken token){}
        default ModeCaptureNativeObserver.RemovalPermit failedRemovalPermit(ModeCaptureSpawnProof.Identity id,ModeCaptureNativeObserver.Token token,long tick){return null;}
        default void observedFailedRemoval(ModeCaptureNativeObserver.RemovalToken token){}
        default ModeCaptureNativeObserver.MissRemovalPermit missedRemovalPermit(ModeCaptureSpawnProof.Identity id,ModeCaptureNativeObserver.MissToken token,long tick){return null;}
        default void observedMissRemoval(ModeCaptureNativeObserver.MissRemovalToken token){}
        default void observedOnlineStore(ModeCaptureOnlineStoreWitness.Token token){}
        default void uncertain(Prepared prepared){}
        /** Notification only after independently proven native exact slot release. */
        default void retired(Prepared p,Bound b){}
    }
    public static final class Prepared {
        private final ModeCaptureSpawnProof.Identity id;
        private final long tick,day,planned;
        private final ModeCaptureSpawnProof.PaidSeal paid;
        private final byte[] regional;
        private final List<byte[]> excluded;
        private final Thread nativeThread;
        private ModeCaptureSpawnProof.Envelope sealed;
        private Prepared(ModeCaptureSpawnProof.Identity i,long t,long d,long planned,ModeCaptureSpawnProof.PaidSeal p,byte[] regional,SecretKey...excluded)throws GeneralSecurityException{
            id=i;tick=t;day=d;this.planned=planned;paid=p;this.regional=regional.clone();nativeThread=Thread.currentThread();
            var sha=MessageDigest.getInstance("SHA-256");var pins=new ArrayList<byte[]>();
            for(var k:excluded)pins.add(sha.digest(k.getEncoded()));this.excluded=List.copyOf(pins);
        }
        public ModeCaptureSpawnProof.Identity identity(){return id;}
        public long planned(){return planned;}
        public Map<String,Object> receiptFields(){var f=new TreeMap<>(ModeCaptureSpawnProof.fields(id,tick));f.put("day",day);f.put("planned",planned);return Map.copyOf(f);}
        public byte[] payload()throws GeneralSecurityException{return ModeCaptureSpawnProof.nativePayload(ModeCaptureSpawnProof.PREPARE,id,receiptFields(),regional,paid.paid().payload());}
        public String serial()throws GeneralSecurityException{return ModeCaptureSpawnProof.serial(payload());}
        private boolean allowed(SecretKey k)throws GeneralSecurityException{
            if(Thread.currentThread()==nativeThread||!ModeCaptureSpawnProof.key(k))return false;
            byte[] d=MessageDigest.getInstance("SHA-256").digest(k.getEncoded());return excluded.stream().noneMatch(x->MessageDigest.isEqual(x,d));
        }
        public synchronized ModeCaptureSpawnProof.Envelope seal(SecretKey nativeKey,SecretKey regionalKey)throws GeneralSecurityException{
            if(!allowed(nativeKey)||!allowed(regionalKey)||!ModeCaptureSpawnProof.distinct(nativeKey,regionalKey))throw new GeneralSecurityException("off-thread independent prepare keys required");
            var a=ModeCaptureSpawnProof.mac(nativeKey,payload());
            var b=ModeCaptureSpawnProof.mac(regionalKey,regional);
            if(sealed==null)sealed=new ModeCaptureSpawnProof.Envelope(a,regional,b,paid.paid().payload(),paid.tag());
            else if(!MessageDigest.isEqual(a,sealed.nativeTag())||!MessageDigest.isEqual(b,sealed.regionalTag()))throw new GeneralSecurityException("prepare signer changed");
            return sealed;
        }
    }
    public static final class Bound {
        private final Prepared p;private final long tick;private byte[] sealed;
        private Bound(Prepared p,long t){this.p=p;tick=t;}
        public ModeCaptureSpawnProof.Identity identity(){return p.id;}
        String preparedSerial()throws GeneralSecurityException{return p.serial();}
        public Map<String,Object> receiptFields(){
            var f=new TreeMap<>(ModeCaptureSpawnProof.fields(p.id,tick));f.put("family",FiftyStage33Roster.exact(p.id.slot()).family());f.put("event_tick",tick);return Map.copyOf(f);
        }
        public byte[] payload()throws GeneralSecurityException{return ModeCaptureSpawnProof.nativePayload(ModeCaptureSpawnProof.BOUND,p.id,receiptFields(),null,null);}
        public String serial()throws GeneralSecurityException{return ModeCaptureSpawnProof.serial(payload());}
        public synchronized ModeCaptureSpawnProof.Envelope seal(SecretKey nativeKey)throws GeneralSecurityException{
            if(!p.allowed(nativeKey)||p.sealed==null||!MessageDigest.isEqual(p.sealed.nativeTag(),ModeCaptureSpawnProof.mac(nativeKey,p.payload())))
                throw new GeneralSecurityException("same independent prepared native key required");
            var a=ModeCaptureSpawnProof.mac(nativeKey,payload());if(sealed==null)sealed=a.clone();
            else if(!MessageDigest.isEqual(a,sealed))throw new GeneralSecurityException("bound signer changed");
            return new ModeCaptureSpawnProof.Envelope(sealed,null,null,null,null);
        }
    }
    private static final class Retained {
        final Prepared p;final FiftyStage33Roster.Site site;final class_3222 actor;final class_7822 session;
        final class_2535 connection;final PokemonEntity entity;final Pokemon pokemon;
        Bound bound;boolean acknowledged,fenced;ModeCaptureNativeObserver observer;
        Retained(Prepared p,FiftyStage33Roster.Site site,class_3222 actor,class_7822 session,class_2535 conn,PokemonEntity e,Pokemon m){
            this.p=p;this.site=site;this.actor=actor;this.session=session;connection=conn;entity=e;pokemon=m;
        }
    }
    private final MinecraftServer server;private final class_3218 world;private final Host host;private final FiftyRegionalAdmission.Scope scope;
    private final SecretKey stageKey,schedulerKey,ballKey,ledgerKey,witnessKey;
    private final FiftyStage33NativeInventory.Witness files;private final Field connectionField;
    private final Map<String,Retained> retained=new LinkedHashMap<>();
    private final GustbreakInsertionCorrelation correlation=new GustbreakInsertionCorrelation();
    private Retained attempting;private boolean closed,reading;
    private ModeCaptureSpawnHost(MinecraftServer s,class_3218 w,Host h,FiftyRegionalAdmission.Scope scope,SecretKey stage,SecretKey scheduler,SecretKey ball,SecretKey ledger,SecretKey witness,FiftyStage33NativeInventory.Witness files,Field conn){
        server=s;world=w;host=h;this.scope=scope;stageKey=stage;schedulerKey=scheduler;ballKey=ball;ledgerKey=ledger;witnessKey=witness;this.files=files;connectionField=conn;
    }
    private static synchronized ModeCaptureSpawnHost active(MinecraftServer s){return ACTIVE.get(s);}
    static boolean transformed(){
        return CatchabilityMounted.class.isAssignableFrom(EmptyPokeBallEntity.class)&&FailureMounted.class.isAssignableFrom(EmptyPokeBallEntity.class)
            &&ChallengeMounted.class.isAssignableFrom(ChallengeHandler.class)&&UseMounted.class.isAssignableFrom(PokeBallItem.class)&&ThrowMounted.class.isAssignableFrom(PokeBallItem.class)
            &&MissMounted.class.isAssignableFrom(EmptyPokeBallEntity.class)&&PickupMounted.class.isAssignableFrom(class_1542.class);
    }
    public static synchronized ModeCaptureSpawnHost arm(boolean requested,MinecraftServer s,class_3218 w,Host h,SecretKey stage,SecretKey scheduler,SecretKey ball,SecretKey ledger,SecretKey witness,FiftyStage33NativeInventory.Witness files){
        if(!requested||h==null||files==null||!ModeCaptureSpawnProof.distinct(stage,scheduler,ball,ledger,witness)
                ||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!transformed()
                ||ACTIVE.containsKey(s)||hooks==Hooks.POISONED)return null;
        boolean armed=false,claimed=false;
        try{
            var sc=h.independentlyReviewedScope(s,w);if(sc==null||!sc.exact()||!nativeJar())return null;
            if(FiftyFirstEngagementHost.legacyArmed(s)||FiftyNativeBattleBridge.legacyArmed(s)||!Stage33PopulationModeFence.claimV2(s,sc,Stage33PopulationModeFence.Role.CAPTURE_ONLY))return null;
            claimed=true;
            var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var x=new ModeCaptureSpawnHost(s,w,h,sc,stage,scheduler,ball,ledger,witness,files,f);if(!x.current(w.method_8510()))return null;
            if(hooks==Hooks.NEW){
                hooks=Hooks.POISONED;
                ServerEntityEvents.ENTITY_LOAD.register((e,world)->{var live=active(world.method_8503());if(live!=null)live.loaded(e,world);});
                ServerEntityEvents.ENTITY_UNLOAD.register((e,world)->{var live=active(world.method_8503());if(live!=null)live.correlation.unloaded(world,e);});
                ServerTickEvents.END_WORLD_TICK.register(world->{var live=active(world.method_8503());if(live!=null&&live.world==world)live.pump();});
                ServerLifecycleEvents.SERVER_STOPPING.register(server->{var live=active(server);if(live!=null)live.stopFence();});
                hooks=Hooks.INSTALLED;
            }
            ACTIVE.put(s,x);armed=true;return x;
        }catch(Exception|LinkageError denied){return null;}finally{if(!armed&&claimed)Stage33PopulationModeFence.releaseV2(s,Stage33PopulationModeFence.Role.CAPTURE_ONLY,false);}
    }
    private static boolean nativeJar()throws Exception{
        var p=Path.of(PokemonProperties.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
        if(!Files.isRegularFile(p))return false;var sha=MessageDigest.getInstance("SHA-256");
        try(var in=new DigestInputStream(Files.newInputStream(p),sha)){in.transferTo(java.io.OutputStream.nullOutputStream());}
        if(!HexFormat.of().formatHex(sha.digest()).equals("77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978"))return false;
        for(var cls:new Class<?>[]{PokemonEntity.class,Pokemon.class,PokemonSpecies.class,EmptyPokeBallEntity.class,PokeBallItem.class,ChallengeHandler.class})
            if(!p.equals(Path.of(cls.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath()))return false;
        return true;
    }
    private boolean current(long t){
        try{var r=host.currentStageReview(server,world,t);return !closed&&transformed()&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()
            &&scope.equals(host.independentlyReviewedScope(server,world))&&host.noLegacyOrPilotNativeAuthority(server,world)&&r!=null
            &&FiftyRegionalAdmission.trustedStage(server,world,scope,r,host.stageTag(r),stageKey,files,t)&&r.equals(host.currentStageReview(server,world,t));}
        catch(Exception|LinkageError denied){return false;}
    }
    private boolean actor(Retained x,long tick,boolean onBed){
        try{return x.actor.field_13987!=null&&connectionField.get(x.actor.field_13987)==x.connection
            &&(onBed?FiftyRegionalAdmission.actor(server,world,x.actor,x.session,x.connection)&&FiftyRegionalAdmission.onSite(world,x.actor,x.site)
                :FiftyRegionalAdmission.actorIdentity(server,world,x.actor,x.session,x.connection))&&current(tick);}
        catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
    }
    private FiftyRegionalAdmission.Projection projection(class_3222 a,class_7822 session,FiftyStage33Roster.Site site,long generation,long t)throws Exception{
        if(!host.independentWorldAndSeatCurrent(server,world,a,scope,site.slot(),generation,t))return null;
        var p=host.projection(server,world,a,t);
        if(!FiftyRegionalAdmission.eligible(p,scope,site,a.method_5667(),session.comp_1085(),t))return null;
        var raw=FiftyRegionalAdmission.canonical(List.of(FiftyRegionalAdmission.PROJECTION,p.fields()));
        return ModeCaptureSpawnProof.authentic(schedulerKey,raw,host.projectionTag(p))&&p.equals(host.projection(server,world,a,t))
            &&host.independentWorldAndSeatCurrent(server,world,a,scope,site.slot(),generation,t)?p:null;
    }
    private boolean exactPaidSelected(Retained x,long t){
        var i=x.actor.method_31548();int selected=i.field_7545;if(selected<0||selected>8)return false;
        var stack=i.method_5438(selected);return stack==x.actor.method_5998(class_1268.field_5808)&&!stack.method_7960()
            &&x.p.paid.paid().unitFingerprint().equals(ModeCaptureBallFingerprint.fingerprint(stack,world.method_30349()))
            &&host.exactPaidSelected(server,world,x.actor,x.p.paid.paid(),selected,stack,t)&&i.field_7545==selected&&i.method_5438(selected)==stack;
    }
    private boolean paidStillExact(Retained x,long t)throws Exception{
        var p=host.paidReservation(server,world,x.actor,x.site.slot(),x.p.id.generation(),t);
        return p!=null&&p.paid().equals(x.p.paid.paid())&&MessageDigest.isEqual(p.tag(),x.p.paid.tag())&&p.exact(x.p.id,t,ballKey)&&exactPaidSelected(x,t);
    }
    private boolean original(Retained x,boolean added){
        var i=x.p.id;var e=x.entity;var m=x.pokemon;
        return e.getPokemon()==m&&e.method_37908()==world&&i.entity().equals(e.method_5667())&&i.pokemon().equals(m.getUuid())
            &&(added?world.method_14190(i.entity())==e:world.method_14190(i.entity())==null)&&m.getSpecies()!=null&&m.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(m.getSpecies().getResourceIdentifier())==m.getSpecies()&&x.site.species().equals(m.getSpecies().getResourceIdentifier().toString())
            &&m.getForm()==m.getSpecies().getStandardForm()&&m.getLevel()==x.site.level()&&m.getCurrentHealth()>0&&e.method_5805()&&!e.method_31481()&&!m.isBattleClone()&&!e.isBattleClone()
            &&e.getBattleId()==null&&!e.isBattling()&&m.isUncatchable()&&m.getOwnerUUID()==null&&m.getStoreCoordinates()!=null&&m.getStoreCoordinates().get()==null&&m.getOriginalTrainer()==null
            &&m.getOriginalTrainerType()==OriginalTrainerType.NONE&&e.method_5752().contains(MARKER)
            &&Math.abs(e.method_23317()-x.site.bx()-.5)<=.125&&Math.abs(e.method_23318()-x.site.by())<=.125&&Math.abs(e.method_23321()-x.site.bz()-.5)<=.125
            &&(!"F030".equals(x.site.family())||e.canFly()&&!e.canWalk());
    }
    private boolean landing(Retained x,boolean added){
        var s=x.site;var b=FiftyNativeBedGeometry.exact(s.slot());if(b==null)return false;
        int radius=b.radius(),i=0;
        for(int cx=(s.bx()-8)>>4;cx<=(s.bx()+8)>>4;cx++)for(int cz=(s.bz()-8)>>4;cz<=(s.bz()+8)>>4;cz++)if(!world.method_8398().method_12123(cx,cz))return false;
        for(int a=s.bx()-radius;a<=s.bx()+radius;a++)for(int z=s.bz()-radius;z<=s.bz()+radius;z++){
            var block=world.method_8320(new class_2338(a,s.by()-1,z)).method_26204();
            if(!b.floor().get(i++).equals(class_7923.field_41175.method_10221(block).toString()))return false;
            for(int y=0;y<b.height();y++)if(!world.method_8320(new class_2338(a,s.by()+y,z)).method_26215())return false;
        }
        var box=x.entity.method_5829();if(box.field_1323<s.bx()-radius||box.field_1320>s.bx()+radius+1||box.field_1321<s.bz()-radius||box.field_1324>s.bz()+radius+1||box.field_1322<s.by()-.125||box.field_1325>s.by()+b.height())return false;
        var pokemon=new class_238(s.bx()-8,s.by()-8,s.bz()-8,s.bx()+9,s.by()+9,s.bz()+9);
        var landing=new class_238(s.bx()-radius,s.by()-.1,s.bz()-radius,s.bx()+radius+1,s.by()+b.height(),s.bz()+radius+1);
        var players=new class_238(s.bx()-4,s.by()-4,s.bz()-4,s.bx()+5,s.by()+5,s.bz()+5);
        return world.method_8333(x.entity,pokemon,e->e instanceof PokemonEntity&&e.method_5805()).isEmpty()
            &&world.method_8333(x.entity,landing,e->e instanceof class_1309&&e.method_5805()).isEmpty()
            &&world.method_8333(x.entity,players,e->e instanceof class_3222&&e.method_5805()).isEmpty()&&aliases(x,added);
    }
    private static Stage33PopulationModeFence.V2Seat shared(ModeCaptureSpawnProof.Identity i){
        return new Stage33PopulationModeFence.V2Seat(i.scope(),Stage33PopulationModeFence.Role.CAPTURE_ONLY,i.slot(),i.generation(),
            i.entity(),i.pokemon(),i.actor(),i.session(),i.reservation());
    }
    private static boolean sameAlias(ModeCaptureSpawnProof.Identity a,ModeCaptureSpawnProof.Identity b){
        return !Collections.disjoint(List.of(a.actor(),a.session(),a.entity(),a.pokemon(),a.reservation()),List.of(b.actor(),b.session(),b.entity(),b.pokemon(),b.reservation()));
    }
    private boolean aliases(Retained x,boolean added){
        int count=0;boolean saw=false;var i=x.p.id;
        for(var d:server.method_3738())for(var e:d.method_27909()){
            if(++count>8192)return false;
            if(e==x.entity){if(!added||saw)return false;saw=true;continue;}
            if(i.entity().equals(e.method_5667())||i.pokemon().equals(e.method_5667()))return false;
            if(e instanceof PokemonEntity p){var m=p.getPokemon();if(m==null||i.entity().equals(m.getUuid())||i.pokemon().equals(m.getUuid()))return false;}
        }
        return saw==added;
    }
    public boolean prepare(class_3222 a,String slot,int delay){
        if(closed||reading||a==null||!server.method_18854()||delay<6||delay>24||retained.containsKey(slot)||retained.size()>=50)return false;
        reading=true;
        try{
            long t=world.method_8510();var site=FiftyStage33Roster.exact(slot);
            if(site==null||t<0||t>Long.MAX_VALUE-40||!current(t)||a.field_13987==null||ModeOrdinaryFirstEngagementHost.busyActor(server,a)||com.cobblemon.mod.common.battles.BattleRegistry.getBattleByParticipatingPlayer(a)!=null)return false;
            var ses=a.method_45163();var conn=(class_2535)connectionField.get(a.field_13987);long generation=host.nextCaptureGeneration(server,world,slot,t);
            if(generation<=0||!FiftyRegionalAdmission.actor(server,world,a,ses,conn)||!FiftyRegionalAdmission.onSite(world,a,site))return false;
            var projection=projection(a,ses,site,generation,t);if(projection==null)return false;
            var paid=host.paidReservation(server,world,a,slot,generation,t);if(paid==null||paid.paid()==null||paid.paid().expires()<t+delay)return false;
            var e=PokemonProperties.Companion.parse(site.species()+" level="+site.level()+" uncatchable").createEntity(world);
            var m=e.getPokemon();if(m==null)return false;
            var i=new ModeCaptureSpawnProof.Identity(scope,slot,generation,a.method_5667(),ses.comp_1085(),e.method_5667(),m.getUuid(),paid.paid().reservation());
            if(!i.valid()||!paid.exact(i,t,ballKey)||!e.method_5780(MARKER))return false;
            e.method_5814(site.bx()+.5,site.by(),site.bz()+.5);
            var p=new Prepared(i,t,Math.floorMod(world.method_8532(),24000L),t+delay,paid,
                FiftyRegionalAdmission.canonical(ModeCaptureSpawnProof.regional(projection,site,generation,t)),stageKey,schedulerKey,ballKey,ledgerKey,witnessKey);
            var x=new Retained(p,site,a,ses,conn,e,m);
            if(!actor(x,t,true)||!original(x,false)||!landing(x,false)||!paidStillExact(x,t)||host.nextCaptureGeneration(server,world,slot,t)!=generation)return false;
            for(var other:retained.values())if(sameAlias(i,other.p.id))return false;
            if(!Stage33PopulationModeFence.reserveV2(server,shared(i)))return false;
            // Publish held identity BEFORE worker or native callbacks. Even a
            // thrown worker exception never releases this exact mode original.
            retained.put(slot,x);
            try{host.observedPrepared(p);return true;}catch(RuntimeException|LinkageError denied){fence(x);return false;}
        }catch(Exception|LinkageError denied){return false;}finally{reading=false;}
    }
    /** Opaque exact projected native P (or same actual durable B) to bind
     * stock v9 target BEFORE owner-fence STARTED/native throw. No arbitrary
     * actor-supplied UUID, no native mutation, no file access. */
    public Prepared projectedPaidTarget(class_3222 a,String slot,UUID reservation,long t){
        try{
            if(closed||!server.method_18854()||a==null||slot==null||reservation==null||world.method_8510()!=t||!current(t))return null;
            var x=retained.get(slot);if(x==null||x.fenced||x.actor!=a||!reservation.equals(x.p.id.reservation())||!actor(x,t,false)||!paidStillExact(x,t))return null;
            boolean added=x.bound!=null;
            if(!original(x,added)||!aliases(x,added)||!(added?(x.acknowledged||boundAck(x,t)):preparedAck(x,t)))return null;
            return x.p;
        }catch(Exception|LinkageError denied){return null;}
    }
    private void fence(Retained x){x.fenced=true;try{host.uncertain(x.p);}catch(RuntimeException|LinkageError denied){/* hold */}}
    private boolean preparedAck(Retained x,long t)throws GeneralSecurityException{
        var a=host.preparedAck(server,world,x.p,t);return a!=null&&a.exact(x.p.id,"PENDING",x.p.serial(),null,t,ledgerKey);
    }
    private boolean boundAck(Retained x,long t)throws GeneralSecurityException{
        var a=x.bound==null?null:host.boundAck(server,world,x.bound,t);return a!=null&&a.exact(x.p.id,"BOUND",x.p.serial(),x.bound.serial(),t,ledgerKey);
    }
    private void loaded(class_1297 e,class_3218 w){
        if(attempting==null||!server.method_18854()||!(e instanceof PokemonEntity p))return;
        var m=p.getPokemon();correlation.loaded(w,p,m,p.method_5667(),m==null?null:m.getUuid(),w.method_8510());
    }
    private void insert(Retained x,long t)throws Exception{
        var i=x.p.id;
        if(!Stage33PopulationModeFence.exactV2(server,shared(i))||!actor(x,t,true)||projection(x.actor,x.session,x.site,i.generation(),t)==null||!original(x,false)||!landing(x,false)||!paidStillExact(x,t)||!preparedAck(x,t)){fence(x);return;}
        var frame=new GustbreakInsertionCorrelation.Expected(world,x.entity,x.pokemon,i.entity(),i.pokemon(),t);attempting=x;
        try{
            if(correlation.begin(frame)){
                boolean added=world.method_18768(x.entity);
                boolean still=added&&world.method_8510()==t&&actor(x,t,true)&&original(x,true)&&landing(x,true)&&preparedAck(x,t);
                if(correlation.finish(frame,added,still)){x.bound=new Bound(x.p,t);host.observedBound(x.bound);return;}
            }
        }catch(RuntimeException|LinkageError denied){/* uncertain one attempt */}
        finally{correlation.finish(frame,false,false);attempting=null;}
        fence(x);
    }
    private boolean seatMatches(Retained x,ModeCaptureNativeObserver.Seat q){
        if(q==null||!q.valid())return false;
        var i=x.p.id;var p=x.p.paid.paid();
        return scope.equals(q.scope())&&i.slot().equals(q.slot())&&i.generation()==q.generation()&&i.actor().equals(q.actor())
            &&i.session().equals(q.session())&&i.entity().equals(q.entity())&&i.pokemon().equals(q.pokemon())
            &&i.reservation().equals(q.ballReservation())&&p.paidBallProofSha().equals(q.paidBallProofSha())
            &&p.unitFingerprint().equals(q.unitFingerprint())&&p.ballItem().equals(q.ballItem());
    }
    private ModeCaptureNativeObserver.Seat seat(Retained x,long t){
        var q=host.observedDurableCaptureSeat(x.p.id,t);
        return seatMatches(x,q)&&ModeCaptureNativeObserver.witness(q,host.captureWitnessTag(q),witnessKey)?q:null;
    }
    private boolean exactRetained(Retained x,ModeCaptureNativeObserver.Seat q,PokemonEntity e){
        // The stock captured callback is after discard. Retain same Java
        // object (not live lookup) until independent terminal/retirement.
        return x.acknowledged&&!x.fenced&&Stage33PopulationModeFence.exactV2(server,shared(x.p.id))&&seatMatches(x,q)&&e==x.entity&&e.getPokemon()==x.pokemon
            &&q.entity().equals(e.method_5667())&&q.pokemon().equals(x.pokemon.getUuid())&&e.method_5752().contains(MARKER);
    }
    private void armObserver(Retained x,long t)throws GeneralSecurityException{
        if(x.observer!=null||x.fenced||!actor(x,t,false)||!boundAck(x,t)||!x.p.paid.exact(x.p.id,t,ballKey))return;
        var q=seat(x,t);if(q==null||!host.independentCaptureSeat(x.p.id,t)||!exactPaidSelected(x,t))return;
        x.acknowledged=true;
        x.observer=ModeCaptureNativeObserver.arm(true,server,world,x.actor,x.entity,q,stageKey,witnessKey,files,new ModeCaptureNativeObserver.Host(){
            public boolean independentModeScope(MinecraftServer s,class_3218 w,ModeCaptureNativeObserver.Seat v,long tick){
                return s==server&&w==world&&exactRetained(x,v,x.entity)&&current(tick)&&host.independentCaptureSeat(x.p.id,tick);
            }
            public ModeCaptureNativeObserver.Seat currentPaidSeat(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity e,long tick){
                return s==server&&w==world&&a==x.actor&&e==x.entity?seat(x,tick):null;
            }
            public byte[] witnessTag(ModeCaptureNativeObserver.Seat v){return host.captureWitnessTag(v);}
            public FiftyRegionalAdmission.StageReview stageReview(long tick){return host.currentStageReview(server,world,tick);}
            public byte[] stageTag(FiftyRegionalAdmission.StageReview r){return host.stageTag(r);}
            public boolean exactRetainedBoundObject(ModeCaptureNativeObserver.Seat v,PokemonEntity e){return exactRetained(x,v,e);}
            public boolean selectedPaidBall(ModeCaptureNativeObserver.Seat v,class_3222 a,int index,class_1799 stack,long tick){
                return a==x.actor&&exactRetained(x,v,x.entity)&&x.actor.method_31548().field_7545==index&&x.actor.method_31548().method_5438(index)==stack
                    &&host.exactPaidSelected(server,world,a,x.p.paid.paid(),index,stack,tick);
            }
            public void outcome(ModeCaptureNativeObserver.Token token){host.outcome(token);}
            public void observedPaidDebit(ModeCaptureNativeObserver.PaidDebitToken token){host.observedPaidDebit(token);}
            public void missedPickup(ModeCaptureNativeObserver.MissToken token){host.missedPickup(token);}
            public void observedFailedRemoval(ModeCaptureNativeObserver.RemovalToken token){host.observedFailedRemoval(token);}
            public void observedMissRemoval(ModeCaptureNativeObserver.MissRemovalToken token){host.observedMissRemoval(token);}
            public void observedOnlineStore(ModeCaptureOnlineStoreWitness.Token token){host.observedOnlineStore(token);}
            public boolean independentlyRetired(ModeCaptureNativeObserver.Seat v,long tick){return seatMatches(x,v)&&durableRetired(x,tick);}
        });
        if(x.observer==null)x.acknowledged=false;
    }
    private boolean durableRetired(Retained x,long t){
        try{
            if(x.bound==null||x.observer==null||x.observer.terminalSerial()==null)return false;
            var a=host.retiredAck(server,world,x.bound,t);
            return a!=null&&a.exact(x.p.id,x.bound.serial(),x.observer.terminalSerial(),x.observer.terminalReason(),t,ledgerKey);
        }catch(Exception|LinkageError denied){return false;}
    }
    private void pump(){
        if(closed||reading||!server.method_18854())return;reading=true;
        try{
            long t=world.method_8510();
            for(var e:new ArrayList<>(retained.entrySet())){
                var x=e.getValue();
                try{
                    if(durableRetired(x,t)&&aliases(x,false)&&world.method_14190(x.p.id.entity())==null){
                        if(x.observer!=null){x.observer.close();if(!x.observer.closed())continue;}
                        if(!Stage33PopulationModeFence.retireV2(server,shared(x.p.id)))continue;
                        retained.remove(e.getKey());try{host.retired(x.p,x.bound);}catch(RuntimeException|LinkageError ignored){}continue;
                    }
                    if(x.fenced)continue;
                    if(x.observer!=null){x.observer.reofferPaidDebit();x.observer.reofferTerminal();x.observer.reofferMiss();}
                    if(x.observer!=null&&x.observer.observedMiss()!=null){var token=x.observer.observedMiss();try{x.observer.removeMiss(host.missedRemovalPermit(x.p.id,token,t),ledgerKey);}catch(Exception|LinkageError unavailable){/* exact original held */}continue;}
                    if(x.observer!=null&&x.observer.failedTerminal()!=null){var token=x.observer.failedTerminal();try{x.observer.removeFailed(host.failedRemovalPermit(x.p.id,token,t),ledgerKey);}catch(Exception|LinkageError unavailable){/* exact failed original held until independent evidence */}continue;}
                    if(x.bound==null){
                        if(t<x.p.planned&&actor(x,t,true)&&original(x,false))continue;
                        if(t!=x.p.planned){fence(x);continue;}
                        insert(x,t);continue;
                    }
                    if(x.observer==null){
                        if(t<x.bound.tick||t-x.bound.tick>1200||t>x.p.paid.paid().expires()||!current(t)){fence(x);continue;}
                        if(boundAck(x,t))armObserver(x,t);else host.observedBound(x.bound);
                    }
                }catch(Exception|LinkageError denied){fence(x);}
            }
        }finally{reading=false;}
    }
    private static boolean matches(Retained x,PokemonEntity e){
        var i=x.p.id;var m=e.getPokemon();return e==x.entity||i.entity().equals(e.method_5667())||i.pokemon().equals(e.method_5667())
            ||m!=null&&(i.entity().equals(m.getUuid())||i.pokemon().equals(m.getUuid()));
    }
    static boolean knownNative(MinecraftServer s,PokemonEntity e){
        if(e==null||s==null||!s.method_18854())return false;
        // Durable entity marker grants no benefit; only denies ordinary ingress
        // even on reload with no active host or a lost native object.
        if(e.method_5752().contains(MARKER))return true;
        var x=active(s);return x!=null&&x.retained.values().stream().anyMatch(r->matches(r,e));
    }
    /** Deny-only custody until actual independent historical retirement ACK.
     * Native stock ownership is not changed. Same UUID aliases remain held. */
    public static boolean pendingOwned(MinecraftServer s,UUID actor,UUID pokemon){
        if(CorrectedCaptureSpawnHost.pendingOwned(s,actor,pokemon))return true;
        var host=active(s);if(host==null||actor==null||pokemon==null||!s.method_18854())return false;
        for(var r:host.retained.values())if(r.observer!=null&&r.observer.pendingOwned()&&r.p.id.actor().equals(actor)&&r.p.id.pokemon().equals(pokemon))return true;
        return false;
    }
    public static synchronized boolean pendingOwned(Pokemon p){
        if(CorrectedCaptureSpawnHost.pendingOwned(p))return true;
        if(p==null||p.getUuid()==null)return false;
        for(var entry:ACTIVE.entrySet()){
            if(!entry.getKey().method_18854())continue;
            for(var r:entry.getValue().retained.values())if(r.observer!=null&&r.observer.pendingOwned()&&(r.pokemon==p||r.p.id.pokemon().equals(p.getUuid())))return true;
        }
        return false;
    }
    static boolean knownActor(MinecraftServer s,class_3222 a){
        var x=active(s);return x!=null&&a!=null&&s.method_18854()&&x.retained.values().stream().anyMatch(r->r.actor==a||r.p.id.actor().equals(a.method_5667()));
    }
    static boolean exactBound(MinecraftServer s,PokemonEntity e,ModeCaptureNativeObserver.Seat q){
        var x=active(s);if(x==null||e==null||q==null||!s.method_18854())return false;
        var r=x.retained.get(q.slot());return r!=null&&x.exactRetained(r,q,e);
    }
    static boolean retainedCaptureIdentity(MinecraftServer s,FiftyRegionalAdmission.Scope scope,ModeCaptureNativeSaveBoundary.Pending pending){
        var x=active(s);if(x==null||pending==null||!s.method_18854()||!x.scope.equals(scope)||!x.current(x.world.method_8510()))return false;
        var r=x.retained.get(pending.slot());if(r==null||r.observer==null)return false;
        var i=r.p.id;return i.generation()==pending.generation()&&i.entity().equals(pending.entity())&&i.pokemon().equals(pending.pokemon())&&i.actor().equals(pending.actor())&&i.session().equals(pending.session())&&i.reservation().equals(pending.reservation());
    }
    static boolean queueOnlineOwnedSave(MinecraftServer s,FiftyRegionalAdmission.Scope scope,ModeCaptureNativeSaveBoundary.Pending pending){
        var x=active(s);if(x==null||pending==null||!s.method_18854()||!x.scope.equals(scope)||!x.current(x.world.method_8510()))return false;
        var r=x.retained.get(pending.slot());return r!=null&&r.observer!=null&&r.observer.queueOnlineOwnedSave(pending);
    }
    static boolean retainedSaved(MinecraftServer s,FiftyRegionalAdmission.Scope scope,ModeCaptureNativeSaveBoundary.Pending pending){
        var x=active(s);if(x==null||pending==null||!s.method_18854()||!x.scope.equals(scope)||!x.current(x.world.method_8510()))return false;
        var r=x.retained.get(pending.slot());return r!=null&&r.observer!=null&&r.observer.savedCandidate(pending);
    }
    @Override public void close(){
        if(!server.method_18854())throw new IllegalStateException("server thread required");
        if(closed||!retained.isEmpty())return;closed=true;synchronized(ModeCaptureSpawnHost.class){if(ACTIVE.remove(server,this))Stage33PopulationModeFence.releaseV2(server,Stage33PopulationModeFence.Role.CAPTURE_ONLY,false);}
    }
    private void stopFence(){
        if(!server.method_18854())return;
        for(var x:retained.values()){fence(x);if(x.observer!=null)x.observer.stopFence();}
        // No removal, unlock, catchability write or alias reuse is attempted.
        // Uncatchable stock flag plus deny-only persistent marker remain.
        closed=true;synchronized(ModeCaptureSpawnHost.class){if(ACTIVE.remove(server,this))Stage33PopulationModeFence.releaseV2(server,Stage33PopulationModeFence.Role.CAPTURE_ONLY,true);}
    }
}
