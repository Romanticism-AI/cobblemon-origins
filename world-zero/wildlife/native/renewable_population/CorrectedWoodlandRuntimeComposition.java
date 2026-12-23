package origins.nativeproof;

import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import com.google.gson.Gson;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Whole-MMO corrected Woodland composition boundary. All ten units prepare
 * without mutation, attach inertly, and activate together only under an
 * independent explicit activation signature. No registration at class load. */
public final class CorrectedWoodlandRuntimeComposition {
 public enum Kind{ORIGIN,CHARACTER_PROFILE,PARTY_DUNGEON,POPULATION,COMBAT_BOND,EQUIPMENT,REWARDS,CAPTURE,PROFESSION_ECONOMY,PRESENTATION}
 /** Explicit dependency order; durable stock authority precedes Capture,
  * actual profile precedes gear/Bond, and all gameplay precedes presentation. */
 static final List<Kind> ORDER=List.of(Kind.ORIGIN,Kind.CHARACTER_PROFILE,Kind.PROFESSION_ECONOMY,Kind.EQUIPMENT,Kind.COMBAT_BOND,Kind.POPULATION,Kind.CAPTURE,Kind.PARTY_DUNGEON,Kind.REWARDS,Kind.PRESENTATION);
 private static final AtomicBoolean USED=new AtomicBoolean();
 private static final String DOMAIN="ORIGINS-CORRECTED-WOODLAND-COMPOSITION-ACTIVATION-V2";
 public record Prepared(Kind kind,CorrectedNativeOwnerFence.Scope scope,String adapterHash,Object receipt,CorrectedNativeOwnerFence ownerFence){}
 public interface Unit{
  /** Read-only exact current source and dependency validation. */
  Prepared prepare(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence.Scope exact,CorrectedNativeOwnerFence fence);
  /** Register only inert callbacks, guarded by the precise token. */
  boolean attach(MinecraftServer server,class_3218 world,Token inactive,Prepared own);
  void join(MinecraftServer server,class_3222 player,Token active);
  void leave(MinecraftServer server,class_3222 player,Token active);
  void tick(MinecraftServer server,Token active);
  /** Independently verified actual unit is fully armed after first synchronous
   * active tick, while zero clients have entered. A default cannot authorize. */
  boolean activated(Token active);
  void retire();
 }
 public interface Operator{
  String compositionPublicKeySha(CorrectedNativeOwnerFence.Scope exact);
  boolean exactActive(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence.Scope exact,Map<Kind,String> adapters,String loadedWitness);
  boolean authenticated(MinecraftServer server,class_3222 player,CorrectedNativeOwnerFence.Scope scope);
 }
 public static final class Token{
  private final CorrectedWoodlandRuntimeComposition owner;
  private Token(CorrectedWoodlandRuntimeComposition c){owner=c;}
  public boolean current(MinecraftServer s,CorrectedNativeOwnerFence.Scope scope){return owner.live.get()&&s==owner.server&&s.method_18854()&&owner.scope.equals(scope)&&Stage33OwnerFreezeHooks.installedCorrectedExact(s,owner.fence)&&owner.exactCurrent();}
  public boolean active(){return owner.live.get();}
  String originGatePublicKeySha(CorrectedNativeOwnerFence.Scope scope){return current(owner.server,scope)?owner.op.compositionPublicKeySha(scope):null;}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence.Scope scope;private final CorrectedNativeOwnerFence fence;
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final Operator op;
 private final Map<Kind,Unit> units;private final Map<Kind,String> adapters;private final String loadedWitness;private final AtomicBoolean live=new AtomicBoolean();private final AtomicBoolean retired=new AtomicBoolean();private final Token token;private volatile long expires;private CorrectedAlphaRules alphaRules;private final Map<UUID,class_3222> online=new HashMap<>();
 private CorrectedWoodlandRuntimeComposition(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,Operator op,Map<Kind,Unit> units,Map<Kind,String> adapters,String loaded,long expires){this.server=server;this.world=world;scope=fence.scope();this.fence=fence;this.permit=permit;this.files=files;this.code=code;this.op=op;this.units=Map.copyOf(units);this.adapters=Map.copyOf(adapters);loadedWitness=loaded;this.expires=expires;token=new Token(this);}
 static String sha(byte[] b){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}catch(GeneralSecurityException e){throw new IllegalStateException(e);}}
 static boolean hash(String x){return x!=null&&x.matches("[a-f0-9]{64}")&&!x.equals("0".repeat(64));}
 static Map<String,String> names(Map<Kind,String> a){var out=new TreeMap<String,String>();a.forEach((k,v)->out.put(k.name(),v));return out;}
 static boolean exactAdapters(Map<Kind,String> a,Map<?,?> codePins){return a!=null&&a.keySet().equals(EnumSet.allOf(Kind.class))&&a.values().stream().allMatch(CorrectedWoodlandRuntimeComposition::hash)&&new HashSet<>(a.values()).size()==Kind.values().length&&codePins!=null&&names(a).equals(codePins);}
 /** Fresh loaded observations contain world ticks, but independent signatures
  * bind stable registry/root/boot identity. Re-observation at install still
  * requires current zero-player native state; an old tick is never authority. */
 static String stableLoadedIdentity(Map<String,Object> fields){
  if(fields==null||!fields.keySet().equals(Set.of("scope","boot","tick","orderedEnabled","candidateRuntimeSha","adapterReviewSha","permitSha","root","sourcePins","observation"))||!(fields.get("tick") instanceof Long t)||t<0||!"ZERO_CLIENT_NATIVE_PROVIDER_REGISTRY_ONLY".equals(fields.get("observation")))throw new IllegalArgumentException("actual exact loaded identity fields required");
  var stable=new TreeMap<String,Object>(fields);stable.remove("tick");
  return sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-CORRECTED-WOODLAND-STABLE-NATIVE-LOADED-IDENTITY-V1",stable)));
 }
 static byte[] activation(CorrectedNativeOwnerFence.Scope scope,Map<Kind,String> adapters,String permitSha,String codeMarker,String loaded,String boot,long issued,long expires){
  if(scope==null||!scope.valid()||!Woodland43NativeRoster.REVIEW_STAGE.equals(scope.stage())||!exactAdapters(adapters,adapters==null?null:names(adapters))||!hash(permitSha)||!hash(codeMarker)||!hash(loaded)||boot==null||issued<0||expires<issued||expires-issued>14400)throw new IllegalArgumentException("exact bounded composition activation");
  var d=new TreeMap<String,Object>();d.put("world",scope.world().toString());d.put("deployment",scope.deployment().toString());d.put("stage",scope.stage());d.put("geometry",scope.geometry());d.put("packset",scope.packset());d.put("runtime",scope.runtime());d.put("adapters",names(adapters));d.put("permitSha",permitSha);d.put("codeMarkerSha",codeMarker);d.put("stableLoadedIdentitySha",loaded);d.put("boot",boot);d.put("issued",issued);d.put("expires",expires);
  return new Gson().toJson(List.of(DOMAIN,d)).getBytes(java.nio.charset.StandardCharsets.US_ASCII);
 }
 static boolean signature(byte[] raw,byte[] sig,byte[] der,String independentPin){try{if(raw==null||sig==null||sig.length!=64||der==null||der.length<1||der.length>256||!hash(independentPin)||!independentPin.equals(sha(der)))return false;var k=KeyFactory.getInstance("Ed25519").generatePublic(new X509EncodedKeySpec(der));var v=Signature.getInstance("Ed25519");v.initVerify(k);v.update(raw);return v.verify(sig);}catch(GeneralSecurityException|RuntimeException e){return false;}}
 static boolean exactPrepared(CorrectedNativeOwnerFence.Scope scope,CorrectedNativeOwnerFence fence,Map<Kind,Prepared> p,Map<Kind,String> adapters){
  return scope!=null&&scope.valid()&&p!=null&&adapters!=null&&p.keySet().equals(EnumSet.allOf(Kind.class))&&adapters.keySet().equals(p.keySet())&&p.entrySet().stream().allMatch(e->e.getValue()!=null&&e.getValue().kind()==e.getKey()&&scope.equals(e.getValue().scope())&&fence!=null&&e.getValue().ownerFence()==fence&&adapters.get(e.getKey()).equals(e.getValue().adapterHash())&&e.getValue().receipt()!=null)&&p.values().stream().map(Prepared::receipt).distinct().count()==Kind.values().length;
 }
 private boolean exactCurrent(){
  try{return !retired.get()&&server.method_18854()&&Instant.now().getEpochSecond()<=expires&&fence.accepts(server,scope)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(server,world,files,permit)&&op.exactActive(server,world,scope,adapters,loadedWitness)&&CorrectedAlphaRules.currentSettings(server,world)&&(alphaRules==null||alphaRules.ready());}
  catch(RuntimeException|LinkageError e){return false;}
 }
 private boolean current(){if(!live.get()||!exactCurrent()){retire();return false;}return true;}
 static void deny(class_3222 p){if(p!=null&&p.field_13987!=null)try{p.field_13987.method_52396(class_2561.method_43470("ORIGINS private alpha runtime unavailable. Reconnect when the reviewed runtime is ready."));}catch(RuntimeException|LinkageError refused){}}
 private void join(class_3222 p){
  if(!current()||p==null||!op.authenticated(server,p,scope)||fence.frozen(p.method_5667())){deny(p);return;}
  try{var old=online.putIfAbsent(p.method_5667(),p);if(old==p)return;if(old!=null){deny(p);return;}for(var k:ORDER){if(!current()){deny(p);return;}units.get(k).join(server,p,token);}}
  catch(RuntimeException|LinkageError e){retire();}
 }
 private void leave(class_3222 p){if(p==null||!online.remove(p.method_5667(),p))return;fence.lost(p.method_5667());if(!current())return;try{for(var k:ORDER){if(!current())return;units.get(k).leave(server,p,token);}}catch(RuntimeException|LinkageError e){retire();}}
 private void respawn(class_3222 before,class_3222 after){
  if(!current()||before==null||after==null||before==after||!before.method_5667().equals(after.method_5667())||online.get(before.method_5667())!=before||before.field_13987!=after.field_13987||before.method_45163()==null||after.method_45163()==null||!before.method_45163().comp_1085().equals(after.method_45163().comp_1085())||!op.authenticated(server,after,scope)){deny(after);return;}
  leave(before);if(!live.get()||fence.frozen(after.method_5667())){deny(after);return;}join(after);
 }
 private void tick(){if(!current())return;try{for(var k:ORDER){if(!current())return;units.get(k).tick(server,token);}}catch(RuntimeException|LinkageError e){retire();}}
 /** Signed same-scope extension; no new adapters, no token replacement,
  * no owner lock release, and no resurrection of a retired composition. */
 public boolean renew(byte[] sig,byte[] independentDer,long issued,long nextExpiry){
  long now=Instant.now().getEpochSecond();
  if(!live.get()||!exactCurrent()||now<issued||now>nextExpiry||nextExpiry<=expires||nextExpiry-issued>14400||!(code.fields().get("markerSha") instanceof String marker))return false;
  try{if(!signature(activation(scope,adapters,permit.payloadSha(),marker,loadedWitness,permit.boot().toString(),issued,nextExpiry),sig,independentDer,op.compositionPublicKeySha(scope))||!op.exactActive(server,world,scope,adapters,loadedWitness))return false;expires=nextExpiry;return true;}catch(RuntimeException|LinkageError e){return false;}
 }
 public boolean liveOnNativeThread(){return server.method_18854()&&live.get()&&!retired.get();}
 public void retire(){boolean wasLive=live.getAndSet(false);if(!retired.compareAndSet(false,true))return;
  if(server.method_18854()){if(wasLive)for(var p:List.copyOf(server.method_3760().method_14571()))deny(p);online.clear();}
  if(alphaRules!=null)alphaRules.close();Stage33OwnerFreezeHooks.retireCorrected(server,fence);for(var u:units.values())try{u.retire();}catch(RuntimeException|LinkageError refused){/* each unit still retired independently */}}
 public static CorrectedWoodlandRuntimeComposition install(boolean requested,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence,Operator op,Map<Kind,Unit> units,byte[] sig,byte[] independentDer,long issued,long expires){
  if(!requested)return null;
  long now=Instant.now().getEpochSecond();if(s==null||w==null||fence==null||op==null||permit==null||code==null||files==null||units==null||!units.keySet().equals(EnumSet.allOf(Kind.class))||!s.method_18854()||s.method_3788()!=0||now<issued||now>expires||expires-issued>14400||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedWoodlandRuntimeComposition.class)||!code.matchesActualClassOrigin(CorrectedAlphaRules.class)||!code.matchesActualClassOrigin(NativeCuratedStockRules.class)||!code.matchesActualClassOrigin(NativeCuratedClimateRules.class)||!CorrectedAlphaRules.currentSettings(s,w)||!fence.accepts(s,fence.scope()))return null;
  var scope=fence.scope();var p=permit.scope();if(!p.exact()||!scope.world().equals(p.world())||!scope.deployment().equals(p.deployment())||!scope.stage().equals(p.reviewStage())||!scope.geometry().equals(p.geometry())||!scope.packset().equals(p.providerPackset())||!scope.runtime().equals(permit.candidateRuntimeSha()))return null;
  var nativeLoaded=Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit);if(nativeLoaded==null)return null;
  String loaded=stableLoadedIdentity(nativeLoaded.fields());var exact=code.fields();if(!(exact.get("adapterPins") instanceof Map<?,?> cp)||!(exact.get("markerSha") instanceof String marker))return null;
  var intended=new EnumMap<Kind,String>(Kind.class);for(var k:Kind.values()){if(!(cp.get(k.name()) instanceof String h))return null;intended.put(k,h);}
  if(!exactAdapters(intended,cp)||!signature(activation(scope,intended,permit.payloadSha(),marker,loaded,permit.boot().toString(),issued,expires),sig,independentDer,op.compositionPublicKeySha(scope))||!op.exactActive(s,w,scope,intended,loaded))return null;
  var prepared=new EnumMap<Kind,Prepared>(Kind.class);try{for(var k:Kind.values()){var u=units.get(k);if(u==null||!code.matchesActualClassOrigin(u.getClass()))return null;prepared.put(k,u.prepare(s,w,scope,fence));}}catch(RuntimeException|LinkageError e){return null;}
  if(!exactPrepared(scope,fence,prepared,intended)||!USED.compareAndSet(false,true))return null;
  var c=new CorrectedWoodlandRuntimeComposition(s,w,fence,permit,files,code,op,units,intended,loaded,expires);
  try{
   if(!Stage33OwnerFreezeHooks.attachCorrected(s,scope,fence))throw new IllegalStateException("corrected actual owner freeze hooks missing");
   for(var k:Kind.values())if(!units.get(k).attach(s,w,c.token,prepared.get(k))||c.token.active())throw new IllegalStateException("inert corrected adapter registration refused");
   ServerPlayConnectionEvents.JOIN.register((handler,sender,nativeServer)->{if(nativeServer==s&&c.live.get())c.join(handler.method_32311());});
   ServerPlayerEvents.AFTER_RESPAWN.register((oldPlayer,newPlayer,alive)->{if(c.live.get())c.respawn(oldPlayer,newPlayer);else deny(newPlayer);});
   ServerPlayConnectionEvents.DISCONNECT.register((handler,nativeServer)->{if(nativeServer==s&&c.live.get())c.leave(handler.method_32311());});
   ServerTickEvents.END_SERVER_TICK.register(nativeServer->{if(nativeServer==s&&c.live.get())c.tick();});
   if(!c.exactCurrent())throw new IllegalStateException("composition changed before final activation");
   // Same game-thread call: no JOIN or main tick may interleave after token
   // issue but before every unit has actually completed its first activation.
   c.alphaRules=CorrectedAlphaRules.mount(s,w);if(c.alphaRules==null)throw new IllegalStateException("curated alpha rules not mounted");
   c.live.set(true);c.tick();
   if(!c.live.get()||s.method_3788()!=0||!c.exactCurrent())throw new IllegalStateException("corrected zero-client first activation failed");
   for(var k:Kind.values())if(!units.get(k).activated(c.token))throw new IllegalStateException("unit did not arm "+k);
   if(!c.exactCurrent())throw new IllegalStateException("corrected activation receipt changed");
   return c;
  }catch(RuntimeException|LinkageError failed){c.retire();return null;}
 }
}
