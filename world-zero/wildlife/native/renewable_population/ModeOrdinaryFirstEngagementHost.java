package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.security.*;
import java.util.*;
import javax.crypto.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
/** Exact managed target first challenge. Ordinary unmanaged stock challenges transparent.
 * A real first packet may reserve only; an independently durable ack permits one
 * subsequent actual packet. No synthetic replay, force battle or default mount. */
public final class ModeOrdinaryFirstEngagementHost implements AutoCloseable{
 static final String CLAIM="FIRST_NATIVE_ENGAGEMENT",IDLE="NATIVE_ORIGINAL_STILL_ALIVE_IDLE";
 public interface GateMounted{}
 private static final IdentityHashMap<MinecraftServer,ModeOrdinaryFirstEngagementHost> ACTIVE=new IdentityHashMap<>();
 private enum Hooks{NEW,INSTALLED,POISONED}private static Hooks hooks=Hooks.NEW;
 public record ManagedSeat(FiftyRegionalAdmission.Scope scope,String slot,long generation,PokemonEntity entity,Pokemon original,String durableBSerial){}
 public interface Host {
   default FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return null;}
   default boolean noLegacyOrPilotNativeAuthority(MinecraftServer s,class_3218 w){return false;}
   default FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return null;}
   default byte[] stageReviewTag(FiftyRegionalAdmission.StageReview r){return null;}
   /** Independently recognized previously managed exact original. Null only for positively unmanaged targets. */
   default ManagedSeat managed(MinecraftServer s,class_3218 w,PokemonEntity e,long t){return null;}
   default boolean durableBoundOriginal(MinecraftServer s,class_3218 w,ManagedSeat seat,long t){return false;}
   default FiftyRegionalAdmission.Gate currentGate(MinecraftServer s,class_3218 w,class_3222 a,String slot,long generation,long t){return null;}
   default void observedReservation(Claim claim){}
   default boolean durableReservation(MinecraftServer s,class_3218 w,Claim claim,long t){return false;}
   default boolean acceptedBattleRecorded(MinecraftServer s,class_3218 w,Claim claim,long t){return false;}
   /** Independently genuine actual native challenge rejection, not elapsed or missing registry. */
   default boolean nativeChallengeRejected(MinecraftServer s,class_3218 w,Claim claim,long t){return false;}
   default void observedExpired(Expired idle){}
   default boolean expiredReleaseRecorded(MinecraftServer s,class_3218 w,Expired idle,long t){return false;}
   default void retainedUncertain(Claim claim){}
 }
 public record Seal(byte[] nativeTag,byte[] regionalPayload,byte[] regionalTag){}
 public static final class Claim{
   private final ManagedSeat seat;private final UUID actor,session,lead,entityId,pokemonId;private final long tick;private final FiftyRegionalAdmission.Gate gate;private final byte[] stagePin;private Seal sealed;
   private Claim(ManagedSeat s,UUID a,UUID b,UUID lead,long tick,FiftyRegionalAdmission.Gate g,byte[] pin){seat=s;actor=a;session=b;this.lead=lead;entityId=s.entity().method_5667();pokemonId=s.original().getUuid();this.tick=tick;gate=g;stagePin=pin.clone();}
   public Map<String,Object> receiptScope(){return ModeCaptureNativeObserver.modeScope(seat.scope());}
   public Map<String,Object> receiptFields(){return fields(this,tick,false);}
   public byte[] payload()throws GeneralSecurityException{
     return ModeOrdinarySpawnAck.payload(CLAIM,seat.scope(),receiptFields(),ModeCaptureSpawnProof.serial(gate.modeV2Payload()));
   }
   public String serial()throws GeneralSecurityException{return ModeCaptureSpawnProof.serial(payload());}

   public synchronized Seal seal(SecretKey nativeKey,SecretKey regionalKey)throws GeneralSecurityException{
     if(!ModeCaptureSpawnProof.distinct(nativeKey,regionalKey)||!gate.independentModeSigner(nativeKey)||!gate.independentModeSigner(regionalKey)||MessageDigest.isEqual(stagePin,MessageDigest.getInstance("SHA-256").digest(regionalKey.getEncoded())))throw new GeneralSecurityException("independent native and regional signers");
     var payload=gate.modeV2Payload();var rt=gate.sealModeV2(regionalKey);var nt=sign(CLAIM,receiptScope(),receiptFields(),FiftyStage33NativeInventory.sha(payload),nativeKey,stagePin);
     if(sealed==null)sealed=new Seal(nt.clone(),payload.clone(),rt.clone());else if(!MessageDigest.isEqual(sealed.nativeTag(),nt)||!MessageDigest.isEqual(sealed.regionalTag(),rt))throw new GeneralSecurityException("claim signer changed");
     return new Seal(sealed.nativeTag().clone(),sealed.regionalPayload().clone(),sealed.regionalTag().clone());
   }
   public String slot(){return seat.slot();}public long generation(){return seat.generation();}
 }
 public static final class Expired{
   private final Claim claim;private final long tick;private byte[] sealed;
   private Expired(Claim c,long t){claim=c;tick=t;}
   Claim claim(){return claim;}
   public Map<String,Object> receiptScope(){return claim.receiptScope();}
   public Map<String,Object> receiptFields(){return fields(claim,tick,true);}
   public synchronized byte[] seal(SecretKey key)throws GeneralSecurityException{
     var tag=sign(IDLE,receiptScope(),receiptFields(),null,key,claim.stagePin);if(sealed==null)sealed=tag.clone();else if(!MessageDigest.isEqual(sealed,tag))throw new GeneralSecurityException("idle signer changed");return sealed.clone();
   }
 }
 private static Map<String,Object> fields(Claim c,long tick,boolean expired){
   var h=FiftyStage33Roster.exact(c.seat.slot());var f=new TreeMap<String,Object>();f.put("slot",h.slot());f.put("generation",c.seat.generation());f.put("entity",FiftyRegionalAdmission.hex(c.entityId));f.put("pokemon",FiftyRegionalAdmission.hex(c.pokemonId));
   f.put("now",tick);f.put("family",h.family());f.put("species",h.species());f.put("realm",h.realm());f.put("level",h.level());f.put("region",h.region());f.put("witness",h.witness());f.put("actor",FiftyRegionalAdmission.hex(c.actor));f.put("session",FiftyRegionalAdmission.hex(c.session));if(expired){f.put("battle",null);f.put("reason","EXPIRED_IDLE");}
   return ModeOrdinarySpawnAck.modeFields(f);
 }
 private static byte[] sign(String kind,Map<String,Object> scope,Map<String,Object> fields,String gate,SecretKey k,byte[] stagePin)throws GeneralSecurityException{
   if(k==null||!"HmacSHA256".equals(k.getAlgorithm())||k.getEncoded()==null||k.getEncoded().length!=32||MessageDigest.isEqual(stagePin,MessageDigest.getInstance("SHA-256").digest(k.getEncoded())))throw new GeneralSecurityException("independent native signer");
   var m=Mac.getInstance("HmacSHA256");m.init(k);return m.doFinal(FiftyRegionalAdmission.canonical(Arrays.asList(ModeCaptureSpawnProof.NATIVE,kind,scope,fields,gate,null)));
 }
 private record Wait(Claim claim,boolean permitted,BattleChallengePacket permittedPacket,long permittedTick,boolean rejected,boolean notified){}
 private final MinecraftServer server;private final class_3218 world;private final Host host;private final FiftyRegionalAdmission.Scope scope;private final SecretKey stageKey;private final byte[] stagePin;private final FiftyStage33NativeInventory.Witness files;private final Field connection;
 private final Map<String,Wait> pending=new LinkedHashMap<>();private final Map<String,Expired> releasing=new LinkedHashMap<>();private boolean closed,reading;
 private ModeOrdinaryFirstEngagementHost(MinecraftServer s,class_3218 w,Host h,FiftyRegionalAdmission.Scope scope,SecretKey key,FiftyStage33NativeInventory.Witness files,Field f)throws GeneralSecurityException{server=s;world=w;host=h;this.scope=scope;stageKey=key;stagePin=MessageDigest.getInstance("SHA-256").digest(key.getEncoded());this.files=files;connection=f;}
 private static synchronized ModeOrdinaryFirstEngagementHost active(MinecraftServer s){return ACTIVE.get(s);}
 static boolean transformed(){return GateMounted.class.isAssignableFrom(com.cobblemon.mod.common.net.serverhandling.ChallengeHandler.class);}
 static boolean busyActor(MinecraftServer s,class_3222 a){
   var x=active(s);return x!=null&&a!=null&&s.method_18854()&&(x.pending.values().stream().anyMatch(p->p.claim.actor.equals(a.method_5667()))||x.releasing.values().stream().anyMatch(p->p.claim.actor.equals(a.method_5667())));
 }
 static boolean permittedNative(MinecraftServer s,class_3222 a,PokemonEntity e,UUID session,String slot,long generation,UUID lead,String durableEngagementSerial,long tick){
   var x=active(s);if(x==null||a==null||e==null||!s.method_18854()||!x.current(tick))return false;
   try{
     var w=x.pending.get(slot);return w!=null&&w.permitted&&w.permittedTick==tick&&!w.rejected&&w.claim.seat.generation()==generation
         &&w.claim.seat.entity()==e&&w.claim.seat.original()==e.getPokemon()&&w.claim.actor.equals(a.method_5667())
         &&w.claim.session.equals(session)&&w.claim.lead.equals(lead)&&w.claim.serial().equals(durableEngagementSerial)
         &&x.host.durableReservation(s,x.world,w.claim,tick);
   }catch(GeneralSecurityException|RuntimeException|LinkageError denied){return false;}
 }

 /** Actual private already-permitted one repeated native packet only. */
 static ModeOrdinaryNativeBattleBridge.Seat currentPermittedSeat(MinecraftServer server,class_3222 actor,PokemonEntity original,long tick){
   var x=active(server);if(x==null||actor==null||original==null||!server.method_18854()||!x.current(tick))return null;
   try{
    var session=actor.method_45163();if(session==null)return null;
    for(var w:x.pending.values()){
     var c=w.claim;var m=c.seat;if(!w.permitted||w.rejected||w.permittedTick!=tick||m.entity()!=original||m.original()!=original.getPokemon()
       ||!c.actor.equals(actor.method_5667())||!c.session.equals(session.comp_1085())||!x.host.durableReservation(server,x.world,c,tick))continue;
     int level=c.gate.issuedLevel();String realm=c.gate.issuedRealm();
     return new ModeOrdinaryNativeBattleBridge.Seat(x.scope,m.slot(),m.generation(),c.entityId,c.pokemonId,c.actor,c.session,realm,level,c,c.serial(),m.original(),session);
    }
   }catch(Exception|LinkageError denied){return null;}
   return null;
 }
 public static synchronized ModeOrdinaryFirstEngagementHost arm(boolean requested,MinecraftServer s,class_3218 w,Host h,SecretKey key,FiftyStage33NativeInventory.Witness files){
   if(!requested||h==null||key==null||files==null||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!transformed()||ACTIVE.containsKey(s)||hooks==Hooks.POISONED)return null;
   try{
     var sc=h.independentlyReviewedScope(s,w);if(sc==null||!sc.exact()||!nativeJar())return null;
     var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
     var out=new ModeOrdinaryFirstEngagementHost(s,w,h,sc,key,files,f);if(!out.current(w.method_8510()))return null;
     if(hooks==Hooks.NEW){hooks=Hooks.POISONED;ServerTickEvents.END_WORLD_TICK.register(world->{var x=active(world.method_8503());if(x!=null&&x.world==world)x.pump();});ServerLifecycleEvents.SERVER_STOPPING.register(server->{var x=active(server);if(x!=null)x.close();});hooks=Hooks.INSTALLED;}
     ACTIVE.put(s,out);return out;
   }catch(Exception|LinkageError denied){return null;}
 }
 private static boolean nativeJar()throws Exception{
   var path=java.nio.file.Path.of(com.cobblemon.mod.common.net.serverhandling.ChallengeHandler.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
   if(!java.nio.file.Files.isRegularFile(path))return false;
   var sha=MessageDigest.getInstance("SHA-256");try(var in=new DigestInputStream(java.nio.file.Files.newInputStream(path),sha)){in.transferTo(java.io.OutputStream.nullOutputStream());}
   return HexFormat.of().formatHex(sha.digest()).equals("77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978")&&path.equals(java.nio.file.Path.of(BattleChallengePacket.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath());
 }
 private boolean current(long t){
   try{var r=host.currentStageReview(server,world,t);return !closed&&transformed()&&FiftyRegionalAdmission.runtime(server,world)&&scope.equals(host.independentlyReviewedScope(server,world))&&host.noLegacyOrPilotNativeAuthority(server,world)&&r!=null&&FiftyRegionalAdmission.trustedStage(server,world,scope,r,host.stageReviewTag(r),stageKey,files,t)&&r.equals(host.currentStageReview(server,world,t));}
   catch(Exception|LinkageError denied){return false;}
 }
 private boolean exact(ManagedSeat s,PokemonEntity e){
   if(s==null||!scope.equals(s.scope())||s.entity()!=e||s.generation()<=0||!FiftyRegionalAdmission.digest(s.durableBSerial()))return false;
   var h=FiftyStage33Roster.exact(s.slot());var p=s.original();
   return h!=null&&p!=null&&e.getPokemon()==p&&world.method_14190(e.method_5667())==e&&e.method_37908()==world&&e.method_5805()&&!e.method_31481()&&p.getCurrentHealth()>0
     &&e.method_5752().contains(ModeOrdinarySpawnHost.MARKER)&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.getStoreCoordinates()!=null&&p.getStoreCoordinates().get()==null&&p.isUncatchable()&&!e.isBattleClone()&&!p.isBattleClone()
     &&p.getSpecies()!=null&&p.getSpecies().getResourceIdentifier()!=null&&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()&&p.getForm()==p.getSpecies().getStandardForm()&&h.species().equals(p.getSpecies().getResourceIdentifier().toString())&&h.level()==p.getLevel()
     &&Math.abs(e.method_23317()-h.bx()-.5)<=8&&Math.abs(e.method_23318()-h.by())<=4&&Math.abs(e.method_23321()-h.bz()-.5)<=8;
 }
 private static boolean idle(PokemonEntity e){return e.getBattleId()==null&&!e.isBattling();}
 static boolean timely(long start,long now){return start>=0&&now>=start&&now-start<60;}
 static boolean busyNative(MinecraftServer s,PokemonEntity e){
   var x=active(s);return x!=null&&e!=null&&s.method_18854()&&(x.pending.values().stream().anyMatch(v->v.claim.seat.entity()==e)||x.releasing.values().stream().anyMatch(v->v.claim.seat.entity()==e));
 }
 /** True means exact managed packet must be withheld. Unmanaged/disabled transparent. */
 public static boolean withhold(BattleChallengePacket packet,MinecraftServer s,class_3222 a){
   if(packet==null||a==null||s==null||!s.method_18854())return false;
   var raw=a.method_37908().method_8469(packet.getTargetedEntityId());
   if(!(raw instanceof PokemonEntity e)||!ModeOrdinarySpawnHost.knownNative(s,e))return false;
   var x=active(s);
   // Marker is deny-only on restart or any missing native gate. No
   // ordinary stock challenge through a held v2 original.
   return x==null||!FiftyPreChallengeIngress.nativeStack()||x.challenge(packet,a);
 }
 private boolean challenge(BattleChallengePacket packet,class_3222 a){
   if(closed||reading||!server.method_18854()||a.method_37908()!=world)return true;
   var raw=world.method_8469(packet.getTargetedEntityId());if(!(raw instanceof PokemonEntity e))return false;
   long t=world.method_8510();ManagedSeat s;
   try{s=host.managed(server,world,e,t);}catch(RuntimeException|LinkageError denied){return ModeOrdinarySpawnHost.knownNative(server,e)||pending.values().stream().anyMatch(x->x.claim.seat.entity()==e);}
   if(s==null)return ModeOrdinarySpawnHost.knownNative(server,e)||pending.values().stream().anyMatch(x->x.claim.seat.entity()==e)||releasing.values().stream().anyMatch(x->x.claim.seat.entity()==e); // previously known managed target remains held
   reading=true;
   try{
     var nativeKnown=ModeOrdinarySpawnHost.knownBound(server,e);if(nativeKnown==null||!nativeKnown.equals(s))return true;
     if(!current(t)||!ModeOrdinaryNativeBattleBridge.ready(server,scope)||origins.qa.lifecycle.Stage33OwnerFreezeHooks.frozen(a)||ModeCaptureSpawnHost.knownActor(server,a)||!exact(s,e)||!idle(e)||!host.durableBoundOriginal(server,world,s,t)||e.method_35057()!=null||a.field_13987==null)return true;
     var session=a.method_45163();var channel=(class_2535)connection.get(a.field_13987);var h=FiftyStage33Roster.exact(s.slot());
     if(!FiftyRegionalAdmission.actor(server,world,a,session,channel)||!FiftyRegionalAdmission.onSite(world,a,h))return true;
     var lead=PlayerExtensionsKt.party(a).get(packet.getSelectedPokemonId());
     if(lead==null||lead.isBattleClone()||lead.getCurrentHealth()<1||!a.method_5667().equals(lead.getOwnerUUID())||BattleRegistry.getBattleByParticipatingPlayer(a)!=null)return true;
     float distance=Cobblemon.INSTANCE.getConfig().getBattleWildMaxDistance();
     if(!Float.isFinite(distance)||distance<=0||distance>12||!PlayerExtensionsKt.canInteractWith(a,e,distance)||!e.canBattle(a))return true;
     var gate=host.currentGate(server,world,a,s.slot(),s.generation(),t);
     if(gate==null||!gate.exact(scope,s.slot(),s.generation(),CLAIM,a.method_5667(),session.comp_1085(),t)||!current(t)||!exact(s,e))return true;
     var old=pending.get(s.slot());if(old!=null){
       var c=old.claim;if(old.permitted||!c.seat.equals(s)||c.seat.entity()!=s.entity()||c.seat.original()!=s.original()||!c.actor.equals(a.method_5667())||!c.session.equals(session.comp_1085())||!c.lead.equals(lead.getUuid())||!timely(c.tick,t)||!host.durableReservation(server,world,c,t))return true;
       pending.put(s.slot(),new Wait(c,true,packet,t,false,old.notified));return false; // one real repeated stock packet; no synthetic replay
     }
     if(releasing.containsKey(s.slot())||pending.size()+releasing.size()>=50||pending.values().stream().anyMatch(x->x.claim.actor.equals(a.method_5667())||x.claim.session.equals(session.comp_1085())))return true;
     var c=new Claim(s,a.method_5667(),session.comp_1085(),lead.getUuid(),t,gate,stagePin);pending.put(s.slot(),new Wait(c,false,null,-1,false,false));
     try{host.observedReservation(c);}catch(RuntimeException|LinkageError denied){pending.remove(s.slot());host.retainedUncertain(c);}
     return true;
   }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return true;}finally{reading=false;}
 }
 /** Genuine stock BattleBuilder error returned to the same permitted packet.
  * No fabricated rejection based on elapsed time, missing registry or disconnect. */
 public static void observedNativeRejected(BattleChallengePacket packet,MinecraftServer s,class_3222 actor,com.cobblemon.mod.common.battles.ErroredBattleStart result){
   var x=active(s);if(x==null||packet==null||actor==null||result==null||result.getClass()!=com.cobblemon.mod.common.battles.ErroredBattleStart.class||!FiftyPreChallengeIngress.nativeStack())return;
   x.rejected(packet,actor);
 }
 private void rejected(BattleChallengePacket packet,class_3222 actor){
   if(closed||reading||!server.method_18854()||actor.method_37908()!=world)return;
   long t=world.method_8510();var raw=world.method_8469(packet.getTargetedEntityId());
   for(var q:new ArrayList<>(pending.entrySet())){
     var p=q.getValue();var c=p.claim;
     if(!p.permitted||p.rejected||p.permittedPacket!=packet||p.permittedTick!=t||c.seat.entity()!=raw||!c.actor.equals(actor.method_5667())||actor.method_45163()==null||!c.session.equals(actor.method_45163().comp_1085())||!c.lead.equals(packet.getSelectedPokemonId()))continue;
     if(current(t)&&exact(c.seat,c.seat.entity())&&idle(c.seat.entity())&&BattleRegistry.getBattleByParticipatingPlayer(actor)==null)
       pending.put(q.getKey(),new Wait(c,true,packet,t,true,p.notified));
     return;
   }
 }
 private void pump(){
   if(closed||reading||!server.method_18854())return;reading=true;
   try{
     long t=world.method_8510();if(!current(t))return;
     for(var entry:new ArrayList<>(pending.entrySet())){
       var c=entry.getValue().claim;
       if(host.acceptedBattleRecorded(server,world,c,t)){pending.remove(entry.getKey());continue;}
       if(t<c.tick+60){
         if(!entry.getValue().notified&&!entry.getValue().permitted&&host.durableReservation(server,world,c,t)){
           var a=server.method_3760().method_14602(c.actor);
           if(a!=null&&a.method_37908()==world&&a.method_5805()&&a.method_45163()!=null&&c.session.equals(a.method_45163().comp_1085())){
             pending.put(entry.getKey(),new Wait(c,false,null,-1,false,true));
             a.method_7353(class_2561.method_43470("Hunt reserved. Challenge again."),true);
           }
         }
         continue;
       }
       if(entry.getValue().permitted&&!entry.getValue().rejected)continue; // actual stock attempt may have started; idle is not proof of rejection
       if(!host.durableReservation(server,world,c,t)){pending.remove(entry.getKey());host.retainedUncertain(c);continue;}
       var e=c.seat.entity();if(!exact(c.seat,e)||!idle(e)||!host.durableBoundOriginal(server,world,c.seat,t))continue;
       // No unrelated unload/disconnect/elapsed alone releases an original.
       var out=new Expired(c,t);pending.remove(entry.getKey());releasing.put(entry.getKey(),out);host.observedExpired(out);
     }
     for(var entry:new ArrayList<>(releasing.entrySet())){
       var x=entry.getValue();if(host.expiredReleaseRecorded(server,world,x,t)){releasing.remove(entry.getKey());continue;}
       if(t-x.tick>1200){releasing.remove(entry.getKey());host.retainedUncertain(x.claim);continue;}
       host.observedExpired(x); // same immutable actual idle receipt, no new event
     }
   }catch(RuntimeException|LinkageError denied){/* remain fenced */}finally{reading=false;}
 }
 @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native thread required");if(closed)return;closed=true;synchronized(ModeOrdinaryFirstEngagementHost.class){if(ACTIVE.get(server)==this)ACTIVE.remove(server);}for(var x:pending.values())host.retainedUncertain(x.claim);for(var x:releasing.values())host.retainedUncertain(x.claim);pending.clear();releasing.clear();}
}
