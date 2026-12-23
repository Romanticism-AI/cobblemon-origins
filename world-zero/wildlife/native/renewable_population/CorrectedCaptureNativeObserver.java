package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.pokeball.ThrownPokeballHitEvent;
import com.cobblemon.mod.common.api.events.pokemon.PokemonCapturedEvent;
import com.cobblemon.mod.common.api.reactive.*;
import com.cobblemon.mod.common.api.pokeball.catching.CaptureContext;
import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.item.PokeBallItem;
import com.cobblemon.mod.common.pokemon.*;
import java.security.*;
import java.util.*;
import java.util.function.Consumer;
import javax.crypto.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Dormant mode-capable V2 native capture custody. No key/default host, spawn, catchability mutation, persistence or item grant. */
public final class CorrectedCaptureNativeObserver implements AutoCloseable {
 public static final String RETURN_MARKER="origins_corrected_capture_return_v1";
 private static final String WITNESS="ORIGINS-STAGE33-CORRECTED-CAPTURE-WITNESS-V1";
 private static final String OUTCOME="ORIGINS-STAGE33-CORRECTED-CAPTURE-OUTCOME-V1";
 private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
 private static final IdentityHashMap<MinecraftServer,Map<UUID,CorrectedCaptureNativeObserver>> ACTIVE=new IdentityHashMap<>();
 static boolean distinct(Seat a,Seat b){return a!=null&&b!=null&&a.scope().equals(b.scope())&&!a.slot().equals(b.slot())&&Collections.disjoint(List.of(a.actor(),a.session(),a.entity(),a.pokemon(),a.ballReservation()),List.of(b.actor(),b.session(),b.entity(),b.pokemon(),b.ballReservation()));}
 public record Seat(CorrectedOriginScope scope,String slot,long generation,UUID actor,UUID session,UUID entity,UUID pokemon,UUID ballReservation,String paidBallProofSha,String unitFingerprint,String ballItem,String witness){
  public Map<String,Object> fields(){return Map.ofEntries(Map.entry("scope",modeScope(scope)),Map.entry("slot",slot),Map.entry("generation",generation),Map.entry("actor",hex(actor)),Map.entry("session",hex(session)),Map.entry("entity",hex(entity)),Map.entry("pokemon",hex(pokemon)),Map.entry("ballReservation",hex(ballReservation)),Map.entry("paidBallProofSha",paidBallProofSha),Map.entry("unitFingerprint",unitFingerprint),Map.entry("ballItem",ballItem),Map.entry("witness",witness));}
  public boolean valid(){return scope!=null&&scope.exact()&&slot!=null&&slot.matches("[a-z0-9-]+/bed-01")&&generation>0&&FiftyRegionalAdmission.real(actor)&&FiftyRegionalAdmission.real(session)&&FiftyRegionalAdmission.real(entity)&&FiftyRegionalAdmission.real(pokemon)&&FiftyRegionalAdmission.real(ballReservation)&&new HashSet<>(List.of(actor,session,entity,pokemon,ballReservation)).size()==5&&FiftyRegionalAdmission.digest(paidBallProofSha)&&FiftyRegionalAdmission.digest(unitFingerprint)&&FiftyRegionalAdmission.digest(witness)&&"cobblemon:poke_ball".equals(ballItem);}
 }
 public interface Host {
  default boolean independentModeScope(MinecraftServer s,class_3218 w,Seat q,long tick){return false;}
  default Seat currentPaidSeat(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity target,long tick){return null;}
  default byte[] witnessTag(Seat q){return null;}
  default boolean exactCorrectedRuntime(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,long tick){return false;}
  default boolean exactRetainedBoundObject(Seat q,PokemonEntity p){return false;}
  default boolean selectedPaidBall(Seat q,class_3222 actor,int selected,class_1799 stack,long tick){return false;}
  default void outcome(Token token){}
  default boolean paidThrowPlanExact(Seat q,class_3222 actor,CorrectedOwnerPermit.Plan expected,int selected,class_1799 stack,String unit,long tick){return false;}
  default boolean paidReturnPlanExact(Seat q,class_3222 actor,class_1542 actual,CorrectedOwnerPermit.Plan expected,String unit,long tick){return false;}
  default CorrectedNativeOwnerFence.WriteToken claimNativeThrow(Seat q,class_3222 actor,int selected,class_1799 stack,long tick){return null;}
  default boolean retainsNativeThrow(Seat q,class_3222 actor,CorrectedNativeOwnerFence.WriteToken token,long tick){return false;}
  default void quarantineNativeClaim(CorrectedNativeOwnerFence.WriteToken token){}
  default void observedPaidDebit(PaidDebitToken token,CorrectedNativeOwnerFence.WriteToken stockClaim){}
  default CorrectedNativeOwnerFence.WriteToken claimNativeReturn(Seat q,class_3222 actor,class_1542 actual,long tick){return null;}
  default boolean retainsNativeReturn(Seat q,class_3222 actor,CorrectedNativeOwnerFence.WriteToken token,long tick){return false;}
  default void missedPickup(MissToken token,CorrectedNativeOwnerFence.WriteToken returnClaim){}
  default void missedDropOffer(DropOffer token){}
  default boolean independentlyRetired(Seat q,long savedTick){return false;}
  default void observedFailedRemoval(RemovalToken token){}
  default void observedMissRemoval(MissRemovalToken token){}
  default void observedOnlineStore(CorrectedCaptureOnlineStoreWitness.Token token){}
 }
 public static Map<String,Object> modeScope(CorrectedOriginScope s){var m=new TreeMap<>(s.fields());m.put("modeSchema","corrected-woodland-ordinary-and-capture-v1");m.put("populationPolicy",CorrectedOrdinarySiteCatalog.POLICY);return Map.copyOf(m);}
 private static String hex(UUID u){return FiftyRegionalAdmission.hex(u);}
 private static byte[] mac(SecretKey key,byte[] raw)throws Exception{if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32)throw new GeneralSecurityException();var h=Mac.getInstance("HmacSHA256");h.init(key);return h.doFinal(raw);}
 private static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static boolean witness(Seat q,byte[] tag,SecretKey key){try{return q!=null&&q.valid()&&tag!=null&&MessageDigest.isEqual(tag,mac(key,FiftyRegionalAdmission.canonical(List.of(WITNESS,q.fields()))));}catch(Exception denied){return false;}}
 public static final class Token {
  private final Map<String,Object> evidence;private final String digest,idleDigest;private final boolean success;private final byte[] stageKey,witnessKey;
  private Token(Seat q,CorrectedOrdinarySiteCatalog.Site site,UUID projectile,long throwTick,long hitTick,long savedTick,String location,boolean success,String paidDebitProofSha,SecretKey sk,SecretKey wk)throws Exception{if(!FiftyRegionalAdmission.digest(paidDebitProofSha))throw new GeneralSecurityException("exact native paid debit digest required");var e=new TreeMap<>(q.fields());e.put("species",site.species());e.put("family",site.family());e.put("realm",site.realm());e.put("level",site.level());e.put("region",site.region());e.put("populationWitness",site.witness());e.put("projectile",hex(projectile));e.put("paidDebitProofSha",paidDebitProofSha);e.put("throwTick",throwTick);e.put("hitTick",hitTick);e.put("eventTick",savedTick);e.put("outcome",success?"CAPTURED":"FAILED_ROLL");e.put("location",location);evidence=Map.copyOf(e);digest=sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-NATIVE-CAPTURE-CALLBACK-V1",evidence)));idleDigest=success?null:sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-NATIVE-RELEASED-IDLE-V1",evidence,"OWNER_ABSENT","PARTY_PC_BACKUP_ABSENT","NATIVE_LOCK_RELEASED")));this.success=success;stageKey=sk.getEncoded().clone();witnessKey=wk.getEncoded().clone();}
  public Map<String,Object> evidence(){return evidence;}public String proofSha(){return digest;}public boolean success(){return success;}public String releasedIdleProofSha(){return idleDigest;}
  public String receiptKind(){return success?"EXACT_NATIVE_CAPTURE_TERMINAL":"EXACT_NATIVE_CAPTURE_FAILED";}
  @SuppressWarnings("unchecked") public Map<String,Object> receiptScope(){return (Map<String,Object>)evidence.get("scope");}
  public Map<String,Object> receiptFields(){return evidence;}
  public String terminalSerial()throws GeneralSecurityException{return ModeCaptureSpawnProof.serial(terminalPayload());}
  public byte[] terminalPayload(){return FiftyRegionalAdmission.canonical(List.of(OUTCOME,receiptKind(),receiptScope(),receiptFields()));}
  public byte[] seal(SecretKey key)throws Exception{if(key==null||key.getEncoded()==null||MessageDigest.isEqual(stageKey,key.getEncoded())||MessageDigest.isEqual(witnessKey,key.getEncoded()))throw new GeneralSecurityException("independent outcome key");return mac(key,terminalPayload());}
 }
 /** Actual selected native one-unit stock decrement observation. The
  * private callback runs only after pinned stock use/launch/debit provenance;
  * this immutable digest is the independentNativeProof in economy sidecar. */
 public static final class PaidDebitToken{
  private final Map<String,Object> fields;private final byte[] stage,witness;private final String digest;
  private PaidDebitToken(Seat q,UUID projectile,long tick,int selected,int before,int after,SecretKey stageKey,SecretKey witnessKey)throws Exception{
   if(q==null||!q.valid()||!FiftyRegionalAdmission.real(projectile)||List.of(q.actor(),q.session(),q.entity(),q.pokemon(),q.ballReservation()).contains(projectile)
       ||tick<0||selected<0||selected>8||before<1||after!=before-1)throw new GeneralSecurityException("wrong actual native paid decrement");
   var f=new TreeMap<>(q.fields());f.put("projectile",hex(projectile));f.put("throwTick",tick);f.put("selected",selected);f.put("beforeCount",before);f.put("afterCount",after);
   fields=Map.copyOf(f);digest=sha(payload());stage=stageKey.getEncoded().clone();witness=witnessKey.getEncoded().clone();
  }
  public Map<String,Object> fields(){return fields;}public String proofSha(){return digest;}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-CAPTURE-PAID-NATIVE-DEBIT-V1",fields));}
  public byte[] seal(SecretKey key)throws Exception{
   if(!ModeCaptureSpawnProof.key(key)||MessageDigest.isEqual(stage,key.getEncoded())||MessageDigest.isEqual(witness,key.getEncoded()))throw new GeneralSecurityException("separate actual paid debit signer");
   return mac(key,payload());
  }
 }
 /** Signed private durable permission to discard ONLY the released original.
  * This is not a new capture attempt, refund, spawn or saved retirement. */
 public record RemovalPermit(Seat seat,String terminalSerial,String actualFailureProofSha,String releasedOriginalIdleProof,long observed,long expires,byte[] tag){
  public RemovalPermit{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-CAPTURE-FAILED-REMOVAL-PERMIT-V1",Map.ofEntries(
      Map.entry("scope",modeScope(seat.scope())),Map.entry("slot",seat.slot()),Map.entry("generation",seat.generation()),Map.entry("entity",hex(seat.entity())),Map.entry("pokemon",hex(seat.pokemon())),
      Map.entry("actor",hex(seat.actor())),Map.entry("session",hex(seat.session())),Map.entry("terminalSerial",terminalSerial),Map.entry("actualFailureProofSha",actualFailureProofSha),
      Map.entry("releasedOriginalIdleProof",releasedOriginalIdleProof),Map.entry("observed",observed),Map.entry("expires",expires))));}
  boolean exact(Seat q,Token token,long now,SecretKey ledger)throws Exception{
   return seat!=null&&seat.equals(q)&&seat.valid()&&token!=null&&!token.success()&&terminalSerial.equals(token.terminalSerial())&&actualFailureProofSha.equals(token.proofSha())
       &&releasedOriginalIdleProof.equals(token.releasedIdleProofSha())&&observed>=((Number)token.evidence().get("eventTick")).longValue()
       &&observed<=now&&now<=expires&&expires-observed<=20&&ModeCaptureSpawnProof.authentic(ledger,payload(),tag);
  }
 }
 public static final class RemovalToken{
  private final Map<String,Object> fields;private final byte[] stage,witness,ledger;private final String digest;
  private RemovalToken(Seat q,String serial,long tick,SecretKey stage,SecretKey witness,SecretKey ledger)throws Exception{
   var f=new TreeMap<String,Object>();f.put("schema","ORIGINS-STAGE33-CORRECTED-CAPTURE-RELEASED-ORIGINAL-REMOVAL-V1");f.put("scope",modeScope(q.scope()));f.put("slot",q.slot());f.put("generation",q.generation());
   f.put("entity",hex(q.entity()));f.put("pokemon",hex(q.pokemon()));f.put("actor",hex(q.actor()));f.put("session",hex(q.session()));f.put("terminalSerial",serial);f.put("observedTick",tick);f.put("removed","ORIGINAL_DISCARDED");
   f.put("noOwnedReadbackSha",sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-CAPTURE-REMOVAL-NATIVE-READBACK-V1",q.fields(),serial,tick,"PARTY_PC_BACKUP_ABSENT","ORIGINAL_DISCARDED","LOADED_ALIAS_ABSENT"))));
   fields=Map.copyOf(f);digest=sha(payload());this.stage=stage.getEncoded().clone();this.witness=witness.getEncoded().clone();this.ledger=ledger.getEncoded().clone();
  }
  public Map<String,Object> fields(){return fields;}public String proofSha(){return digest;}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(fields);}
  public byte[] seal(SecretKey key)throws Exception{
   if(!ModeCaptureSpawnProof.key(key)||MessageDigest.isEqual(stage,key.getEncoded())||MessageDigest.isEqual(witness,key.getEncoded())||MessageDigest.isEqual(ledger,key.getEncoded()))throw new GeneralSecurityException("independent actual removal key");
   return mac(key,payload());
  }
 }
 /** Proof only: this is physical return of the same stock native ball to
  * same actor, not a stock refund/credit, native defeat or retry permit. */
 public record MissRemovalPermit(Seat seat,String terminalSerial,String missProofSha,String returnStockReceiptSha,String returnNativeFileSha,String returnReservation,String returnedItemEntity,long observed,long expires,byte[] tag){
  public MissRemovalPermit{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-CAPTURE-MISSED-REMOVAL-PERMIT-V1",Map.ofEntries(
      Map.entry("scope",modeScope(seat.scope())),Map.entry("slot",seat.slot()),Map.entry("generation",seat.generation()),Map.entry("entity",hex(seat.entity())),Map.entry("pokemon",hex(seat.pokemon())),
      Map.entry("actor",hex(seat.actor())),Map.entry("session",hex(seat.session())),Map.entry("terminalSerial",terminalSerial),Map.entry("missProofSha",missProofSha),
      Map.entry("returnStockReceiptSha",returnStockReceiptSha),Map.entry("returnNativeFileSha",returnNativeFileSha),Map.entry("returnReservation",returnReservation),Map.entry("returnedItemEntity",returnedItemEntity),Map.entry("observed",observed),Map.entry("expires",expires))));}
  boolean exact(Seat q,MissToken token,long now,SecretKey ledger)throws Exception{
   if(seat==null||!seat.equals(q)||!seat.valid()||token==null||!missProofSha.equals(token.proofSha())||!returnedItemEntity.equals(token.evidence().get("returnedItemEntity"))
      ||!FiftyRegionalAdmission.digest(returnStockReceiptSha)||!FiftyRegionalAdmission.digest(returnNativeFileSha)||returnStockReceiptSha.equals(returnNativeFileSha)
      ||!FiftyRegionalAdmission.real(UUID.fromString(returnReservation))||!returnReservation.equals(UUID.fromString(returnReservation).toString())||seat.ballReservation().equals(UUID.fromString(returnReservation))
      ||observed<((Number)token.evidence().get("pickupTick")).longValue()||observed>now||now>expires||expires-observed>20)return false;
   return terminalSerial.equals(token.missTerminalSerial(this))&&ModeCaptureSpawnProof.authentic(ledger,payload(),tag);
  }
 }
 public static final class MissRemovalToken{
  private final Map<String,Object> fields;private final byte[] stage,witness,ledger;private final String digest;
  private MissRemovalToken(Seat q,String serial,long tick,SecretKey stage,SecretKey witness,SecretKey ledger)throws Exception{
   var f=new TreeMap<String,Object>();f.put("schema","ORIGINS-STAGE33-CORRECTED-CAPTURE-MISSED-ORIGINAL-REMOVAL-V1");f.put("scope",modeScope(q.scope()));f.put("slot",q.slot());f.put("generation",q.generation());
   f.put("entity",hex(q.entity()));f.put("pokemon",hex(q.pokemon()));f.put("actor",hex(q.actor()));f.put("session",hex(q.session()));f.put("terminalSerial",serial);f.put("observedTick",tick);f.put("removed","ORIGINAL_DISCARDED");
   f.put("noOwnedReadbackSha",sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-CAPTURE-MISSED-REMOVAL-NATIVE-READBACK-V1",q.fields(),serial,tick,"PARTY_PC_BACKUP_ABSENT","ORIGINAL_DISCARDED","LOADED_ALIAS_ABSENT"))));
   fields=Map.copyOf(f);digest=sha(payload());this.stage=stage.getEncoded().clone();this.witness=witness.getEncoded().clone();this.ledger=ledger.getEncoded().clone();
  }
  public Map<String,Object> fields(){return fields;}public String proofSha(){return digest;}public byte[] payload(){return FiftyRegionalAdmission.canonical(fields);}
  public byte[] seal(SecretKey key)throws Exception{
   if(!ModeCaptureSpawnProof.key(key)||MessageDigest.isEqual(stage,key.getEncoded())||MessageDigest.isEqual(witness,key.getEncoded())||MessageDigest.isEqual(ledger,key.getEncoded()))throw new GeneralSecurityException("independent missed removal proof key");
   return mac(key,payload());
  }
 }
 public static final class DropOffer{
  public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-MISSED-NATIVE-DROP-OFFER-V1";
  private final Map<String,Object> evidence;private final byte[] stage,witness;
  private DropOffer(Seat q,CorrectedOrdinarySiteCatalog.Site site,UUID projectile,UUID item,long throwTick,long dropTick,long observed,int selected,int received,String before,String after,String paid,SecretKey stage,SecretKey witness){
   var d=new TreeMap<>(q.fields());d.put("species",site.species());d.put("family",site.family());d.put("realm",site.realm());d.put("level",site.level());d.put("region",site.region());d.put("populationWitness",site.witness());d.put("projectile",hex(projectile));d.put("returnedItemEntity",hex(item));d.put("throwTick",throwTick);d.put("dropTick",dropTick);d.put("observed",observed);d.put("selected",selected);d.put("receivedSlot",received);d.put("modeBefore",before);d.put("modeAfter",after);d.put("paidDebitProofSha",paid);d.put("outcome","NATIVE_MISSED_RETURN_AVAILABLE");evidence=Map.copyOf(d);this.stage=stage.getEncoded().clone();this.witness=witness.getEncoded().clone();
  }
  public Map<String,Object> evidence(){return evidence;}public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(DOMAIN,evidence));}
  public String proofSha()throws Exception{return sha(payload());}
  public byte[] seal(SecretKey key)throws Exception{if(!ModeCaptureSpawnProof.key(key)||MessageDigest.isEqual(stage,key.getEncoded())||MessageDigest.isEqual(witness,key.getEncoded()))throw new GeneralSecurityException("independent native missed drop signer");return mac(key,payload());}
 }
 private DropOffer dropOffer;
 private DropOffer projectDropOffer()throws Exception{
  if(returned==null||returnClaim!=null||closed||spent||returnedContaminated||paid==null||debitToken==null||!paidMissReturnExact(returned.entity(),actor))return null;
  var inv=actor.method_31548();int selected=inv.field_7545;if(selected<0||selected>8)return null;var unit=returned.unit();var before=ModeCaptureMissInventory.snapshot(actor);if(before==null)return null;
  // Actual released PlayerInventory read-only order: selected, offhand, main
  // merge; fallback first empty. Offhand is deliberately not a paid return slot.
  int slot=inv.method_7390(unit);if(slot<0)slot=inv.method_7376();if(slot<0||slot>=36||!ModeCaptureMissInventory.same(before,ModeCaptureMissInventory.snapshot(actor))||inv.field_7545!=selected)return null;
  var after=Arrays.stream(before).map(class_1799::method_7972).toArray(class_1799[]::new);
  if(after[slot].method_7960())after[slot]=unit.method_7972();else{if(!class_1799.method_31577(after[slot],unit)||after[slot].method_7947()>=after[slot].method_7914())return null;after[slot].method_7939(after[slot].method_7947()+1);}
  if(ModeCaptureMissInventory.singleReturn(before,after,unit)!=slot)return null;
  var reg=world.method_30349();String b=ModeCaptureMissInventory.digest(before,selected,reg),a=ModeCaptureMissInventory.digest(after,selected,reg);if(!FiftyRegionalAdmission.digest(a)||!FiftyRegionalAdmission.digest(b)||a.equals(b)||!paidMissReturnExact(returned.entity(),actor))return null;
  return new DropOffer(seat,site,paid.projectile().method_5667(),returned.id(),paid.tick(),returned.tick(),world.method_8510(),selected,slot,b,a,debitToken.proofSha(),stageKey,witnessKey);
 }
 void reofferMissDrop(){
  try{var current=projectDropOffer();if(current==null)return;
   if(dropOffer!=null){var x=dropOffer.evidence();var y=current.evidence();if(world.method_8510()-(Long)x.get("observed")<20&&x.get("modeBefore").equals(y.get("modeBefore"))&&x.get("modeAfter").equals(y.get("modeAfter"))){host.missedDropOffer(dropOffer);return;}}
   dropOffer=current;host.missedDropOffer(current);
  }catch(Exception|LinkageError denied){/* exact returned item remains held */}
 }
 public static DropOffer currentDropOffer(class_3222 actor,class_1542 item){
  try{if(!paidMissReturnExact(item,actor))return null;var x=active(item.method_37908(),actor.method_5667());if(x==null||x.dropOffer==null)return null;var actual=x.projectDropOffer();if(actual==null)return null;var prior=x.dropOffer.evidence();var next=actual.evidence();return prior.get("modeBefore").equals(next.get("modeBefore"))&&prior.get("modeAfter").equals(next.get("modeAfter"))&&prior.get("receivedSlot").equals(next.get("receivedSlot"))?x.dropOffer:null;}catch(Exception|LinkageError denied){return null;}
 }
 public static final class MissToken {
  private final Map<String,Object> evidence;
  private final String digest;
  private final byte[] stagePin,witnessPin;
  private MissToken(Seat q,CorrectedOrdinarySiteCatalog.Site site,UUID projectile,UUID returned,long throwTick,long dropTick,long pickupTick,
      int selected,int receivedSlot,String before,String after,String paidDebitProofSha,SecretKey sk,SecretKey wk)throws Exception{
   if(!FiftyRegionalAdmission.digest(paidDebitProofSha))throw new GeneralSecurityException("exact native paid debit digest required");
   var e=new TreeMap<>(q.fields());e.put("species",site.species());e.put("family",site.family());e.put("realm",site.realm());e.put("level",site.level());e.put("region",site.region());e.put("populationWitness",site.witness());e.put("projectile",hex(projectile));e.put("returnedItemEntity",hex(returned));e.put("paidDebitProofSha",paidDebitProofSha);e.put("throwTick",throwTick);
   e.put("dropTick",dropTick);e.put("pickupTick",pickupTick);e.put("selected",selected);e.put("receivedSlot",receivedSlot);
   e.put("beforeInventory",before);e.put("afterInventory",after);e.put("outcome","MISSED_NATIVE_RETURN_PICKUP");
   evidence=Map.copyOf(e);digest=sha(payload());stagePin=sk.getEncoded().clone();witnessPin=wk.getEncoded().clone();
  }
  public Map<String,Object> evidence(){return evidence;}
  public String proofSha(){return digest;}
  String missTerminalSerial(MissRemovalPermit permit)throws Exception{
    var e=new TreeMap<>(evidence);e.put("missProofSha",digest);e.put("returnStockReceiptSha",permit.returnStockReceiptSha());e.put("returnNativeFileSha",permit.returnNativeFileSha());e.put("returnReservation",permit.returnReservation());return sha(FiftyRegionalAdmission.canonical(List.of(OUTCOME,"EXACT_NATIVE_CAPTURE_MISSED_RETURN",receiptScope(e),e)));
  }
  @SuppressWarnings("unchecked") private static Map<String,Object> receiptScope(Map<String,Object> e){return (Map<String,Object>)e.get("scope");}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-MISSED-NATIVE-RETURN-PICKUP-V1",evidence));}
  public byte[] seal(SecretKey key)throws Exception{
   if(!ModeCaptureSpawnProof.key(key)||MessageDigest.isEqual(stagePin,key.getEncoded())||MessageDigest.isEqual(witnessPin,key.getEncoded()))
       throw new GeneralSecurityException("separate missed pickup witness key");
   return mac(key,payload());
  }
 }
 private record Returned(class_1542 entity,class_1799 unit,UUID id,long tick){}
 private record Pickup(Returned returned,class_1799[] before,int selected,long tick){}
 private record Launch(EmptyPokeBallEntity projectile,class_1799 stack,class_1268 hand,int selected,int count,long tick){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PokemonEntity target;private final Pokemon original;private final Seat seat;private final SecretKey stageKey,witnessKey;private final CorrectedOrdinarySiteCatalog.Site site;private final Host host;private final class_7822 session;private final class_2535 connection;
 private ObservableSubscription<ThrownPokeballHitEvent> hitSub;private ObservableSubscription<PokemonCapturedEvent> capturedSub;private Launch launch,paid;private Returned returned;private Pickup pickup;private long hitTick=-1;private boolean closed,spent,failedRoll,returnedContaminated,removalAttempt;private Token terminalToken;private RemovalToken removalToken;private PaidDebitToken debitToken;private MissToken missedToken;private MissRemovalToken missedRemoval;private String missedTerminalSerial;private CorrectedNativeOwnerFence.WriteToken stockClaim,returnClaim;
 private CorrectedCaptureNativeObserver(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity p,Seat q,SecretKey sk,SecretKey wk,CorrectedOrdinarySiteCatalog.Site site,Host h,class_2535 c){server=s;world=w;actor=a;target=p;original=p.getPokemon();seat=q;stageKey=sk;witnessKey=wk;this.site=site;host=h;session=a.method_45163();connection=c;}
 public static synchronized CorrectedCaptureNativeObserver arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity p,Seat q,SecretKey sk,SecretKey wk,CorrectedOrdinarySiteCatalog.Site site,Host h){try{if(!requested||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||a==null||p==null||q==null||site==null||!q.slot().equals(site.slot())||h==null||sk==null||wk==null||Arrays.equals(sk.getEncoded(),wk.getEncoded()))return null;var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return null;var c=(class_2535)f.get(a.field_13987);var existing=ACTIVE.get(s);if(existing!=null&&(existing.size()>=50||existing.values().stream().anyMatch(y->!distinct(y.seat,q))))return null;var x=new CorrectedCaptureNativeObserver(s,w,a,p,q,sk,wk,site,h,c);if(!x.current()||!x.wild())return null;x.hitSub=CobblemonEvents.THROWN_POKEBALL_HIT.subscribe((Consumer<ThrownPokeballHitEvent>)x::hit);try{x.capturedSub=CobblemonEvents.POKEMON_CAPTURED.subscribe((Consumer<PokemonCapturedEvent>)x::captured);}catch(RuntimeException|LinkageError ex){CobblemonEvents.THROWN_POKEBALL_HIT.unsubscribe(x.hitSub);throw ex;}ACTIVE.computeIfAbsent(s,k->new HashMap<>()).put(q.actor(),x);return x;}catch(Exception|LinkageError denied){return null;}}
 private boolean current()throws Exception{long now=world.method_8510();var f=class_8609.class.getDeclaredField("field_45013");if(closed||!server.method_18854()||!FiftyRegionalAdmission.runtime(server,world)||!f.trySetAccessible()||f.get(actor.field_13987)!=connection||!FiftyRegionalAdmission.actorIdentity(server,world,actor,session,connection)||!seat.actor().equals(actor.method_5667())||!seat.session().equals(session.comp_1085())||!seat.entity().equals(target.method_5667())||!seat.pokemon().equals(original.getUuid())||target.getPokemon()!=original||target.method_37908()!=world||!host.exactRetainedBoundObject(seat,target)||!host.independentModeScope(server,world,seat,now))return false;var q=host.currentPaidSeat(server,world,actor,target,now);return seat.equals(q)&&witness(q,host.witnessTag(q),witnessKey)&&host.exactCorrectedRuntime(server,world,seat.scope(),now);}
 private boolean wild(){var s=site;return target.method_5805()&&!target.method_31481()&&world.method_14190(seat.entity())==target&&!target.isBattleClone()&&!original.isBattleClone()&&original.getOwnerUUID()==null&&original.getOriginalTrainer()==null&&original.getOriginalTrainerType()==OriginalTrainerType.NONE&&original.getStoreCoordinates()!=null&&original.getStoreCoordinates().get()==null&&original.getSpecies()!=null&&s.species().equals(original.getSpecies().getResourceIdentifier().toString())&&original.getForm()==original.getSpecies().getStandardForm()&&original.getLevel()==s.level()&&target.getBattleId()==null&&!target.isBattling()&&original.isUncatchable()&&original.getCurrentHealth()>0
      &&Math.abs(target.method_23317()-s.bx()-.5)<=8&&Math.abs(target.method_23318()-s.by())<=8&&Math.abs(target.method_23321()-s.bz()-.5)<=8
      &&actor.method_5858(target)<=400;}
 private boolean projectile(EmptyPokeBallEntity p){return p!=null&&FiftyRegionalAdmission.real(p.method_5667())&&p.method_37908()==world&&p.method_24921()==actor;}
 private static synchronized CorrectedCaptureNativeObserver active(class_1937 w,UUID actor){if(w==null||actor==null)return null;var m=ACTIVE.get(w.method_8503());return m==null?null:m.get(actor);}
 private static CorrectedCaptureNativeObserver active(EmptyPokeBallEntity p){return p==null||!(p.method_24921() instanceof class_3222 a)?null:active(p.method_37908(),a.method_5667());}
 public static synchronized boolean withholdChallenge(com.cobblemon.mod.common.net.messages.server.BattleChallengePacket packet,MinecraftServer s,class_3222 actor){
  if(packet==null||s==null||actor==null||!s.method_18854())return false;
  var raw=actor.method_37908().method_8469(packet.getTargetedEntityId());if(!(raw instanceof PokemonEntity e))return false;
  if(CorrectedCaptureSpawnHost.knownNative(s,e))return true; // pending, fenced, retained, or persistent marker
  if(!FiftyPreChallengeIngress.nativeStack())return false;
  var m=ACTIVE.get(s);return m!=null&&m.values().stream().anyMatch(x->!x.closed&&x.target==e&&x.seat.entity().equals(e.method_5667()));
 }
 private static boolean nativeFrame(Class<?> type,String method,int bci){return WALK.walk(s->s.limit(20).anyMatch(f->f.getDeclaringClass()==type&&method.equals(f.getMethodName())&&f.getByteCodeIndex()==bci));}
 // Exact packet caller shifts only when the independently reviewed native
 // owner-freeze packet mixin is actually transformed into the target class.
 static int usePacketBci(boolean packetsMounted){return packetsMounted?170:141;}
 private static boolean nativeUse(){
  boolean mounted=origins.qa.lifecycle.Stage33OwnerFreezeHooks.PacketsMounted.class.isAssignableFrom(class_3244.class);
  return nativeFrame(class_3244.class,"method_12065",usePacketBci(mounted))&&nativeFrame(class_3225.class,"method_14256",49)&&nativeFrame(class_1799.class,"method_7913",7);
 }
 private boolean selected(class_1268 hand,class_1799 stack,long t)throws Exception{
  var inventory=actor.method_31548();int index=inventory.field_7545;
  return hand==class_1268.field_5808&&index>=0&&index<=8&&inventory.method_5438(index)==stack&&actor.method_5998(hand)==stack
      &&!stack.method_7960()&&stack.method_7909() instanceof PokeBallItem
      &&seat.unitFingerprint().equals(CorrectedCaptureBallFingerprint.fingerprint(stack,world.method_30349()))
      &&host.selectedPaidBall(seat,actor,index,stack,t)&&inventory.field_7545==index&&inventory.method_5438(index)==stack;
 }
 /** Read-only pre-network owner-fence input check. It does not authorize,
  * consume or mark a throw, and deliberately has no nativeUse stack witness:
  * the later actual stock use/launch/debit must still separately prove that. */
 public static boolean paidUseExact(class_3222 actor,class_1268 hand){
  if(actor==null||hand!=class_1268.field_5808||actor.method_37908()==null)return false;
  var s=actor.method_37908().method_8503();if(s==null||!s.method_18854())return false;
  var x=active(actor.method_37908(),actor.method_5667());
  try{return x!=null&&x.actor==actor&&!x.closed&&!x.spent&&x.stockClaim==null&&x.launch==null&&x.paid==null
      &&CorrectedCaptureSpawnHost.exactBound(s,x.target,x.seat)&&x.current()&&x.wild()
      &&x.selected(hand,actor.method_5998(hand),x.world.method_8510());}
  catch(Exception|LinkageError denied){return false;}
 }
 /** Narrow common owner Host check, before one actual packet use.
  * No claim, no mutable readiness and no native callback substitution. */
 public static boolean paidUsePlanExact(class_3222 actor,CorrectedOwnerPermit.Plan expected,int selected,String unit){
  try{if(expected==null||selected<0||selected>8||!FiftyRegionalAdmission.digest(unit)||!paidUseExact(actor,class_1268.field_5808))return false;
   var x=active(actor.method_37908(),actor.method_5667());if(x==null||x.actor!=actor||x.stockClaim!=null||x.launch!=null||x.paid!=null||x.closed||x.spent)return false;
   long tick=x.world.method_8510();var inv=actor.method_31548();var stack=inv.method_5438(selected);
   return inv.field_7545==selected&&stack==actor.method_5998(class_1268.field_5808)&&x.seat.unitFingerprint().equals(unit)&&unit.equals(CorrectedCaptureBallFingerprint.fingerprint(stack,x.world.method_30349()))&&CorrectedCaptureEconomyBridge.joins(x.seat,expected,false,tick)&&x.host.paidThrowPlanExact(x.seat,actor,expected,selected,stack,unit,tick)&&x.current()&&x.wild()&&x.selected(class_1268.field_5808,stack,tick);
  }catch(Exception|LinkageError denied){return false;}
 }
 /** Same native stock callback only: exact selected identity, source plan
  * and actual seat witness before the shared owner claim. */
 public static boolean exactNativePaidThrowClaim(class_3218 w,class_3222 actor,CorrectedOwnerPermit.Plan expected,int selected,class_1799 stack,String witness,long tick){
  try{if(w==null||actor==null||actor.method_37908()!=w||w.method_8510()!=tick||!nativeUse()||selected<0||selected>8||actor.method_31548().method_5438(selected)!=stack)return false;var x=active(w,actor.method_5667());return x!=null&&x.actor==actor&&x.seat.witness().equals(witness)&&paidUsePlanExact(actor,expected,selected,x.seat.unitFingerprint());}catch(RuntimeException|LinkageError denied){return false;}
 }
 /** Actual server-side stock use boundary. An active capture seat cannot
  * spend an offhand, foreign stock or second unreserved ball. */
 public static boolean withholdUse(class_1937 w,class_1657 a,class_1268 hand){
  if(!(a instanceof class_3222 player)||w==null)return false;
  var x=active(w,player.method_5667());
  if(x==null)return CorrectedCaptureSpawnHost.knownActor(w.method_8503(),player);
  try{
   long now=x.world.method_8510();var stack=player.method_5998(hand);int selected=player.method_31548().field_7545;
   if(player!=x.actor||!nativeUse()||x.spent||x.stockClaim!=null||x.launch!=null||x.paid!=null||!x.current()||!x.wild()||!CorrectedCaptureSpawnHost.exactBound(x.server,x.target,x.seat)||!x.selected(hand,stack,now))return true;
   var claim=x.host.claimNativeThrow(x.seat,player,selected,stack,now);if(claim==null)return true;x.stockClaim=claim;
   var plan=claim.plan();var scope=x.seat.scope();if(!"CAPTURE_STOCK".equals(plan.lane())||!x.seat.ballReservation().equals(plan.nonce())||!x.seat.actor().equals(plan.owner())||!x.seat.session().equals(plan.session())||!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!x.host.retainsNativeThrow(x.seat,player,claim,now)||!x.current()||!x.selected(hand,stack,now)){x.host.quarantineNativeClaim(claim);return true;}
   return false;
  }catch(Exception|LinkageError denied){if(x.stockClaim!=null)try{x.host.quarantineNativeClaim(x.stockClaim);}catch(RuntimeException ignored){}return true;}
 }
 public static void launched(boolean inserted,class_1937 w,class_3222 a,EmptyPokeBallEntity p){
  var x=active(w,a.method_5667());if(x==null||a!=x.actor||!inserted||!nativeUse()||x.stockClaim==null||x.paid!=null||x.launch!=null)return;
  try{
   if(!x.current()||!x.wild()||!x.host.retainsNativeThrow(x.seat,a,x.stockClaim,x.world.method_8510())||!CorrectedCaptureSpawnHost.exactBound(x.server,x.target,x.seat)||!x.projectile(p)||x.world.method_14190(p.method_5667())!=p)return;
   var hand=class_1268.field_5808;var stack=a.method_5998(hand);long now=x.world.method_8510();
   if(x.selected(hand,stack,now)&&stack.method_7909() instanceof PokeBallItem b&&b.getPokeBall()==p.getPokeBall())
       x.launch=new Launch(p,stack,hand,a.method_31548().field_7545,stack.method_7947(),now);
  }catch(Exception|LinkageError denied){x.launch=null;}
 }
 public static void debited(class_1937 w,class_1657 a,class_1268 hand,class_1799 i,int before,int amount){
  var x=active(w,a.method_5667());if(x==null||a!=x.actor||!nativeUse())return;var l=x.launch;x.launch=null;
  try{
   if(l!=null&&x.stockClaim!=null&&x.host.retainsNativeThrow(x.seat,x.actor,x.stockClaim,x.world.method_8510())&&x.paid==null&&l.tick()==x.world.method_8510()&&l.stack()==i&&l.hand()==hand&&hand==class_1268.field_5808
       &&a.method_31548().field_7545==l.selected()&&a.method_31548().method_5438(l.selected())==i&&a.method_5998(hand)==i
       &&before==l.count()&&amount==1&&before>0&&i.method_7947()==before-1&&x.current()&&x.projectile(l.projectile())){
       var token=new PaidDebitToken(x.seat,l.projectile().method_5667(),l.tick(),l.selected(),before,i.method_7947(),x.stageKey,x.witnessKey);
       x.paid=l;x.debitToken=token;x.host.observedPaidDebit(token,x.stockClaim);
   }
  }catch(Exception|LinkageError denied){/* no proof */}
 }
 /** Only the exact native collision that already debited the authorized
  * selected ball may override stock Uncatchable; no flag is removed. */
 public static boolean stockCatchability(boolean stock,PokemonEntity target,EmptyPokeBallEntity p){
  if(target==null||p==null)return stock;
  var s=target.method_37908().method_8503();
  if(!CorrectedCaptureSpawnHost.knownNative(s,target))return stock;
  var x=active(p);
  try{return !stock&&x!=null&&!x.closed&&!x.spent&&p.getCaptureState()==EmptyPokeBallEntity.CaptureState.NOT
      &&target==x.target&&target.getPokemon().isUncatchable()&&x.paid!=null&&x.debitToken!=null&&x.paid.projectile()==p&&x.hitTick<0
      &&mixinPath("origins$stockCatchability","method_7454")&&CorrectedCaptureSpawnHost.exactBound(s,target,x.seat)
      &&x.current()&&x.wild()&&x.projectile(p)&&x.world.method_14190(p.method_5667())==p;
  }catch(Exception|LinkageError denied){return false;}
 }
 private void hit(ThrownPokeballHitEvent e){
  if(closed)return;
  // Optional native stock catchability redirect adds nine bytes at BCI153.
  // The actual exact transformed release emits at 1090, otherwise cancel
  // a managed target/paid projectile rather than allow an unobserved capture.
  if(!nativeFrame(EmptyPokeBallEntity.class,"method_7454",1090)){
   if(e.getPokemon()==target||paid!=null&&e.getPokeBall()==paid.projectile())e.cancel();return;
  }if(e.getPokemon()!=target){if(paid!=null&&e.getPokeBall()==paid.projectile())e.cancel();return;}try{if(spent||paid==null||e.getPokeBall()!=paid.projectile()||e.isCanceled()||!CorrectedCaptureSpawnHost.exactBound(server,target,seat)||!current()||!wild()||!projectile(e.getPokeBall())||e.getPokeBall().getCapturingPokemon()!=target||hitTick>=0){e.cancel();return;}hitTick=world.method_8510();}catch(Exception|LinkageError denied){e.cancel();}}
 private void captured(PokemonCapturedEvent e){
  if(closed||spent||paid==null||hitTick<0||!nativeFrame(EmptyPokeBallEntity.class,"shakeBall$lambda$0",263)
      ||e.getPlayer()!=actor||e.getPokemon()!=original||e.getPokeBallEntity()!=paid.projectile())return;
  try{
   if(!current()||!CorrectedCaptureSpawnHost.exactBound(server,target,seat)||!projectile(paid.projectile())||paid.projectile().getCapturingPokemon()!=target
       ||!target.method_31481()||!paid.projectile().method_31481()||world.method_14190(seat.entity())!=null
       ||!seat.actor().equals(original.getOwnerUUID())||!original.isUncatchable())return;
   var manager=Cobblemon.INSTANCE.getStorage();var species=site.species();
   // Stock has already discarded entity/projectile and added the exact
   // original to Party/PC. Only here remove its own one uncatchable flag;
   // no wild or failed original is ever altered. This is not a saved receipt.
   var flagged=NativeOwnedStorageWitness.inspectFlaggedCapture(manager,actor,original,seat.actor(),seat.pokemon(),species).orElse(null);
   if(flagged==null||!current()||!soleOwnUncatchableFlag(original))return;
   var same=NativeOwnedStorageWitness.inspectFlaggedCapture(manager,actor,original,seat.actor(),seat.pokemon(),species).orElse(null);
   if(!NativeOwnedStorageWitness.sameOwned(flagged,same)||!current())return;
   com.cobblemon.mod.common.pokemon.properties.UncatchableProperty.INSTANCE.catchable().apply(original);
   if(original.isUncatchable())return;
   var a=NativeOwnedStorageWitness.inspectOwned(manager,actor,original,seat.actor(),seat.pokemon(),species).orElse(null);
   if(!NativeOwnedStorageWitness.sameOwned(flagged,a)||!current())return;
   var b=NativeOwnedStorageWitness.inspectOwned(manager,actor,original,seat.actor(),seat.pokemon(),species).orElse(null);
   if(!NativeOwnedStorageWitness.sameOwned(a,b))return;
   var t=new Token(seat,site,paid.projectile().method_5667(),paid.tick(),hitTick,world.method_8510(),a.location().name(),true,debitToken.proofSha(),stageKey,witnessKey);
   spent=true;terminalToken=t;host.outcome(t);
   // Native callback already witnessed the exact owned original, after its
   // one capture-only flag removal. Queue stock owner saves immediately
   // while the real cache/session exists, even if the actor disconnects
   // before the independent durable stock/terminal worker settles.
   var stores=NativeOwnedStorageWitness.cached(manager,seat.actor());
   if(stores!=null&&stores.same(NativeOwnedStorageWitness.cached(manager,seat.actor())))
       CorrectedCaptureOnlineStoreWitness.request(seat,site,t.terminalSerial(),world.method_8510(),world.method_8510(),a.location().name(),stores,world.method_30349(),stageKey,witnessKey,host::observedOnlineStore);
  }catch(Exception|LinkageError denied){/* never fabricate proof */}
 }
 private static boolean soleOwnUncatchableFlag(Pokemon p){
  int count=0;
  for(var prop:p.getCustomProperties())if(prop instanceof com.cobblemon.mod.common.pokemon.properties.FlagProperty f&&"uncatchable".equals(f.getKey())){
      if(f.getRemove()||++count!=1)return false;
  }
  return count==1&&p.isUncatchable();
 }
 private static boolean mixinPath(String hook,String origin){return WALK.walk(s->{var f=s.limit(15).toList();for(int i=0;i+1<f.size();i++)if(f.get(i).getDeclaringClass()==EmptyPokeBallEntity.class&&f.get(i).getMethodName().contains(hook)&&f.get(i+1).getDeclaringClass()==EmptyPokeBallEntity.class&&f.get(i+1).getMethodName().equals(origin))return true;return false;});}
 public static void failedRoll(EmptyPokeBallEntity p,CaptureContext context){if(p==null||!mixinPath("origins$failedRoll","shakeBall"))return;var x=active(p);if(x==null||x.spent||x.paid==null||x.paid.projectile()!=p||x.hitTick<0||context==null||context.isSuccessfulCapture())return;try{if(x.current()&&x.wild()&&x.projectile(p)&&p.getCapturingPokemon()==x.target)x.failedRoll=true;}catch(Exception|LinkageError denied){/* no failure proof */}}
 /** Released stock drop() calls actual Entity.dropItem and returns its
  * spawned ItemEntity after projectile discard. A failed shake is NOT a miss. */
 public static void missedDrop(EmptyPokeBallEntity p,class_1542 item){
  if(p==null||item==null||!mixinPath("origins$missDrop","drop"))return;
  var x=active(p);if(x==null||x.closed||x.spent||x.paid==null||x.paid.projectile()!=p||x.hitTick>=0||x.returned!=null||x.failedRoll)return;
  try{
   if(!x.current()||!x.wild()||!x.projectile(p)||!p.method_31481()||x.world.method_14190(p.method_5667())!=null
       ||p.getCaptureState()!=EmptyPokeBallEntity.CaptureState.NOT||p.getCapturingPokemon()!=null
       ||item.method_37908()!=x.world||item.method_31481()||!FiftyRegionalAdmission.real(item.method_5667())
       ||List.of(x.seat.entity(),x.seat.pokemon(),x.seat.actor(),x.seat.session(),x.seat.ballReservation(),p.method_5667()).contains(item.method_5667())
       ||x.world.method_14190(item.method_5667())!=item)return;
   var unit=item.method_6983();if(unit==null||unit.method_7960()||unit.method_7947()!=1
       ||!x.seat.unitFingerprint().equals(CorrectedCaptureBallFingerprint.fingerprint(unit,x.world.method_30349()))
       ||!x.ownedAbsent()||!x.current()||!x.wild())return;
   if(item.method_5752().contains(RETURN_MARKER)||!item.method_5780(RETURN_MARKER)||!item.method_5752().contains(RETURN_MARKER))return;
   x.returned=new Returned(item,unit.method_7972(),item.method_5667(),x.world.method_8510());x.reofferMissDrop();
  }catch(Exception|LinkageError denied){/* hold */ }
 }
 private static boolean pickupPath(String hook,String origin){
  return WALK.walk(s->{var f=s.limit(12).toList();for(int i=0;i+1<f.size();i++)
   if(f.get(i).getDeclaringClass()==class_1542.class&&f.get(i).getMethodName().contains(hook)
       &&f.get(i+1).getDeclaringClass()==class_1542.class&&f.get(i+1).getMethodName().equals(origin))return true;return false;});
 }
 /** Native merge or stack replacement irrevocably destroys exact
  * one-unit provenance even if the returned entity later has count one. */
 public static synchronized void contaminateMissReturn(class_1542 item,class_1542 other,boolean merge){
  if(item==null||!pickupPath(merge?"origins$missMerge":"origins$missReplacement",merge?"method_18006":"method_6979"))return;
  var server=item.method_37908().method_8503();if(server==null||!server.method_18854())return;
  var m=ACTIVE.get(server);if(m==null)return;
  for(var x:m.values()){
   var r=x.returned;if(r!=null&&(r.entity()==item||r.id().equals(item.method_5667())
       ||other!=null&&(r.entity()==other||r.id().equals(other.method_5667())))){
    x.returnedContaminated=true;x.pickup=null;
   }
  }
 }
 /** Read-only narrow gate for the independent native owner-freeze host.
  * True never grants refund/credit or marks pickup. The same native returned
  * object and current exact paid capture seat must still hold; the independent
  * stock lease host must ALSO approve this one physical pickup. */
 public static synchronized boolean knownMissReturn(class_1542 item){
  if(item==null)return false;if(item.method_5752().contains(RETURN_MARKER))return true;var w=item.method_37908();var s=w==null?null:w.method_8503();var m=s==null?null:ACTIVE.get(s);
  return m!=null&&m.values().stream().anyMatch(x->x.returned!=null&&(x.returned.entity()==item||x.returned.id().equals(item.method_5667())));
 }
 public static boolean paidMissReturnExact(class_1542 item,class_1657 who){
  if(item==null||!(who instanceof class_3222 actor)||item.method_37908()==null)return false;
  var s=item.method_37908().method_8503();if(s==null||!s.method_18854())return false;
  var x=active(item.method_37908(),actor.method_5667());
  if(x==null||x.actor!=actor||x.closed||x.spent||x.returnedContaminated||x.returned==null||x.paid==null||x.hitTick>=0)return false;
  var r=x.returned;
  try{return r.entity()==item&&r.id().equals(item.method_5667())&&item.method_5752().contains(RETURN_MARKER)&&x.world.method_14190(r.id())==item&&!item.method_31481()
      &&ModeCaptureMissInventory.same(r.unit(),item.method_6983())&&CorrectedCaptureSpawnHost.exactBound(s,x.target,x.seat)
      &&x.current()&&x.wild()&&x.seat.unitFingerprint().equals(CorrectedCaptureBallFingerprint.fingerprint(item.method_6983(),x.world.method_30349()));}
  catch(Exception|LinkageError denied){return false;}
 }
 /** Read-only owner Host return exception, tied to the exact live dropped
  * unit, current native offer, independent return plan and unclaimed seat. */
 public static boolean paidReturnPlanExact(class_1542 item,class_3222 actor,CorrectedOwnerPermit.Plan expected,String unit){
  try{if(expected==null||!FiftyRegionalAdmission.digest(unit)||!paidMissReturnExact(item,actor))return false;
   var x=active(item.method_37908(),actor.method_5667());if(x==null||x.actor!=actor||x.returnClaim!=null||x.pickup!=null||x.closed||x.spent)return false;long tick=x.world.method_8510();
   return item.method_6983().method_7947()==1&&x.seat.unitFingerprint().equals(unit)&&unit.equals(CorrectedCaptureBallFingerprint.fingerprint(item.method_6983(),x.world.method_30349()))&&CorrectedCaptureEconomyBridge.joins(x.seat,expected,true,tick)&&x.host.paidReturnPlanExact(x.seat,actor,item,expected,unit,tick)&&paidMissReturnExact(item,actor);
  }catch(Exception|LinkageError denied){return false;}
 }
 /** Actual root native owner-freeze HEAD guard, before stock ItemEntity insert.
  * Read-only admission alone never authorizes a pickup; claim exact return
  * lane once and retain the same token for the native same-file writer. */
 public static boolean claimPaidMissReturnExact(class_1542 item,class_3222 actor){
  if(item==null||actor==null||!pickupPath("origins$denyPickup","method_5694")||!paidMissReturnExact(item,actor))return false;
  var x=active(item.method_37908(),actor.method_5667());if(x==null||x.returnClaim!=null)return false;try{long t=x.world.method_8510();var claim=x.host.claimNativeReturn(x.seat,actor,item,t);if(claim==null)return false;x.returnClaim=claim;var p=claim.plan();var sc=x.seat.scope();
   if(!"CAPTURE_STOCK".equals(p.lane())||x.seat.ballReservation().equals(p.nonce())||!x.seat.actor().equals(p.owner())||!x.seat.session().equals(p.session())||!sc.world().equals(p.world())||!sc.deployment().equals(p.deployment())||!sc.stage().equals(p.stage())||!sc.archive().equals(p.geometry())||!sc.packset().equals(p.packset())||!x.host.retainsNativeReturn(x.seat,actor,claim,t)||!paidMissReturnExact(item,actor)){x.host.quarantineNativeClaim(claim);return false;}
   return true;
  }catch(Exception|LinkageError denied){if(x.returnClaim!=null)try{x.host.quarantineNativeClaim(x.returnClaim);}catch(RuntimeException ignored){}return false;}
 }
 public static void beforeMissPickup(class_1542 item,class_1657 who){
  if(item==null||!(who instanceof class_3222 actor)||!pickupPath("origins$beforeMissPickup","method_5694"))return;
  var x=active(item.method_37908(),actor.method_5667());
  if(x==null||x.closed||x.spent||x.returnClaim==null||x.returnedContaminated||x.pickup!=null||x.returned==null||x.returned.entity()!=item||actor!=x.actor||!x.host.retainsNativeReturn(x.seat,actor,x.returnClaim,x.world.method_8510()))return;
  try{
   long now=x.world.method_8510();var r=x.returned;var inv=actor.method_31548();int selected=inv.field_7545;
   if(now<r.tick()||!r.id().equals(item.method_5667())||x.world.method_14190(r.id())!=item||item.method_31481()
       ||!ModeCaptureMissInventory.same(r.unit(),item.method_6983())||selected<0||selected>8||!x.current()||!x.wild())return;
   var snapshot=ModeCaptureMissInventory.snapshot(actor);
   if(snapshot==null||!ModeCaptureMissInventory.same(snapshot,ModeCaptureMissInventory.snapshot(actor))||inv.field_7545!=selected)return;
   x.pickup=new Pickup(r,snapshot,selected,now);
  }catch(Exception|LinkageError denied){x.pickup=null;}
 }
 public static void afterMissPickup(class_1542 item,class_1657 who){
  if(item==null||!(who instanceof class_3222 actor)||!pickupPath("origins$afterMissPickup","method_5694"))return;
  var x=active(item.method_37908(),actor.method_5667());if(x==null||x.pickup==null||actor!=x.actor)return;
  var p=x.pickup;x.pickup=null;var r=p.returned();
  try{
   if(x.closed||x.spent||x.returnClaim==null||!x.host.retainsNativeReturn(x.seat,actor,x.returnClaim,x.world.method_8510())||x.returnedContaminated||x.returned!=r||r.entity()!=item||!r.id().equals(item.method_5667())||p.tick()!=x.world.method_8510()
       ||!item.method_31481()||x.world.method_14190(r.id())!=null||!ModeCaptureMissInventory.same(r.unit(),item.method_6983())
       ||actor.method_31548().field_7545!=p.selected()||!x.current()||!x.wild()||!x.ownedAbsent())return;
   var after=ModeCaptureMissInventory.snapshot(actor);int index=ModeCaptureMissInventory.singleReturn(p.before(),after,r.unit());
   if(index<0||!ModeCaptureMissInventory.same(after,ModeCaptureMissInventory.snapshot(actor))||actor.method_31548().field_7545!=p.selected())return;
   var registry=x.world.method_30349();var beforeSha=ModeCaptureMissInventory.digest(p.before(),p.selected(),registry);
   var afterSha=ModeCaptureMissInventory.digest(after,p.selected(),registry);
   if(beforeSha==null||afterSha==null||beforeSha.equals(afterSha)||!x.current()||!x.wild())return;
   var token=new MissToken(x.seat,x.site,x.paid.projectile().method_5667(),r.id(),x.paid.tick(),r.tick(),p.tick(),p.selected(),index,beforeSha,afterSha,x.debitToken.proofSha(),x.stageKey,x.witnessKey);
   // No native credit/refund/second ball. Hold the same slot and deny further
   // throws until new independently reviewed miss-retirement authority exists.
   x.spent=true;x.missedToken=token;x.host.missedPickup(token,x.returnClaim);
  }catch(Exception|LinkageError denied){/* no fabricated refund */}
 }
 private boolean ownedAbsent()throws Exception{var manager=Cobblemon.INSTANCE.getStorage();var a=NativeOwnedStorageWitness.cached(manager,seat.actor());if(a==null||!absent(a))return false;var b=NativeOwnedStorageWitness.cached(manager,seat.actor());return a.same(b)&&absent(b)&&b.same(NativeOwnedStorageWitness.cached(manager,seat.actor()));}
 private boolean absent(NativeOwnedStorageWitness.Stores q){var party=q.party();var pc=q.pc();if(party.toGappyList().size()!=NativeOwnedStorageWitness.PARTY_SLOTS||pc.getBoxes().isEmpty()||pc.getBoxes().size()>NativeOwnedStorageWitness.MAX_PC_BOXES||pc.getBackupStore()==null||pc.getBackupStore().getPokemon().size()>NativeOwnedStorageWitness.MAX_BACKUP||!NativeOwnedStorageWitness.backupClear(pc.getBackupStore().getPokemon(),Pokemon::getUuid,seat.pokemon()))return false;for(int i=0;i<NativeOwnedStorageWitness.PARTY_SLOTS;i++){var p=party.get(i);if(p!=null&&(!FiftyRegionalAdmission.real(p.getUuid())||seat.pokemon().equals(p.getUuid())))return false;}int b=0;for(var box:pc.getBoxes()){if(box==null||box.getPc()!=pc||box.getBoxNumber()!=b++)return false;for(int i=0;i<NativeOwnedStorageWitness.PC_BOX_SLOTS;i++){var p=box.get(i);if(p!=null&&(!FiftyRegionalAdmission.real(p.getUuid())||seat.pokemon().equals(p.getUuid())))return false;}}return true;}
 public static void released(PokemonEntity target,EmptyPokeBallEntity p){if(p==null||!mixinPath("origins$released","breakFree$lambda$5"))return;var x=active(p);if(x==null||x.spent||!x.failedRoll||x.paid==null||x.paid.projectile()!=p||target!=x.target)return;try{if(!x.current()||!x.wild()||!x.projectile(p)||p.getCapturingPokemon()!=target||p.getCaptureState()!=EmptyPokeBallEntity.CaptureState.BROKEN_FREE||target.getBusyLocks().contains(p)||target.getBeamMode()!=0||!target.getBusyLocks().isEmpty()||!x.ownedAbsent()||!x.current()||!x.wild())return;var t=new Token(x.seat,x.site,p.method_5667(),x.paid.tick(),x.hitTick,x.world.method_8510(),"WILD_RELEASED",false,x.debitToken.proofSha(),x.stageKey,x.witnessKey);x.spent=true;x.terminalToken=t;x.host.outcome(t);}catch(Exception|LinkageError ignored){}}
 MissToken observedMiss(){return missedToken;}
 MissRemovalToken missedRemoval(){return missedRemoval;}
 String terminalSerial()throws Exception{return terminalToken!=null?terminalToken.terminalSerial():missedTerminalSerial;}
 String terminalReason(){return terminalToken!=null?(terminalToken.success()?"NATIVE_CAPTURE":"NATIVE_CAPTURE_FAILED"):missedTerminalSerial!=null?"NATIVE_CAPTURE_MISSED_RETURN":null;}
 void reofferMiss(){if(missedToken!=null)try{host.missedPickup(missedToken,returnClaim);}catch(RuntimeException|LinkageError unavailable){/* same proof held */}}
 void removeMiss(MissRemovalPermit permit,SecretKey ledger)throws Exception{
  if(missedRemoval!=null){try{host.observedMissRemoval(missedRemoval);}catch(RuntimeException|LinkageError unavailable){/* same proof retained */}return;}
  if(closed||removalAttempt||!spent||failedRoll||terminalToken!=null||missedToken==null||permit==null||paid==null||returned==null||hitTick>=0||!server.method_18854())return;
  long now=world.method_8510();
  if(!permit.exact(seat,missedToken,now,ledger)||!missedIdle()||!ownedAbsent()||!missedIdle()||!ownedAbsent()||world.method_8510()!=now||!permit.exact(seat,missedToken,now,ledger))return;
  var proof=new MissRemovalToken(seat,permit.terminalSerial(),now,stageKey,witnessKey,ledger);
  removalAttempt=true;target.method_31472();
  if(target.method_31481()&&loadedAliasAbsent()&&ownedAbsent()&&world.method_8510()==now&&loadedAliasAbsent()&&ownedAbsent()){
    missedTerminalSerial=permit.terminalSerial();missedRemoval=proof;try{host.observedMissRemoval(proof);}catch(RuntimeException|LinkageError unavailable){/* same retained proof */}
  }
 }
 private boolean missedIdle()throws Exception{
  return current()&&wild()&&paid.projectile().method_31481()&&returned.entity().method_31481()&&world.method_14190(returned.id())==null
    &&target.getBusyLocks().isEmpty()&&target.getBeamMode()==0&&target.getBattleId()==null&&!target.isBattling()&&hitTick<0;
 }
 void reofferPaidDebit(){if(debitToken!=null)try{host.observedPaidDebit(debitToken,stockClaim);}catch(RuntimeException|LinkageError unavailable){/* immutable paid debit retained */}}
 void reofferTerminal(){if(terminalToken!=null)try{host.outcome(terminalToken);}catch(RuntimeException|LinkageError unavailable){/* same opaque proof held */}}
 Token observedTerminal(){return terminalToken;}
 Token failedTerminal(){return terminalToken!=null&&!terminalToken.success()?terminalToken:null;}
 RemovalToken failedRemoval(){return removalToken;}
 /** Native thread, one stock discard only after independently signed durable
  * exact failure and two actual idle/owned-absence checks. */
 void removeFailed(RemovalPermit permit,SecretKey ledger)throws Exception{
  if(removalToken!=null){try{host.observedFailedRemoval(removalToken);}catch(RuntimeException|LinkageError unavailable){/* same proof retained */}return;}
  if(closed||removalAttempt||!spent||!failedRoll||terminalToken==null||terminalToken.success()||permit==null||paid==null||!server.method_18854())return;
  long now=world.method_8510();
  if(!permit.exact(seat,terminalToken,now,ledger)||!releasedIdle()||!ownedAbsent()||!releasedIdle()||!ownedAbsent()||world.method_8510()!=now||!permit.exact(seat,terminalToken,now,ledger))return;
  // Preflight token construction/key dependency before one native action;
  // never emit if actual removal or loaded alias/owner read-back fails.
  var proof=new RemovalToken(seat,terminalToken.terminalSerial(),now,stageKey,witnessKey,ledger);
  removalAttempt=true;target.method_31472();
  if(target.method_31481()&&loadedAliasAbsent()&&ownedAbsent()&&world.method_8510()==now&&loadedAliasAbsent()&&ownedAbsent()){
    removalToken=proof;try{host.observedFailedRemoval(proof);}catch(RuntimeException|LinkageError unavailable){/* retained proof */}
  }
 }
 private boolean releasedIdle()throws Exception{
  return current()&&wild()&&paid.projectile().method_31481()&&paid.projectile().getCaptureState()==EmptyPokeBallEntity.CaptureState.BROKEN_FREE
     &&target.getBusyLocks().isEmpty()&&target.getBeamMode()==0&&target.getBattleId()==null&&!target.isBattling();
 }
 private boolean loadedAliasAbsent(){
  int n=0;for(var w:server.method_3738()){
   if(w.method_14190(seat.entity())!=null||w.method_14190(seat.pokemon())!=null)return false;
   for(var e:w.method_27909()){
    if(++n>8192||!FiftyRegionalAdmission.real(e.method_5667())||seat.entity().equals(e.method_5667())||seat.pokemon().equals(e.method_5667()))return false;
    if(e instanceof PokemonEntity p){var m=p.getPokemon();if(m==null||!FiftyRegionalAdmission.real(m.getUuid())||seat.entity().equals(m.getUuid())||seat.pokemon().equals(m.getUuid()))return false;}
   }
  }
  return true;
 }
 boolean queueOnlineOwnedSave(CorrectedCaptureNativeSaveBoundary.Pending p){
  try{
   if(p==null||!"NATIVE_CAPTURE".equals(p.reason())||!savedCandidate(p))return false;
   if(!activeTerminalActor())return CorrectedCaptureOnlineStoreWitness.completedPair(seat,p.terminalSerial());
   var manager=Cobblemon.INSTANCE.getStorage();var stores=NativeOwnedStorageWitness.cached(manager,seat.actor());
   if(stores==null||!stores.same(NativeOwnedStorageWitness.cached(manager,seat.actor())))return false;
   var owned=NativeOwnedStorageWitness.inspectOwned(manager,actor,original,seat.actor(),seat.pokemon(),site.species()).orElse(null);
   if(!NativeOwnedStorageWitness.exactCaptured(owned,seat.actor(),site.level(),seat.ballItem())||!savedCandidate(p))return false;
   return CorrectedCaptureOnlineStoreWitness.request(seat,site,p.terminalSerial(),p.terminalTick(),world.method_8510(),owned.location().name(),stores,world.method_30349(),stageKey,witnessKey,host::observedOnlineStore);
  }catch(Exception|LinkageError denied){return false;}
 }
 /** Read-only retained terminal custody. No actor gameplay admission is
  * derived here: only a live originally authenticated terminal token plus
  * independently revalidated P/B and current stage may request persistence. */
 private boolean activeTerminalActor(){try{return current();}catch(Exception|LinkageError denied){return false;}}
 private boolean terminalCurrent(){
  try{
   long now=world.method_8510();if(closed||!server.method_18854()||!FiftyRegionalAdmission.runtime(server,world)
      ||target.getPokemon()!=original||!seat.entity().equals(target.method_5667())||!seat.pokemon().equals(original.getUuid())||target.method_37908()!=world
      ||!host.exactRetainedBoundObject(seat,target)||!host.independentModeScope(server,world,seat,now))return false;
   var q=host.currentPaidSeat(server,world,actor,target,now);
   return seat.equals(q)&&witness(q,host.witnessTag(q),witnessKey)&&host.exactCorrectedRuntime(server,world,seat.scope(),now);
  }catch(Exception|LinkageError denied){return false;}
 }
 boolean savedCandidate(CorrectedCaptureNativeSaveBoundary.Pending p){
  try{
   if(closed||p==null||!p.exact()||!p.slot().equals(seat.slot())||p.generation()!=seat.generation()||!p.entity().equals(seat.entity())||!p.pokemon().equals(seat.pokemon())
      ||!p.actor().equals(seat.actor())||!p.session().equals(seat.session())||!p.reservation().equals(seat.ballReservation())
      ||!p.terminalSerial().equals(terminalSerial())||!p.reason().equals(terminalReason())||!target.method_31481()||!terminalCurrent()||!loadedAliasAbsent())return false;
   if(missedTerminalSerial!=null)return missedRemoval!=null&&p.terminalTick()==((Number)missedToken.evidence().get("pickupTick")).longValue()&&loadedAliasAbsent()&&terminalCurrent()&&(!activeTerminalActor()||ownedAbsent());
   if(terminalToken==null||p.terminalTick()!=((Number)terminalToken.evidence().get("eventTick")).longValue())return false;
   if(!terminalToken.success())return removalToken!=null&&loadedAliasAbsent()&&terminalCurrent()&&(!activeTerminalActor()||ownedAbsent());
   // Exact complete real async owner store saves may outlive the original
   // logged-in actor. The external exporter still independently verifies both
   // primary bytes and all entity/storage aliases, not merely this memory.
   if(!activeTerminalActor())return seat.actor().equals(original.getOwnerUUID())&&!original.isUncatchable()&&!original.isBattleClone()&&CorrectedCaptureOnlineStoreWitness.completedPair(seat,p.terminalSerial())&&terminalCurrent()&&loadedAliasAbsent();
   var manager=Cobblemon.INSTANCE.getStorage();var species=site.species();
   var a=NativeOwnedStorageWitness.inspectOwned(manager,actor,original,seat.actor(),seat.pokemon(),species).orElse(null);
   var b=NativeOwnedStorageWitness.inspectOwned(manager,actor,original,seat.actor(),seat.pokemon(),species).orElse(null);
   return NativeOwnedStorageWitness.sameOwned(a,b)&&NativeOwnedStorageWitness.exactCaptured(a,seat.actor(),site.level(),seat.ballItem())&&NativeOwnedStorageWitness.exactCaptured(b,seat.actor(),site.level(),seat.ballItem())&&!original.isUncatchable()&&!original.isBattleClone()&&current()&&loadedAliasAbsent();
  }catch(Exception|LinkageError denied){return false;}
 }
 boolean pendingOwned(){return !closed&&terminalToken!=null&&terminalToken.success();}
 boolean closed(){return closed;}
 @Override public synchronized void close(){
  if(closed)return;try{if(!server.method_18854()||world.method_14190(seat.entity())!=null||!host.independentlyRetired(seat,world.method_8510()))return;}
  catch(RuntimeException|LinkageError refused){return;}unsubscribe();
 }
 // Called only by exact retained spawn host during server-stop hook.
 // Unsubscribe without representing retirement or changing the native flag.
 synchronized void stopFence(){if(server.method_18854()&&!closed)unsubscribe();}
 private void unsubscribe(){
  closed=true;CorrectedCaptureOnlineStoreWitness.forget(seat);
  synchronized(CorrectedCaptureNativeObserver.class){var m=ACTIVE.get(server);if(m!=null){m.remove(seat.actor(),this);if(m.isEmpty())ACTIVE.remove(server);}}
  if(hitSub!=null)CobblemonEvents.THROWN_POKEBALL_HIT.unsubscribe(hitSub);
  if(capturedSub!=null)CobblemonEvents.POKEMON_CAPTURED.unsubscribe(capturedSub);
 }
}
