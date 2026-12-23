package origins.qa.lifecycle;
import java.util.*;
import java.net.InetSocketAddress;
import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import java.time.Instant;
import javax.crypto.SecretKey;
import com.google.gson.Gson;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;

/** Distinct corrected 43+core shared owner fence. No old Stage33 permit can
 * enter, and a read-only code witness by itself cannot attach this fence. */
public final class CorrectedNativeOwnerFence {
 public record Scope(UUID world,UUID deployment,String stage,String geometry,String packset,String runtime){
  public boolean valid(){return world!=null&&deployment!=null&&!world.equals(deployment)&&!world.equals(new UUID(0,0))&&!deployment.equals(new UUID(0,0))&&stage!=null&&CorrectedOwnerPermit.GEOMETRY.containsKey(stage)&&CorrectedOwnerPermit.GEOMETRY.get(stage).equals(geometry)&&CorrectedOwnerPermit.PACKSET.equals(packset)&&CorrectedOwnerPermit.hash(runtime);}
  Map<String,Object> fields(){var m=new TreeMap<String,Object>();m.put("world",world.toString());m.put("deployment",deployment.toString());m.put("stage",stage);m.put("geometry",geometry);m.put("packset",packset);m.put("runtime",runtime);return m;}
 }
 public interface Host{
  boolean exactDeployment(MinecraftServer s,class_3218 w,Scope scope);
  /** Independently provisioned active-operator key pin, not a caller-generated key. */
  String activationPublicKeySha(Scope scope);
  boolean originalAuthenticated(MinecraftServer s,class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan);
  boolean safeToFreeze(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan);
  boolean durableRecovered(CorrectedOwnerPermit.Permit permit);
  boolean durableReleased(CorrectedOwnerPermit.Permit permit);
  /** Implement only via independent corrected capture native observer and
   * exact durable stock STARTED lease. Default denies all packet exceptions. */
  default boolean exactPaidThrowInput(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,int selected,String unit){return false;}
  default boolean exactPaidReturnPickup(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,class_1542 object,String unit){return false;}
 }
 private enum Phase{RESERVED,STARTED,QUARANTINED}
 private static final class Entry{
  final CorrectedOwnerPermit.Plan plan;final Object generation=new Object();Phase phase=Phase.RESERVED;
  boolean used,inputClaimed;long installedTick=-1;class_3222 player;class_7822 session;class_2535 connection;
  Entry(CorrectedOwnerPermit.Plan p){plan=p;}
 }
 public static final class WriteToken{
  private final CorrectedNativeOwnerFence fence;private final UUID owner;private final Object generation;
  private final CorrectedOwnerPermit.Plan plan;
  private WriteToken(CorrectedNativeOwnerFence f,Entry e){fence=f;owner=e.plan.owner();generation=e.generation;plan=e.plan;}
  public CorrectedOwnerPermit.Plan plan(){return plan;}
 }
 public static final String ACTIVATE="ORIGINS-CORRECTED-OWNER-FENCE-ACTIVATION-V1";
 private static final Gson GSON=new Gson();
 private final MinecraftServer server;private final class_3218 world;private final Scope scope;
 private final SecretKey coordinator;private final Host host;private volatile long expires;
 private final Map<UUID,Entry> locks=new HashMap<>();
 private CorrectedNativeOwnerFence(MinecraftServer s,class_3218 w,Scope scope,SecretKey k,Host h,long expires){server=s;world=w;this.scope=scope;coordinator=k;host=h;this.expires=expires;}
 static byte[] activationPayload(Scope scope,String permitSha,String markerSha,long issued,long expires){
  var m=new TreeMap<String,Object>();m.put("scope",scope.fields());m.put("permitSha",permitSha);m.put("markerSha",markerSha);m.put("issued",issued);m.put("expires",expires);m.put("purpose","EXPLICIT_CORRECTED_OWNER_FENCE_ACTIVATION");
  return GSON.toJson(List.of(ACTIVATE,m)).getBytes(java.nio.charset.StandardCharsets.US_ASCII);
 }
 private static String keySha(byte[] der){try{return der==null?null:HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(der));}catch(GeneralSecurityException e){return null;}}
 static boolean signature(byte[] payload,byte[] tag,byte[] der){
  try{if(payload==null||tag==null||tag.length!=64||der==null||der.length>256)return false;var k=KeyFactory.getInstance("Ed25519").generatePublic(new X509EncodedKeySpec(der));var v=Signature.getInstance("Ed25519");v.initVerify(k);v.update(payload);return v.verify(tag);}catch(GeneralSecurityException e){return false;}
 }
 private static boolean codeScope(Scope s,Full43RuntimeCodeWitness.Witness witness){
  if(s==null||!s.valid()||witness==null)return false;
  var f=witness.fields();if(!(f.get("scope") instanceof Map<?,?> m))return false;
  return s.world().toString().replace("-","").equals(m.get("world"))&&s.deployment().toString().replace("-","").equals(m.get("deployment"))&&s.stage().equals(m.get("reviewStage"))&&s.geometry().equals(m.get("geometry"))&&s.packset().equals(m.get("providerPackset"))&&s.runtime().equals(f.get("runtimeJarSha"));
 }
 public static CorrectedNativeOwnerFence candidate(boolean requested,MinecraftServer s,class_3218 w,Scope scope,SecretKey coordinator,Host host,Full43RuntimeCodeWitness.Witness code,byte[] activationSignature,byte[] independentPublicKey,long issued,long expires)throws Exception{
  if(!requested)return null;
  long now=Instant.now().getEpochSecond();
  if(!codeScope(scope,code)||!code.matchesActualClassOrigin(CorrectedNativeOwnerFence.class)||now<issued||now>expires||expires-issued>14400||issued<0||coordinator==null||coordinator.getEncoded()==null||coordinator.getEncoded().length!=32||Arrays.equals(coordinator.getEncoded(),new byte[32])||!"HmacSHA256".equals(coordinator.getAlgorithm())||host==null||s==null||w==null||w.method_8503()!=s||!s.method_18854()||s.method_3788()!=0||!s.method_3828()||!s.method_43500()||s.method_3724())throw new IllegalStateException("no independently reviewed corrected owner-fence deployment");
  var f=code.fields();String p=(String)f.get("permitSha"),m=(String)f.get("markerSha");
  if(!CorrectedOwnerPermit.hash(p)||!CorrectedOwnerPermit.hash(m)||!CorrectedOwnerPermit.hash(host.activationPublicKeySha(scope))||!host.activationPublicKeySha(scope).equals(keySha(independentPublicKey))||!signature(activationPayload(scope,p,m,issued,expires),activationSignature,independentPublicKey)||!host.exactDeployment(s,w,scope))throw new SecurityException("distinct explicit activation signature required");
  return new CorrectedNativeOwnerFence(s,w,scope,coordinator,host,expires);
 }
 public boolean accepts(MinecraftServer s,Scope exact){return s==server&&scope.equals(exact)&&current();}
 public Scope scope(){return scope;}
 /** A long-lived authorized deployment can renew without releasing any
  * current lock; new signed same-scope/code activation only, no key change. */
 public synchronized boolean renew(Full43RuntimeCodeWitness.Witness code,byte[] signed,byte[] publicDer,long issued,long newExpiry){
  long now=Instant.now().getEpochSecond();
  if(!server.method_18854()||!codeScope(scope,code)||!code.matchesActualClassOrigin(CorrectedNativeOwnerFence.class)||now<issued||now>newExpiry||newExpiry-issued>14400||newExpiry<=expires||!host.exactDeployment(server,world,scope)||!CorrectedOwnerPermit.hash(host.activationPublicKeySha(scope))||!host.activationPublicKeySha(scope).equals(keySha(publicDer)))return false;
  var fields=code.fields();String p=(String)fields.get("permitSha"),m=(String)fields.get("markerSha");
  if(!CorrectedOwnerPermit.hash(p)||!CorrectedOwnerPermit.hash(m)||!signature(activationPayload(scope,p,m,issued,newExpiry),signed,publicDer))return false;
  expires=newExpiry;return true;
 }
 private boolean current(){return server.method_18854()&&world.method_8503()==server&&Instant.now().getEpochSecond()<=expires&&server.method_3828()&&server.method_43500()&&!server.method_3724()&&host.exactDeployment(server,world,scope);}
 private CorrectedOwnerPermit.Permit exact(byte[] raw,byte[] seal){
  if(!current())return null;var p=CorrectedOwnerPermit.verify(raw,seal,coordinator);
  return p!=null&&scope.world().equals(p.plan().world())&&scope.deployment().equals(p.plan().deployment())&&scope.stage().equals(p.plan().stage())&&scope.geometry().equals(p.plan().geometry())&&scope.packset().equals(p.plan().packset())?p:null;
 }
 private class_2535 connection(class_3222 p){
  try{var field=class_8609.class.getDeclaredField("field_45013");return field.trySetAccessible()?(class_2535)field.get(p.field_13987):null;}catch(ReflectiveOperationException|RuntimeException e){return null;}
 }
 private boolean actor(class_3222 p,CorrectedOwnerPermit.Plan plan,class_7822 ss,class_2535 conn){
  if(p==null||ss==null||conn==null||ss.method_51466()||!plan.owner().equals(p.method_5667())||!plan.session().equals(ss.comp_1085())||p.method_45163()!=ss||connection(p)!=conn||p.field_13987==null||p.field_13987.method_32311()!=p||p.method_37908()!=world||!p.method_5805()||p.method_31481()||p.field_13974.method_14257()!=class_1934.field_9216||!conn.method_10758()||!conn.method_10771()||conn.method_10756())return false;
  var profile=p.method_7334();var mgr=server.method_3760();var peer=conn.method_10755();
  return profile!=null&&plan.owner().equals(profile.getId())&&mgr.method_14602(plan.owner())==p&&mgr.method_14587(profile)&&!mgr.method_14569(profile)&&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress()&&host.originalAuthenticated(server,world,p,plan);
 }
 public synchronized boolean installReserved(byte[] raw,byte[] seal,class_3222 p){
  var q=exact(raw,seal);if(q==null||!"RESERVED".equals(q.phase())||p==null||locks.containsKey(q.plan().owner())||world.method_8510()<q.tick()||world.method_8510()>q.plan().expires())return false;
  var ss=p.method_45163();var conn=connection(p);if(!actor(p,q.plan(),ss,conn)||p.field_7512!=p.field_7498||!p.field_7512.method_34255().method_7960()||p.method_6115()||p.method_5765()||!host.safeToFreeze(world,p,q.plan()))return false;
  var e=new Entry(q.plan());e.installedTick=world.method_8510();e.player=p;e.session=ss;e.connection=conn;locks.put(q.plan().owner(),e);return true;
 }
 /** Native main-thread read-only prebind; no claim/start or second permit. */
 public synchronized boolean reservedExact(class_3222 p,CorrectedOwnerPermit.Plan plan){
  if(!current()||p==null||plan==null||!plan.valid()||world.method_8510()<plan.observed()||world.method_8510()>plan.expires())return false;
  var e=locks.get(p.method_5667());return e!=null&&e.phase==Phase.RESERVED&&!e.used&&e.plan.equals(plan)&&e.player==p&&actor(p,plan,e.session,e.connection);
 }
 /** Exact durable STARTED before the first native score mutation.
  * A crash now cannot be mistaken for an expirable unstarted reservation. */
 /** No native dispatch proof from actual retained RESERVED actor after expiry. */
 public synchronized boolean expiredUnstartedExact(class_3222 p,CorrectedOwnerPermit.Plan plan){if(!current()||p==null||plan==null||!plan.valid()||world.method_8510()<=plan.expires())return false;var e=locks.get(p.method_5667());return e!=null&&e.phase==Phase.RESERVED&&!e.used&&!e.inputClaimed&&e.plan.equals(plan)&&e.player==p&&actor(p,plan,e.session,e.connection);}
 /** Read-only acknowledgement for a never-installed native reservation.
  * No lock is removed, no actor or STARTED effect accepted, no new permit. */
 public synchronized boolean unboundExpiredReleaseExact(CorrectedOwnerPermit.Plan plan,byte[] raw,byte[] seal){
  if(!current()||plan==null||!plan.valid()||locks.containsKey(plan.owner())||world.method_8510()<=plan.expires())return false;
  var q=exact(raw,seal);return q!=null&&"EXPIRED".equals(q.phase())&&q.plan().equals(plan)&&world.method_8510()>=q.tick()&&host.durableReleased(q)&&host.durableReleased(q)&&!locks.containsKey(plan.owner());
 }
 public synchronized boolean releasePlanExact(CorrectedOwnerPermit.Plan plan,String phase,byte[] raw,byte[] seal){var q=exact(raw,seal);return plan!=null&&Set.of("EXPIRED","SETTLED").contains(phase)&&q!=null&&phase.equals(q.phase())&&q.plan().equals(plan)&&release(raw,seal);}
 public synchronized boolean startedExactUnclaimed(class_3222 p,CorrectedOwnerPermit.Plan plan){
  if(!current()||p==null||plan==null||!plan.valid()||world.method_8510()<plan.observed()||world.method_8510()>plan.expires())return false;
  var e=locks.get(p.method_5667());return e!=null&&e.phase==Phase.STARTED&&!e.used&&e.plan.equals(plan)&&e.player==p&&actor(p,plan,e.session,e.connection);
 }
 /** One independently parsed STARTED permit for the same already RESERVED actual actor and plan. */
 public synchronized boolean advanceExact(class_3222 p,CorrectedOwnerPermit.Plan plan,byte[] raw,byte[] seal){
  var q=exact(raw,seal);return q!=null&&"STARTED".equals(q.phase())&&q.plan().equals(plan)&&reservedExact(p,plan)&&advance(raw,seal);
 }
 public synchronized boolean advance(byte[] raw,byte[] seal){
  var q=exact(raw,seal);if(q==null||!"STARTED".equals(q.phase())||!host.durableRecovered(q))return false;var e=locks.get(q.plan().owner());
  if(e==null||e.phase!=Phase.RESERVED||!e.plan.equals(q.plan())||world.method_8510()<q.tick()||world.method_8510()>q.plan().expires()||!actor(e.player,e.plan,e.session,e.connection))return false;
  e.phase=Phase.STARTED;return true;
 }
 public synchronized boolean hydrate(byte[] raw,byte[] seal){
  var q=exact(raw,seal);if(q==null||locks.containsKey(q.plan().owner())||!Set.of("RESERVED","STARTED").contains(q.phase())||!host.durableRecovered(q)||!host.durableRecovered(q))return false;
  // Restarts recover a conservative quarantine for any prior STARTED.
  // No second write token can be claimed. Unstarted recovery may expire.
  var e=new Entry(q.plan());e.phase="STARTED".equals(q.phase())?Phase.QUARANTINED:Phase.RESERVED;e.used=e.phase==Phase.QUARANTINED;locks.put(q.plan().owner(),e);return true;
 }
 /** One exact actual MAIN_HAND stock throw exception, only under durable corrected
  * CAPTURE_STOCK STARTED and independent native observer lease. No generic use. */
 synchronized boolean paidThrowInput(class_3222 p,class_1268 hand){
  if(!current()||p==null||hand!=class_1268.field_5808)return false;
  var e=locks.get(p.method_5667());if(e==null||e.phase!=Phase.STARTED||e.used||e.inputClaimed||!"CAPTURE_STOCK".equals(e.plan.lane())||e.player!=p||!actor(p,e.plan,e.session,e.connection))return false;
  var inv=p.method_31548();int selected=inv.field_7545;if(selected<0||selected>8||inv.method_5438(selected)!=p.method_5998(hand))return false;
  var unit=origins.nativeproof.CorrectedCaptureBallFingerprint.fingerprint(inv.method_5438(selected),world.method_30349());
  if(!CorrectedOwnerPermit.hash(unit)||!origins.nativeproof.CorrectedCaptureNativeObserver.paidUseExact(p,hand)||!host.exactPaidThrowInput(world,p,e.plan,selected,unit)||!host.exactPaidThrowInput(world,p,e.plan,selected,unit))return false;
  e.inputClaimed=true;return true;
 }
 /** One exact actual native missed-ball return entity, never a generic pickup. */
 synchronized boolean paidReturnPickup(class_3222 p,class_1542 object){
  if(!current()||p==null||object==null||object.method_37908()!=world||object.method_31481()||world.method_14190(object.method_5667())!=object)return false;
  var e=locks.get(p.method_5667());if(e==null||e.phase!=Phase.STARTED||e.used||e.inputClaimed||!"CAPTURE_STOCK".equals(e.plan.lane())||e.player!=p||!actor(p,e.plan,e.session,e.connection))return false;
  var stack=object.method_6983();if(stack==null||stack.method_7960()||stack.method_7947()!=1)return false;
  var unit=origins.nativeproof.CorrectedCaptureBallFingerprint.fingerprint(stack,world.method_30349());
  if(!CorrectedOwnerPermit.hash(unit)||!origins.nativeproof.CorrectedCaptureNativeObserver.paidMissReturnExact(object,p)||!host.exactPaidReturnPickup(world,p,e.plan,object,unit)||!host.exactPaidReturnPickup(world,p,e.plan,object,unit)||!origins.nativeproof.CorrectedCaptureNativeObserver.claimPaidMissReturnExact(object,p))return false;
  e.inputClaimed=true;return true;
 }
 public synchronized WriteToken claim(class_3222 p,String lane,UUID nonce,String intentSha){
  if(!current()||p==null||lane==null||nonce==null||!CorrectedOwnerPermit.hash(intentSha))return null;var e=locks.get(p.method_5667());
  if(e==null||e.phase!=Phase.STARTED||e.used||world.method_8510()<e.plan.observed()||world.method_8510()>e.plan.expires()||!e.plan.lane().equals(lane)||!e.plan.nonce().equals(nonce)||!e.plan.intent().equals(intentSha)||e.player!=p||!actor(p,e.plan,e.session,e.connection))return null;
  e.used=true;return new WriteToken(this,e);
 }
 /** Worker-safe; never touches a native object from background thread. */
 public synchronized boolean stillFrozen(WriteToken t){if(t==null||t.fence!=this)return false;var e=locks.get(t.owner);return e!=null&&e.used&&e.generation==t.generation&&e.plan.equals(t.plan)&&e.phase==Phase.STARTED;}
 /** Native read-only ancestry of an actual pre-freeze witness. Recovery
  * entries never receive an invented install tick. No token is claimed here. */
 public synchronized boolean claimedFromExactNativeFreeze(WriteToken t,class_3222 p,long installedTick){
  if(!current()||t==null||p==null||installedTick<0||!stillFrozen(t)||world.method_8510()<installedTick||world.method_8510()>t.plan.expires())return false;
  var e=locks.get(t.owner);return e!=null&&e.installedTick==installedTick&&e.installedTick>=e.plan.observed()&&e.installedTick<=e.plan.expires()&&e.player==p&&actor(p,e.plan,e.session,e.connection);
 }
 public synchronized void quarantine(WriteToken t){if(t==null||t.fence!=this)return;var e=locks.get(t.owner);if(e!=null&&e.generation==t.generation&&e.used&&e.phase==Phase.STARTED)e.phase=Phase.QUARANTINED;}
 public synchronized void lost(UUID owner){var e=locks.get(owner);if(e==null)return;if(e.phase==Phase.STARTED)e.phase=Phase.QUARANTINED;e.player=null;e.session=null;e.connection=null;}
 public synchronized boolean releaseExact(WriteToken t,byte[] raw,byte[] seal){if(t==null||t.fence!=this)return false;var q=exact(raw,seal);return q!=null&&"SETTLED".equals(q.phase())&&q.plan().equals(t.plan)&&stillFrozen(t)&&release(raw,seal);}
 public synchronized boolean release(byte[] raw,byte[] seal){
  var q=exact(raw,seal);if(q==null||world.method_8510()<q.tick()||!Set.of("SETTLED","EXPIRED").contains(q.phase()))return false;
  var e=locks.get(q.plan().owner());if(e==null||!e.plan.equals(q.plan())||!host.durableReleased(q)||!host.durableReleased(q))return false;
  if("EXPIRED".equals(q.phase())&&e.phase!=Phase.RESERVED||"SETTLED".equals(q.phase())&&e.phase==Phase.RESERVED)return false;
  locks.remove(q.plan().owner());return true;
 }
 public synchronized boolean anyFrozen(){return !locks.isEmpty();}
 public synchronized void externalMutation(UUID owner){var e=locks.get(owner);if(e!=null&&e.phase==Phase.STARTED)e.phase=Phase.QUARANTINED;}
 public synchronized boolean frozen(UUID owner){return owner!=null&&locks.containsKey(owner);}
}
