package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.security.*;
import java.util.*;
import javax.crypto.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import origins.gustbreak.GustbreakInsertionCorrelation;
/** Optional ordinary-PvW sibling of the shared exact mode-v2 physical
 * stage33 ledger. Native stock Uncatchable remains; one actual add only.
 * No registration until explicit independently reviewed host, no default. */
public final class ModeOrdinarySpawnHost implements AutoCloseable{
 static final String PREPARE="SAFE_NATIVE_SPAWN_PREPARE",BOUND="EXACT_NATIVE_ADD_AND_LOAD";
 public static final String MARKER="origins_stage33_ordinary_mode_v2";
 private static final IdentityHashMap<MinecraftServer,ModeOrdinarySpawnHost> ACTIVE=new IdentityHashMap<>();
 private enum Hooks{NEW,INSTALLED,POISONED}private static Hooks hooks=Hooks.NEW;
 public interface Host{
   default FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return null;}
   default boolean noLegacyOrPilotNativeAuthority(MinecraftServer s,class_3218 w){return false;}
   default FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long tick){return null;}
   default byte[] stageReviewTag(FiftyRegionalAdmission.StageReview review){return null;}
   default long exactNextGeneration(MinecraftServer s,class_3218 w,String slot,long tick){return 0;}
   /** Actual opaque private regional token produced by exact native current observation. */
   default FiftyRegionalAdmission.Gate currentGate(MinecraftServer s,class_3218 w,class_3222 actor,String slot,long generation,long tick){return null;}
   /** Off-thread worker signs/stores native P; no native mutation. */
   default void observedPrepared(Prepared exact){}
   /** Read-only independent durable exact P/generation/UUIDs/current no alias conflict. */
   default ModeOrdinarySpawnAck.Seal preparedAck(MinecraftServer s,class_3218 w,Prepared exact,long tick){return null;}
   /** Worker retains immutable native B and commits independently. */
   default void observedBound(Bound exact){}
   /** True only if exact B receipt now independently durable. */
   default ModeOrdinarySpawnAck.Seal boundAck(MinecraftServer s,class_3218 w,Bound exact,long tick){return null;}
   /** Actual prior same-generation terminal and independently saved absence, never elapsed or unload. */
   default ModeOrdinarySpawnAck.RetirementSeal retiredAck(MinecraftServer s,class_3218 w,Bound exact,long tick){return null;}
   /** Does not remove entity/release identity; worker must fence uncertainty. */
   default void uncertain(Prepared exact){}
   /** Notification only, after independently proven retirement and native exact slot release. */
   default void retired(Prepared p,Bound b){}
 }
 public record Seal(byte[] nativeTag,byte[] regionalPayload,byte[] regionalTag){
   public Seal{nativeTag=nativeTag.clone();if(regionalPayload!=null)regionalPayload=regionalPayload.clone();if(regionalTag!=null)regionalTag=regionalTag.clone();}
   @Override public byte[] nativeTag(){return nativeTag.clone();}
   @Override public byte[] regionalPayload(){return regionalPayload==null?null:regionalPayload.clone();}
   @Override public byte[] regionalTag(){return regionalTag==null?null:regionalTag.clone();}
 }
 public static final class Prepared{
   private final FiftyRegionalAdmission.Scope scope;private final FiftyStage33Roster.Site site;private final long generation,now,day,planned;
   private final UUID entity,pokemon;private final ModeOrdinarySpawnAck.Identity identity;private final FiftyRegionalAdmission.Gate gate;
   private final byte[] stagePin,ledgerPin;private final Thread nativeThread;private Seal sealed;
   private Prepared(FiftyRegionalAdmission.Scope scope,FiftyStage33Roster.Site site,long generation,UUID entity,UUID pokemon,UUID actor,UUID session,
                    long now,long day,long planned,FiftyRegionalAdmission.Gate gate,byte[] stagePin,byte[] ledgerPin){
     this.scope=scope;this.site=site;this.generation=generation;this.entity=entity;this.pokemon=pokemon;this.now=now;this.day=day;this.planned=planned;
     this.gate=gate;this.stagePin=stagePin.clone();this.ledgerPin=ledgerPin.clone();nativeThread=Thread.currentThread();
     identity=new ModeOrdinarySpawnAck.Identity(scope,site.slot(),generation,entity,pokemon,actor,session);
   }
   public ModeOrdinarySpawnAck.Identity identity(){return identity;}
   public Map<String,Object> receiptScope(){return ModeCaptureNativeObserver.modeScope(scope);}
   public Map<String,Object> receiptFields(){
     var m=new TreeMap<String,Object>();m.put("slot",site.slot());m.put("generation",generation);m.put("entity",FiftyRegionalAdmission.hex(entity));m.put("pokemon",FiftyRegionalAdmission.hex(pokemon));
     m.put("now",now);m.put("day",day);m.put("planned",planned);m.put("species",site.species());m.put("realm",site.realm());m.put("level",site.level());m.put("region",site.region());m.put("witness",site.witness());
     return ModeOrdinarySpawnAck.modeFields(m);
   }
   public byte[] payload()throws GeneralSecurityException{
     return ModeOrdinarySpawnAck.payload(PREPARE,scope,receiptFields(),ModeCaptureSpawnProof.serial(gate.modeV2Payload()));
   }
   public String serial()throws GeneralSecurityException{return ModeCaptureSpawnProof.serial(payload());}
   private boolean allowed(SecretKey key)throws GeneralSecurityException{
     if(Thread.currentThread()==nativeThread||!ModeCaptureSpawnProof.key(key))return false;
     byte[] digest=MessageDigest.getInstance("SHA-256").digest(key.getEncoded());
     return !MessageDigest.isEqual(stagePin,digest)&&!MessageDigest.isEqual(ledgerPin,digest)&&gate.independentModeSigner(key);
   }
   public synchronized Seal seal(SecretKey nativeKey,SecretKey regionalKey)throws GeneralSecurityException{
      if(!allowed(nativeKey)||!allowed(regionalKey)||!ModeCaptureSpawnProof.distinct(nativeKey,regionalKey))throw new GeneralSecurityException("separate off-thread mode keys");
      byte[] regional=gate.modeV2Payload(),tag=gate.sealModeV2(regionalKey),n=ModeCaptureSpawnProof.mac(nativeKey,payload());
      if(sealed==null)sealed=new Seal(n,regional,tag);
      else if(!MessageDigest.isEqual(sealed.nativeTag,n)||!MessageDigest.isEqual(sealed.regionalTag,tag))throw new GeneralSecurityException("prepared mode evidence key changed");
      return sealed;
   }
 }
 public static final class Bound{
   private final Prepared original;private final long tick;private byte[] sealed;
   private Bound(Prepared p,long t){original=p;tick=t;}
   public ModeOrdinarySpawnAck.Identity identity(){return original.identity;}
   String preparedSerial()throws GeneralSecurityException{return original.serial();}
   public Map<String,Object> receiptScope(){return original.receiptScope();}
   public Map<String,Object> receiptFields(){var m=new TreeMap<>(original.receiptFields());m.remove("day");m.remove("planned");m.put("family",original.site.family());m.put("now",tick);m.put("event_tick",tick);return Collections.unmodifiableMap(m);}
   public byte[] payload(){return ModeOrdinarySpawnAck.payload(BOUND,original.scope,receiptFields(),null);}
   public String serial()throws GeneralSecurityException{return ModeCaptureSpawnProof.serial(payload());}
   public synchronized byte[] seal(SecretKey key)throws GeneralSecurityException{
      if(!original.allowed(key)||original.sealed==null||!MessageDigest.isEqual(original.sealed.nativeTag(),ModeCaptureSpawnProof.mac(key,original.payload())))
        throw new GeneralSecurityException("same independent ordinary native P key required");
      byte[] n=ModeCaptureSpawnProof.mac(key,payload());if(sealed==null)sealed=n.clone();else if(!MessageDigest.isEqual(sealed,n))throw new GeneralSecurityException("bound evidence key changed");return sealed.clone();
   }
 }
 private record Pending(Prepared p,class_3222 actor,class_7822 session,class_2535 connection,PokemonEntity entity,Pokemon pokemon){}
 private record Retained(Pending pending,Bound bound){}
 private final MinecraftServer server;private final class_3218 world;private final Host host;private final FiftyRegionalAdmission.Scope scope;
 private final SecretKey stageKey,ledgerKey;private final byte[] stagePin,ledgerPin;private final FiftyStage33NativeInventory.Witness files;private final Field connectionField;
 private final Map<String,Pending> awaiting=new LinkedHashMap<>(),fenced=new LinkedHashMap<>();private final Map<String,Retained> awaitingB=new LinkedHashMap<>(),boundOriginals=new LinkedHashMap<>();
 private final GustbreakInsertionCorrelation correlation=new GustbreakInsertionCorrelation();private Pending attempting;private boolean closed,reading;
 private ModeOrdinarySpawnHost(MinecraftServer s,class_3218 w,Host h,FiftyRegionalAdmission.Scope scope,SecretKey key,SecretKey ledger,FiftyStage33NativeInventory.Witness files,Field f)throws GeneralSecurityException{
   server=s;world=w;host=h;this.scope=scope;stageKey=key;ledgerKey=ledger;stagePin=MessageDigest.getInstance("SHA-256").digest(key.getEncoded());ledgerPin=MessageDigest.getInstance("SHA-256").digest(ledger.getEncoded());this.files=files;connectionField=f;
 }
 private static synchronized ModeOrdinarySpawnHost active(MinecraftServer s){return ACTIVE.get(s);}
 public static synchronized ModeOrdinarySpawnHost arm(boolean requested,MinecraftServer s,class_3218 w,Host h,SecretKey stageKey,SecretKey ledgerKey,FiftyStage33NativeInventory.Witness files){
   if(!requested||h==null||!ModeCaptureSpawnProof.distinct(stageKey,ledgerKey)||files==null||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!ModeOrdinaryFirstEngagementHost.transformed()||ACTIVE.containsKey(s)||hooks==Hooks.POISONED)return null;
   boolean armed=false,claimed=false;
   try{
     var scope=h.independentlyReviewedScope(s,w);if(scope==null||!scope.exact()||!nativeJar())return null;
     if(FiftyFirstEngagementHost.legacyArmed(s)||FiftyNativeBattleBridge.legacyArmed(s)||!Stage33PopulationModeFence.claimV2(s,scope,Stage33PopulationModeFence.Role.ORDINARY_PVW))return null;claimed=true;
     var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
     var x=new ModeOrdinarySpawnHost(s,w,h,scope,stageKey,ledgerKey,files,f);if(!x.current(w.method_8510()))return null;
     if(hooks==Hooks.NEW){
       hooks=Hooks.POISONED;
       ServerEntityEvents.ENTITY_LOAD.register((e,world)->{var live=active(world.method_8503());if(live!=null)live.loaded(e,world);});
       ServerEntityEvents.ENTITY_UNLOAD.register((e,world)->{var live=active(world.method_8503());if(live!=null)live.correlation.unloaded(world,e);});
       ServerTickEvents.END_WORLD_TICK.register(world->{var live=active(world.method_8503());if(live!=null&&live.world==world)live.pump();});
       ServerLifecycleEvents.SERVER_STOPPING.register(server->{var live=active(server);if(live!=null)live.stopFence();});
       hooks=Hooks.INSTALLED;
     }
     ACTIVE.put(s,x);armed=true;return x;
   }catch(Exception|LinkageError refused){return null;}finally{if(!armed&&claimed)Stage33PopulationModeFence.releaseV2(s,Stage33PopulationModeFence.Role.ORDINARY_PVW,false);}
 }
 private static boolean nativeJar()throws Exception{
   var path=java.nio.file.Path.of(PokemonProperties.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
   if(!java.nio.file.Files.isRegularFile(path))return false;
   var sha=MessageDigest.getInstance("SHA-256");
   try(var in=new DigestInputStream(java.nio.file.Files.newInputStream(path),sha)){in.transferTo(java.io.OutputStream.nullOutputStream());}
   if(!HexFormat.of().formatHex(sha.digest()).equals("77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978"))return false;
   for(var cls:new Class<?>[]{PokemonEntity.class,Pokemon.class,PokemonSpecies.class})if(!path.equals(java.nio.file.Path.of(cls.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath()))return false;
   return true;
 }
 private boolean current(long t){
   try{var r=host.currentStageReview(server,world,t);return !closed&&ModeOrdinaryFirstEngagementHost.transformed()&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()&&scope.equals(host.independentlyReviewedScope(server,world))
     &&host.noLegacyOrPilotNativeAuthority(server,world)&&r!=null&&FiftyRegionalAdmission.trustedStage(server,world,scope,r,host.stageReviewTag(r),stageKey,files,t)&&r.equals(host.currentStageReview(server,world,t));
   }catch(Exception|LinkageError e){return false;}
 }
 private boolean actor(Pending x,long tick){
   try{var a=x.actor;return a.field_13987!=null&&connectionField.get(a.field_13987)==x.connection&&FiftyRegionalAdmission.actor(server,world,a,x.session,x.connection)
     &&FiftyRegionalAdmission.onSite(world,a,x.p.site)&&current(tick);
   }catch(ReflectiveOperationException|RuntimeException|LinkageError e){return false;}
 }
 private boolean original(Pending x,boolean added){
   var p=x.p;var e=x.entity;var m=x.pokemon;
   return e.getPokemon()==m&&e.method_37908()==world&&p.entity.equals(e.method_5667())&&p.pokemon.equals(m.getUuid())
     &&(added?world.method_14190(p.entity)==e:world.method_14190(p.entity)==null)&&m.getSpecies()!=null&&m.getSpecies().getResourceIdentifier()!=null
     &&PokemonSpecies.getByIdentifier(m.getSpecies().getResourceIdentifier())==m.getSpecies()&&p.site.species().equals(m.getSpecies().getResourceIdentifier().toString())
     &&m.getForm()==m.getSpecies().getStandardForm()&&m.getLevel()==p.site.level()&&m.getCurrentHealth()>0&&e.method_5805()&&!e.method_31481()&&!m.isBattleClone()&&!e.isBattleClone()
     &&e.getBattleId()==null&&!e.isBattling()&&m.isUncatchable()&&m.getOwnerUUID()==null&&m.getStoreCoordinates()!=null&&m.getStoreCoordinates().get()==null&&m.getOriginalTrainer()==null&&m.getOriginalTrainerType()==OriginalTrainerType.NONE&&e.method_5752().contains(MARKER)
     &&Math.abs(e.method_23317()-p.site.bx()-.5)<=.125&&Math.abs(e.method_23318()-p.site.by())<=.125&&Math.abs(e.method_23321()-p.site.bz()-.5)<=.125
     &&(!"F030".equals(p.site.family())||e.canFly()&&!e.canWalk());
 }
 private boolean landing(Pending x,boolean added){
   var s=x.p.site;var b=FiftyNativeBedGeometry.exact(s.slot());if(b==null)return false;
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
      &&world.method_8333(x.entity,players,e->e instanceof class_3222&&e.method_5805()).isEmpty()
      &&aliases(x,added);
 }
 private boolean aliases(Pending x,boolean added){
   int count=0;boolean saw=false;
   for(var d:server.method_3738())for(var e:d.method_27909()){
     if(++count>8192)return false;
     if(e==x.entity){if(!added||saw)return false;saw=true;continue;}
     if(x.p.entity.equals(e.method_5667())||x.p.pokemon.equals(e.method_5667()))return false;
     if(e instanceof PokemonEntity p){var m=p.getPokemon();if(m==null||x.p.entity.equals(m.getUuid())||x.p.pokemon.equals(m.getUuid()))return false;}
   }
   return saw==added;
 }
 /** Native-thread exact in-flight/retained identity fence, including same UUID
  * different-object aliases. Never claim an arbitrary ordinary wild Pokémon. */
 static boolean knownNative(MinecraftServer server,PokemonEntity entity){
   if(entity==null||server==null||!server.method_18854())return false;
   if(entity.method_5752().contains(MARKER))return true;
   var x=active(server);if(x==null)return false;
   if(x.attempting!=null&&matches(x.attempting,entity))return true;
   for(var p:x.awaiting.values())if(matches(p,entity))return true;
   for(var p:x.fenced.values())if(matches(p,entity))return true;
   for(var p:x.awaitingB.values())if(matches(p.pending,entity))return true;
   for(var p:x.boundOriginals.values())if(matches(p.pending,entity))return true;
   return false;
 }
 private static boolean matches(Pending p,PokemonEntity e){
   var m=e.getPokemon();return p.entity==e||p.p.entity.equals(e.method_5667())||p.p.pokemon.equals(e.method_5667())
     ||m!=null&&(p.p.entity.equals(m.getUuid())||p.p.pokemon.equals(m.getUuid()));
 }
 /** Exact actual B token retained only after independent durable ACK. Native
  * caller still must revalidate durable ledger and current stock identity. */
 static ModeOrdinaryFirstEngagementHost.ManagedSeat knownBound(MinecraftServer s,PokemonEntity e){
   var x=active(s);if(x==null||e==null||!s.method_18854())return null;
   for(var p:x.boundOriginals.values())if(p.pending.entity==e&&p.pending.pokemon==e.getPokemon()&&x.world.method_14190(e.method_5667())==e
       &&p.pending.p.entity.equals(e.method_5667())&&p.pending.p.pokemon.equals(e.getPokemon().getUuid())){
       try{var b=p.bound;String serial=b.serial();if(!Stage33PopulationModeFence.exactV2(s,p.pending.p.identity.shared()))return null;
          return new ModeOrdinaryFirstEngagementHost.ManagedSeat(x.scope,p.pending.p.site.slot(),p.pending.p.generation,e,p.pending.pokemon,serial);}
       catch(GeneralSecurityException denied){return null;}
   }return null;
 }
 static boolean retainedIdentity(MinecraftServer s,FiftyRegionalAdmission.Scope sc,String slot,long generation,UUID entity,UUID pokemon){
   var x=active(s);if(x==null||!s.method_18854()||!x.scope.equals(sc))return false;
   var r=x.boundOriginals.get(slot);return r!=null&&r.pending.p.generation==generation&&r.pending.p.entity.equals(entity)&&r.pending.p.pokemon.equals(pokemon)
       &&Stage33PopulationModeFence.exactV2(s,r.pending.p.identity.shared());
 }
 static boolean retainedExact(MinecraftServer s,PokemonEntity e,Pokemon original,FiftyRegionalAdmission.Scope sc,String slot,long generation){
   var x=active(s);if(x==null||e==null||original==null||!s.method_18854()||!x.scope.equals(sc))return false;
   var r=x.boundOriginals.get(slot);
   return r!=null&&r.pending.entity==e&&r.pending.pokemon==original&&e.getPokemon()==original&&r.pending.p.generation==generation
       &&e.method_5752().contains(MARKER)&&Stage33PopulationModeFence.exactV2(s,r.pending.p.identity.shared());
 }
 public boolean prepare(class_3222 a,String slot,int delay){
   if(closed||reading||a==null||!server.method_18854()||delay<6||delay>24||awaiting.containsKey(slot)||awaitingB.containsKey(slot)||fenced.containsKey(slot)||awaiting.size()+awaitingB.size()+fenced.size()>=50)return false;
   reading=true;
   try{
     long t=world.method_8510();var site=FiftyStage33Roster.exact(slot);if(site==null||t<0||t>Long.MAX_VALUE-40||!current(t)||a.field_13987==null||ModeCaptureSpawnHost.knownActor(server,a))return false;
     var session=a.method_45163();var conn=(class_2535)connectionField.get(a.field_13987);long gen=host.exactNextGeneration(server,world,slot,t);
     if(gen<=0||!FiftyRegionalAdmission.actor(server,world,a,session,conn)||!FiftyRegionalAdmission.onSite(world,a,site))return false;
     var former=boundOriginals.get(slot);
     if(former!=null&&(gen<=former.pending.p.generation||!durableRetired(former,t)||!aliases(former.pending,false)))return false;
     for(var x:awaiting.values())if(x.actor==a||x.session==session)return false;
     for(var x:awaitingB.values())if(x.pending.actor==a||x.pending.session==session)return false;
     var gate=host.currentGate(server,world,a,slot,gen,t);if(gate==null||!gate.exact(scope,slot,gen,PREPARE,a.method_5667(),session.comp_1085(),t))return false;
     var e=PokemonProperties.Companion.parse(site.species()+" level="+site.level()+" uncatchable").createEntity(world);var m=e.getPokemon();
     if(m==null||!FiftyRegionalAdmission.real(e.method_5667())||!FiftyRegionalAdmission.real(m.getUuid())||!e.method_5780(MARKER))return false;
     e.method_5814(site.bx()+.5,site.by(),site.bz()+.5);long day=Math.floorMod(world.method_8532(),24000L);
     var p=new Prepared(scope,site,gen,e.method_5667(),m.getUuid(),a.method_5667(),session.comp_1085(),t,day,t+delay,gate,stagePin,ledgerPin);
     var x=new Pending(p,a,session,conn,e,m);
     if(!p.identity.valid()||!actor(x,t)||!original(x,false)||!landing(x,false)||host.exactNextGeneration(server,world,slot,t)!=gen)return false;
     for(var other:awaiting.values())if(sameAlias(p,other.p))return false;
     for(var other:awaitingB.values())if(sameAlias(p,other.pending.p))return false;
     if(former!=null){if(!Stage33PopulationModeFence.retireV2(server,former.pending.p.identity.shared()))return false;boundOriginals.remove(slot);try{host.retired(former.pending.p,former.bound);}catch(RuntimeException|LinkageError ignored){}}
     if(!Stage33PopulationModeFence.reserveV2(server,p.identity.shared()))return false;
     awaiting.put(slot,x);try{host.observedPrepared(p);}catch(RuntimeException|LinkageError refused){awaiting.remove(slot);fence(x);return false;}
     return true;
   }catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return false;}
   finally{reading=false;}
 }
 private static boolean sameAlias(Prepared a,Prepared b){return a.entity.equals(b.entity)||a.entity.equals(b.pokemon)||a.pokemon.equals(b.entity)||a.pokemon.equals(b.pokemon);}
 enum Due{WAIT,ATTEMPT,FENCE}
 static Due due(long now,long target,boolean durable){if(now<0||target<0||now>target)return Due.FENCE;return now<target?Due.WAIT:durable?Due.ATTEMPT:Due.FENCE;}
 private void fence(Pending x){fenced.put(x.p.site.slot(),x);try{host.uncertain(x.p);}catch(RuntimeException|LinkageError ignored){}}
 private boolean durablePrepared(Pending x,long t){
   try{var a=host.preparedAck(server,world,x.p,t);return a!=null&&Stage33PopulationModeFence.exactV2(server,x.p.identity.shared())&&a.exact(x.p.identity,"PENDING",x.p.serial(),null,t,ledgerKey);}catch(Exception|LinkageError denied){return false;}
 }
 private boolean durableBound(Retained x,long t){
   try{var a=host.boundAck(server,world,x.bound,t);var p=x.pending.p;return a!=null&&Stage33PopulationModeFence.exactV2(server,p.identity.shared())&&a.exact(p.identity,"BOUND",p.serial(),x.bound.serial(),t,ledgerKey);}catch(Exception|LinkageError denied){return false;}
 }
 private boolean durableRetired(Retained x,long t){
   try{var a=host.retiredAck(server,world,x.bound,t);var p=x.pending.p;
       return a!=null&&Stage33PopulationModeFence.exactV2(server,p.identity.shared())&&a.exact(p.identity,x.bound.serial(),t,ledgerKey);}
   catch(Exception|LinkageError denied){return false;}
 }
 private void loaded(class_1297 e,class_3218 w){if(attempting==null||!server.method_18854()||!(e instanceof PokemonEntity p))return;var m=p.getPokemon();correlation.loaded(w,p,m,p.method_5667(),m==null?null:m.getUuid(),w.method_8510());}
 private void pump(){
   if(closed||reading||!server.method_18854())return;reading=true;
   try{
     long t=world.method_8510();
     for(var q:new ArrayList<>(awaiting.entrySet())){
       var x=q.getValue();var p=x.p;boolean ready=durablePrepared(x,t);var due=due(t,p.planned,ready);
       if(due==Due.WAIT){if(actor(x,t)&&original(x,false))continue;due=Due.FENCE;}
       awaiting.remove(q.getKey()); // permanently one native attempt, never reinsert same P
       if(due==Due.ATTEMPT){var gate=host.currentGate(server,world,x.actor,p.site.slot(),p.generation,t);
         if(gate!=null&&gate.exact(scope,p.site.slot(),p.generation,PREPARE,x.actor.method_5667(),x.session.comp_1085(),t)&&actor(x,t)&&original(x,false)&&landing(x,false)&&durablePrepared(x,t)){
           var frame=new GustbreakInsertionCorrelation.Expected(world,x.entity,x.pokemon,p.entity,p.pokemon,t);attempting=x;
           try{if(correlation.begin(frame)){
              boolean added=world.method_18768(x.entity);
              boolean good=added&&world.method_8510()==t&&actor(x,t)&&original(x,true)&&landing(x,true)&&durablePrepared(x,t);
              if(correlation.finish(frame,added,good)){var b=new Bound(p,t);awaitingB.put(q.getKey(),new Retained(x,b));try{host.observedBound(b);}catch(RuntimeException|LinkageError ignored){}continue;}
           }}catch(RuntimeException|LinkageError denied){}finally{correlation.finish(frame,false,false);attempting=null;}
         }
       }
       fence(x);
     }
     // A genuinely retired ordinary original releases the same physical
     // V2 slot for either next mode, even if no ordinary prepare is requested.
     for(var q:new ArrayList<>(boundOriginals.entrySet())){
       var x=q.getValue();
       if(durableRetired(x,t)&&aliases(x.pending,false)
           &&Stage33PopulationModeFence.retireV2(server,x.pending.p.identity.shared())){boundOriginals.remove(q.getKey());try{host.retired(x.pending.p,x.bound);}catch(RuntimeException|LinkageError ignored){}}
     }
     for(var q:new ArrayList<>(awaitingB.entrySet())){
       var x=q.getValue();if(durableBound(x,t)){awaitingB.remove(q.getKey());boundOriginals.put(q.getKey(),x);continue;}
       if(t-x.bound.tick>1200||t<x.bound.tick||!current(t)){awaitingB.remove(q.getKey());fence(x.pending);continue;}
       try{host.observedBound(x.bound);}catch(RuntimeException|LinkageError ignored){} // same opaque B only; no add repeat
     }
   }catch(RuntimeException|LinkageError unavailable){/* pending remains held */}finally{reading=false;}
 }
 @Override public void close(){
   if(!server.method_18854())throw new IllegalStateException("server thread required");
   if(closed||!awaiting.isEmpty()||!awaitingB.isEmpty()||!fenced.isEmpty()||!boundOriginals.isEmpty())return;
   closed=true;synchronized(ModeOrdinarySpawnHost.class){if(ACTIVE.remove(server,this))Stage33PopulationModeFence.releaseV2(server,Stage33PopulationModeFence.Role.ORDINARY_PVW,false);}
 }
 private void stopFence(){
   if(!server.method_18854()||closed)return;closed=true;
   for(var x:awaiting.values())fence(x);for(var x:awaitingB.values())fence(x.pending);
   synchronized(ModeOrdinarySpawnHost.class){if(ACTIVE.remove(server,this))Stage33PopulationModeFence.releaseV2(server,Stage33PopulationModeFence.Role.ORDINARY_PVW,true);}
 }
}
