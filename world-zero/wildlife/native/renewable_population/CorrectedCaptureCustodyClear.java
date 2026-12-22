package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.google.gson.*;
import com.cobblemon.mod.common.api.storage.adapter.flatfile.NBTStoreAdapter;
import com.cobblemon.mod.common.api.storage.factory.FileBackedPokemonStoreFactory;
import com.cobblemon.mod.common.api.storage.party.PlayerPartyStore;
import com.cobblemon.mod.common.api.storage.pc.PCStore;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.io.ByteArrayOutputStream;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import javax.crypto.SecretKey;
import net.minecraft.*;
/** Post-retirement custody marker clear. Requires independent signed source
 * permit, current actual authenticated owner and exact one native stored
 * specimen, then actual stock Party/PC save callback. No disk on game thread. */
public final class CorrectedCaptureCustodyClear {
 public static final String ACK="ORIGINS-STAGE33-CORRECTED-CAPTURE-CUSTODY-CLEAR-ACK-V1";
 public static final String PERMIT="ORIGINS-STAGE33-CORRECTED-CAPTURE-CUSTODY-CLEAR-PERMIT-V1",STORE="ORIGINS-STAGE33-CORRECTED-CAPTURE-CUSTODY-CLEAR-STORE-V1";
 public record Permit(CorrectedCaptureNativeObserver.Seat seat,String preparedSha,String terminalSerial,String retirementSha,UUID currentSession,UUID nonce,String species,int level,long observed,long expires,boolean recoverAbsent,byte[] tag){
  public Permit{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
  public byte[] payload(){return scopedCanonical(List.of(PERMIT,Map.ofEntries(Map.entry("seat",seat.fields()),Map.entry("preparedSha",preparedSha),Map.entry("terminalSerial",terminalSerial),Map.entry("retirementSha",retirementSha),Map.entry("currentSession",FiftyRegionalAdmission.hex(currentSession)),Map.entry("nonce",FiftyRegionalAdmission.hex(nonce)),Map.entry("species",species),Map.entry("level",level),Map.entry("observed",observed),Map.entry("expires",expires),Map.entry("recoverAbsent",recoverAbsent))));}
  boolean exact(long tick,SecretKey key){try{return seat!=null&&seat.valid()&&FiftyRegionalAdmission.digest(preparedSha)&&FiftyRegionalAdmission.digest(terminalSerial)&&FiftyRegionalAdmission.digest(retirementSha)&&FiftyRegionalAdmission.real(currentSession)&&FiftyRegionalAdmission.real(nonce)&&!List.of(seat.entity(),seat.pokemon(),seat.actor(),seat.session(),seat.ballReservation(),currentSession).contains(nonce)&&species!=null&&species.matches("cobblemon:[a-z0-9_]+")&&level>=1&&level<=10&&observed<=tick&&tick<=expires&&expires-observed<=20&&ModeCaptureSpawnProof.authentic(key,payload(),tag);}catch(Exception denied){return false;}}
 }
 public record Ack(CorrectedOriginScope scope,String slot,long generation,UUID actor,UUID pokemon,UUID nonce,String permitSha,String savedSha,long issued,long expires,byte[] tag){
  public Ack{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}
  byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(ACK,Map.ofEntries(Map.entry("scope",CorrectedCaptureNativeObserver.modeScope(scope)),Map.entry("slot",slot),Map.entry("generation",generation),Map.entry("actor",FiftyRegionalAdmission.hex(actor)),Map.entry("pokemon",FiftyRegionalAdmission.hex(pokemon)),Map.entry("nonce",FiftyRegionalAdmission.hex(nonce)),Map.entry("permitSha",permitSha),Map.entry("savedSha",savedSha),Map.entry("issued",issued),Map.entry("expires",expires))));}
 }
 private static byte[] scopedCanonical(Object value){return CorrectedCaptureBallFingerprint.canonical(new GsonBuilder().disableHtmlEscaping().create().toJsonTree(value)).getBytes(java.nio.charset.StandardCharsets.US_ASCII);}
 private static String str(JsonObject o,String k){return ModeV2DeploymentPermit.str(o,k);}
 private static long n(JsonObject o,String k){return ModeV2DeploymentPermit.num(o,k);}
 private static UUID id(JsonObject o,String k){return ModeV2DeploymentPermit.uid(o,k);}
 private static boolean scope(JsonObject o,CorrectedOriginScope scope){var exact=CorrectedCaptureNativeObserver.modeScope(scope);ModeV2DeploymentPermit.exact(o,exact.keySet());return exact.entrySet().stream().allMatch(e->e.getValue().equals(str(o,e.getKey())));}
 private static JsonObject parse(byte[] raw,byte[] tag,SecretKey key,String domain)throws Exception{
  if(raw==null||raw.length<1||raw.length>32768||!ModeCaptureSpawnProof.authentic(key,raw,tag))throw new IllegalArgumentException("wrong exact marker-clear source key");
  var a=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();if(a.size()!=2||!domain.equals(a.get(0).getAsString()))throw new IllegalArgumentException("wrong marker-clear scope");return a.get(1).getAsJsonObject();
 }
 public static Permit verifyPermit(CorrectedOriginScope scope,byte[] raw,byte[] tag,SecretKey key,long now){
  try{if(scope==null||!scope.exact())return null;var o=parse(raw,tag,key,PERMIT);ModeV2DeploymentPermit.exact(o,Set.of("seat","preparedSha","terminalSerial","retirementSha","currentSession","nonce","species","level","observed","expires","recoverAbsent"));var s=o.getAsJsonObject("seat");ModeV2DeploymentPermit.exact(s,Set.of("scope","slot","generation","actor","session","entity","pokemon","ballReservation","paidBallProofSha","unitFingerprint","ballItem","witness"));if(!scope(s.getAsJsonObject("scope"),scope)||!o.get("recoverAbsent").isJsonPrimitive()||!o.get("recoverAbsent").getAsJsonPrimitive().isBoolean())return null;
   var seat=new CorrectedCaptureNativeObserver.Seat(scope,str(s,"slot"),n(s,"generation"),id(s,"actor"),id(s,"session"),id(s,"entity"),id(s,"pokemon"),id(s,"ballReservation"),str(s,"paidBallProofSha"),str(s,"unitFingerprint"),str(s,"ballItem"),str(s,"witness"));
   var p=new Permit(seat,str(o,"preparedSha"),str(o,"terminalSerial"),str(o,"retirementSha"),id(o,"currentSession"),id(o,"nonce"),str(o,"species"),Math.toIntExact(n(o,"level")),n(o,"observed"),n(o,"expires"),o.get("recoverAbsent").getAsBoolean(),tag);
   return p.exact(now,key)&&Arrays.equals(raw,p.payload())?p:null;
  }catch(Exception|LinkageError denied){return null;}
 }
 public static Ack verifyAck(CorrectedOriginScope scope,byte[] raw,byte[] tag,SecretKey key,long now){
  try{if(scope==null||!scope.exact())return null;var o=parse(raw,tag,key,ACK);ModeV2DeploymentPermit.exact(o,Set.of("scope","slot","generation","actor","pokemon","nonce","permitSha","savedSha","issued","expires"));if(!scope(o.getAsJsonObject("scope"),scope))return null;
   var a=new Ack(scope,str(o,"slot"),n(o,"generation"),id(o,"actor"),id(o,"pokemon"),id(o,"nonce"),str(o,"permitSha"),str(o,"savedSha"),n(o,"issued"),n(o,"expires"),tag);
   return a.issued()<=now&&a.expires()>=now&&a.expires()-a.issued()<=20&&FiftyRegionalAdmission.digest(a.permitSha())&&FiftyRegionalAdmission.digest(a.savedSha())&&Arrays.equals(raw,a.payload())?a:null;
  }catch(Exception|LinkageError denied){return null;}
 }
 public interface Host{
  /** Actual independent worker verifies retired exact source and outstanding clear permit. */
  boolean current(Permit q,class_3218 w,class_3222 p,long tick);
  void completed(Token q);
  void uncertain(Permit q);
 }
 private record Pending(Permit permit,CorrectedOrdinarySiteCatalog.Site site,String permitSha,long clearTick,String location,Object adapter,SecretKey key,Consumer<Token> callback){}
 private static final Map<UUID,Pending> PENDING=new ConcurrentHashMap<>();
 private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
 private CorrectedCaptureCustodyClear(){}
 public static final class Token{
  private final Map<String,Object> fields;private final byte[] key;
  private Token(Pending p,String kind,String presence,String serialized){var q=p.permit();var s=q.seat();fields=Map.ofEntries(Map.entry("schema",STORE),Map.entry("scope",CorrectedCaptureNativeObserver.modeScope(s.scope())),Map.entry("slot",s.slot()),Map.entry("generation",s.generation()),Map.entry("actor",FiftyRegionalAdmission.hex(s.actor())),Map.entry("entity",FiftyRegionalAdmission.hex(s.entity())),Map.entry("pokemon",FiftyRegionalAdmission.hex(s.pokemon())),Map.entry("session",FiftyRegionalAdmission.hex(q.currentSession())),Map.entry("nonce",FiftyRegionalAdmission.hex(q.nonce())),Map.entry("permitSha",p.permitSha()),Map.entry("clearTick",p.clearTick()),Map.entry("location",p.location()),Map.entry("store",kind),Map.entry("presence",presence),Map.entry("serializedPrimarySha",serialized));key=p.key().getEncoded().clone();}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(fields);}
  public Map<String,Object> fields(){return fields;}
  public byte[] seal(SecretKey k)throws Exception{if(!ModeCaptureSpawnProof.key(k)||!java.security.MessageDigest.isEqual(key,k.getEncoded()))throw new IllegalArgumentException("exact independent clear storage signer");return ModeCaptureSpawnProof.mac(k,payload());}
 }
 public static boolean clear(Permit q,CorrectedOrdinarySiteCatalog.Site site,class_3218 w,class_3222 p,SecretKey permitKey,SecretKey storeKey,Host host){
  boolean changed=false;try{
   if(q==null||site==null||!site.slot().equals(q.seat().slot())||!site.species().equals(q.species())||site.level()!=q.level()||w==null||p==null||host==null||!w.method_8503().method_18854()||p.method_37908()!=w||p.method_45163()==null||!q.currentSession().equals(p.method_45163().comp_1085())||!q.seat().actor().equals(p.method_5667())||!ModeCaptureSpawnProof.distinct(permitKey,storeKey)||!q.exact(w.method_8510(),permitKey)||!host.current(q,w,p,w.method_8510())||!CorrectedCaptureOnlineStoreWitness.transformed())return false;
   var actor=q.seat().actor();var manager=Cobblemon.INSTANCE.getStorage();var stores=NativeOwnedStorageWitness.cached(manager,actor);
   var first=NativeOwnedStorageWitness.inspectOwned(manager,p,null,actor,q.seat().pokemon(),q.species()).orElse(null);var second=NativeOwnedStorageWitness.inspectOwned(manager,p,null,actor,q.seat().pokemon(),q.species()).orElse(null);
   if(stores==null||!stores.same(NativeOwnedStorageWitness.cached(manager,actor))||!NativeOwnedStorageWitness.sameOwned(first,second)||!NativeOwnedStorageWitness.exactCaptured(first,actor,q.level(),q.seat().ballItem()))return false;
   var mon=NativeOwnedStorageWitness.exactPokemon(first);
   if(mon==null||mon.getEntity()!=null&&mon.getEntity().method_5805()||!host.current(q,w,p,w.method_8510()))return false;
   var factory=(FileBackedPokemonStoreFactory<?>)stores.factory();var f=FileBackedPokemonStoreFactory.class.getDeclaredField("adapter");if(!f.trySetAccessible())return false;var adapter=f.get(factory);if(adapter==null||adapter.getClass()!=NBTStoreAdapter.class)return false;
   long tick=w.method_8510();var prior=PENDING.get(actor);if(prior==null&&PENDING.size()>=100)return false;if(prior!=null&&(prior.permit().nonce().equals(q.nonce())||tick-prior.clearTick()<100))return false;
   var pending=new Pending(q,site,ModeCaptureSpawnProof.serial(q.payload()),tick,first.location().name(),adapter,storeKey,host::completed);
   if(!CorrectedCaptureCustodyMarker.clear(mon,q.seat(),q.preparedSha(),q.recoverAbsent()))return false;changed=true;PENDING.put(actor,pending);
   var after=NativeOwnedStorageWitness.inspectOwned(manager,p,mon,actor,q.seat().pokemon(),q.species()).orElse(null);
   if(!NativeOwnedStorageWitness.sameOwned(first,after)||!NativeOwnedStorageWitness.exactCaptured(after,actor,q.level(),q.seat().ballItem())||CorrectedCaptureCustodyMarker.present(mon)||!host.current(q,w,p,tick))throw new IllegalStateException("actual custody clear readback failed");
   factory.save(stores.party(),w.method_30349());factory.save(stores.pc(),w.method_30349());return true;
  }catch(Exception|LinkageError denied){if(changed&&host!=null)host.uncertain(q);return false;}
 }
 private static boolean actualSavePath(){return WALK.walk(frames->frames.limit(18).anyMatch(f->f.getDeclaringClass()==FileBackedPokemonStoreFactory.class&&(f.getMethodName().equals("save$lambda$0")&&f.getByteCodeIndex()==16||f.getMethodName().equals("saveAll$lambda$1")&&f.getByteCodeIndex()==63)));}
 private static boolean markerAbsent(class_2487 root,String kind,UUID id){
  try{if("PARTY".equals(kind)){for(int i=0;i<6;i++)if(!memberAbsent(root.method_10562("Slot"+i),id))return false;}
   else if("PC".equals(kind)){for(int b=0;b<root.method_10568("BoxCount");b++){var box=root.method_10562("Box"+b);for(int i=0;i<30;i++)if(!memberAbsent(box.method_10562("Slot"+i),id))return false;}}else return false;return true;
  }catch(RuntimeException denied){return false;}
 }
 private static boolean memberAbsent(class_2487 n,UUID id){return !n.method_25928("UUID")||!id.equals(n.method_25926("UUID"))||!n.method_10562("PersistentData").method_10545(CorrectedCaptureCustodyMarker.KEY);}
 public static void completed(Object adapter,Class<?> store,UUID owner,Object detached){
  if(adapter==null||adapter.getClass()!=NBTStoreAdapter.class||owner==null||!(detached instanceof class_2487 n)||!actualSavePath())return;
  var q=PENDING.get(owner);if(q==null||q.adapter()!=adapter)return;try{
   var p=q.permit();var site=q.site();
   String label=store==PlayerPartyStore.class?"PARTY":store==PCStore.class?"PC":null;if(label==null)return;
   String presence=CorrectedCaptureOnlineStoreWitness.presence(n,label,p.seat(),site,q.location());if(presence==null||!markerAbsent(n,label,p.seat().pokemon()))return;
   var out=new ByteArrayOutputStream();class_2507.method_10634(n,out);var bytes=out.toByteArray();if(bytes.length==0||bytes.length>24_000_000||PENDING.get(owner)!=q)return;
   q.callback().accept(new Token(q,label,presence.equals("PRESENT")?"PRESENT_CLEARED":"ABSENT",ModeCaptureSpawnProof.serial(bytes)));
  }catch(Exception|LinkageError denied){/* actual independent store completion remains held */}
 }
 public static boolean forget(Ack a,long now,SecretKey key){try{if(a==null||a.scope()==null||!a.scope().exact()||a.issued()>now||a.expires()<now||a.expires()-a.issued()>20||!FiftyRegionalAdmission.digest(a.savedSha())||!ModeCaptureSpawnProof.authentic(key,a.payload(),a.tag()))return false;var p=PENDING.get(a.actor());return p!=null&&p.permit().seat().scope().equals(a.scope())&&p.permit().seat().slot().equals(a.slot())&&p.permit().seat().generation()==a.generation()&&p.permit().seat().pokemon().equals(a.pokemon())&&p.permit().nonce().equals(a.nonce())&&p.permitSha().equals(a.permitSha())&&PENDING.remove(a.actor(),p);}catch(Exception denied){return false;}}
}
