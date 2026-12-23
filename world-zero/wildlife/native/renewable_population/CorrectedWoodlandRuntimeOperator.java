package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Instant;
import java.util.*;
import com.google.gson.Gson;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Actual native operator binding for a separately approved private Woodland
 * composition. No registration, no key generation, no fallback test user. */
public final class CorrectedWoodlandRuntimeOperator implements CorrectedWoodlandRuntimeComposition.Operator {
 public static final String DOMAIN="ORIGINS-CORRECTED-WOODLAND-OPERATOR-BINDING-V1";
 private final MinecraftServer server;private final class_3218 world;
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;
 private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;
 private final CorrectedNativeOwnerFence.Scope scope;private final Map<CorrectedWoodlandRuntimeComposition.Kind,String> adapters;
 private final String loaded,keyPin,reviewPin;private volatile long issued,expires;
 private CorrectedWoodlandRuntimeOperator(MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43RuntimeCodeWitness.Witness c,CorrectedNativeOwnerFence.Scope x,Map<CorrectedWoodlandRuntimeComposition.Kind,String> a,String loaded,String kp,String rp,long i,long e){server=s;world=w;permit=p;files=f;code=c;scope=x;adapters=Map.copyOf(a);this.loaded=loaded;keyPin=kp;reviewPin=rp;issued=i;expires=e;}
 static byte[] binding(CorrectedNativeOwnerFence.Scope s,Map<CorrectedWoodlandRuntimeComposition.Kind,String> a,String permitSha,String marker,String identity,String boot,String compositionKey,String reviewerKey,long issued,long expires){
  if(s==null||!s.valid()||!Woodland43NativeRoster.REVIEW_STAGE.equals(s.stage())||!CorrectedWoodlandRuntimeComposition.exactAdapters(a,a==null?null:CorrectedWoodlandRuntimeComposition.names(a))||!CorrectedWoodlandRuntimeComposition.hash(permitSha)||!CorrectedWoodlandRuntimeComposition.hash(marker)||!CorrectedWoodlandRuntimeComposition.hash(identity)||!CorrectedWoodlandRuntimeComposition.hash(compositionKey)||!CorrectedWoodlandRuntimeComposition.hash(reviewerKey)||compositionKey.equals(reviewerKey)||boot==null||issued<0||expires<issued||expires-issued>14400)throw new IllegalArgumentException("exact independently signed operator binding");
  var m=new TreeMap<String,Object>();m.put("world",s.world().toString());m.put("deployment",s.deployment().toString());m.put("stage",s.stage());m.put("geometry",s.geometry());m.put("packset",s.packset());m.put("runtime",s.runtime());m.put("adapters",CorrectedWoodlandRuntimeComposition.names(a));m.put("permitSha",permitSha);m.put("markerSha",marker);m.put("stableLoadedIdentitySha",identity);m.put("boot",boot);m.put("compositionPublicKeySha",compositionKey);m.put("independentReviewerPublicKeySha",reviewerKey);m.put("issued",issued);m.put("expires",expires);
  return new Gson().toJson(List.of(DOMAIN,m)).getBytes(StandardCharsets.US_ASCII);
 }
 static boolean verified(byte[] actual,byte[] expected,byte[] sig,byte[] reviewerDer,String reviewerPin){return actual!=null&&expected!=null&&Arrays.equals(actual,expected)&&CorrectedWoodlandRuntimeComposition.signature(actual,sig,reviewerDer,reviewerPin);}
 /** Actual zero-client read for independent off-thread reviewer signing.
  * No signature or acceptance is produced; hash is stable across world ticks. */
 public static String readStableLoadedIdentity(MinecraftServer s,class_3218 w,Full43NativeInventory.Witness f,Woodland43NativeDeploymentPrerequisite.Permit p){
  var nativeWitness=Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,f,p);
  return nativeWitness==null?null:CorrectedWoodlandRuntimeComposition.stableLoadedIdentity(nativeWitness.fields());
 }
 /** The trusted reviewer key pin must originate independently of these
  * payload/signature inputs. Distinct composition key signs activation V2. */
 public static CorrectedWoodlandRuntimeOperator candidate(boolean requested,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43RuntimeCodeWitness.Witness c,Map<CorrectedWoodlandRuntimeComposition.Kind,String> a,byte[] compositionDer,byte[] reviewerDer,String trustedReviewerPin,byte[] raw,byte[] signature,long issued,long expires){
  if(!requested)return null;
  try{
   long now=Instant.now().getEpochSecond();if(s==null||w==null||p==null||f==null||c==null||!p.current()||!c.matches(p)||!c.matchesActualClassOrigin(CorrectedWoodlandRuntimeOperator.class)||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||s.method_3788()!=0||now<issued||now>expires||compositionDer==null||compositionDer.length<1||compositionDer.length>256)return null;
   var key=KeyFactory.getInstance("Ed25519").generatePublic(new java.security.spec.X509EncodedKeySpec(compositionDer));
   String kp=CorrectedWoodlandRuntimeComposition.sha(key.getEncoded());if(kp.equals(trustedReviewerPin))return null;
   var fields=c.fields();if(!(fields.get("adapterPins") instanceof Map<?,?> ap)||!(fields.get("markerSha") instanceof String marker)||!CorrectedWoodlandRuntimeComposition.exactAdapters(a,ap))return null;
   var sc=p.scope();var x=new CorrectedNativeOwnerFence.Scope(sc.world(),sc.deployment(),sc.reviewStage(),sc.geometry(),sc.providerPackset(),p.candidateRuntimeSha());
   String loaded=readStableLoadedIdentity(s,w,f,p);if(loaded==null)return null;
   byte[] expected=binding(x,a,p.payloadSha(),marker,loaded,p.boot().toString(),kp,trustedReviewerPin,issued,expires);
   if(!verified(raw,expected,signature,reviewerDer,trustedReviewerPin))return null;
   return new CorrectedWoodlandRuntimeOperator(s,w,p,f,c,x,a,loaded,kp,trustedReviewerPin,issued,expires);
  }catch(GeneralSecurityException|RuntimeException|LinkageError denied){return null;}
 }
 private boolean current(MinecraftServer s,CorrectedNativeOwnerFence.Scope x){
  long now=Instant.now().getEpochSecond();return s==server&&scope.equals(x)&&now>=issued&&now<=expires&&permit.current()&&FiftyRegionalAdmission.runtime(s,world)&&FiftyRegionalAdmission.versions()&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,world,files,permit);
 }
 public String compositionPublicKeySha(CorrectedNativeOwnerFence.Scope x){return scope.equals(x)&&Instant.now().getEpochSecond()<=expires?keyPin:null;}
 public boolean exactActive(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope x,Map<CorrectedWoodlandRuntimeComposition.Kind,String> a,String stable){try{return w==world&&adapters.equals(a)&&loaded.equals(stable)&&current(s,x);}catch(RuntimeException|LinkageError denied){return false;}}
 /** Secure online, actual connection/handler/session/player-list and private
  * whitelist. Mock entities, offline/integrated servers, non-loopback peers
  * and synthetic UUIDs cannot enter any unit through this operator. */
 public static boolean authenticatedNative(MinecraftServer s,class_3218 w,class_3222 p){
  try{
   if(!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||p==null||p.field_13987==null||p.method_45163()==null||p.method_45163().comp_1085().equals(p.method_5667()))return false;
   var field=class_8609.class.getDeclaredField("field_45013");if(!field.trySetAccessible())return false;
   Object original=field.get(p.field_13987);
   return original instanceof class_2535 connection&&FiftyRegionalAdmission.actorIdentity(s,w,p,p.method_45163(),connection);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
 }
 public boolean authenticated(MinecraftServer s,class_3222 p,CorrectedNativeOwnerFence.Scope x){return current(s,x)&&authenticatedNative(s,world,p);}
 /** Same-scope renewal independently reviewed; no key/adapters/boot change. */
 public synchronized boolean renew(byte[] raw,byte[] sig,byte[] reviewerDer,long i,long e){
  long now=Instant.now().getEpochSecond();if(!current(server,scope)||now<i||now>e||e<=expires||!(code.fields().get("markerSha") instanceof String marker))return false;
  try{byte[] expected=binding(scope,adapters,permit.payloadSha(),marker,loaded,permit.boot().toString(),keyPin,reviewPin,i,e);if(!verified(raw,expected,sig,reviewerDer,reviewPin))return false;issued=i;expires=e;return true;}catch(RuntimeException|LinkageError denied){return false;}
 }
}
