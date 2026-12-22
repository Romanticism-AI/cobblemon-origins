package origins.lockbank;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.Gson;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Corrected native-only physical Lockbank source. No provider replacement,
 * no old build gate mutation, no item/payout authority and no registered callback. */
final class CorrectedLockbankMarkerHost{
 static final String TAG="owln.corrected.lockbank",DOMAIN="origins/corrected-native-lockbank-marker-source/1",LEGACY="8ee0e71a4b02f4715d6872c22844693bea410a211b91a5e3e2da0c46c079603f",PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
 static final Map<String,List<String>> SOURCES=Map.of("444eb0882d4cecdc530683e21b6fa2f9c0197656843b7486747e33aa2e78d3df",List.of("cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1","552a05b109a18fdb7c2061b30115ea21888ae4364b7fd91fa08ec2820a2d0972"),"cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65",List.of("60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba","86fab82085058a47274309f9f09f1a0dd4f1523dd6bc1409614bd5474efedf43"));
 record Seat(CorrectedNativeOwnerFence.Scope scope,String source,UUID marker,UUID nonce,long generation,long issued,long expires){
  boolean valid(){return scope!=null&&source!=null&&scope.valid()&&PACKSET.equals(scope.packset())&&SOURCES.containsKey(scope.stage())&&SOURCES.get(scope.stage()).equals(List.of(scope.geometry(),source))&&uuid(marker)&&uuid(nonce)&&new HashSet<>(List.of(scope.world(),scope.deployment(),marker,nonce)).size()==4&&generation==1&&issued>=0&&expires>=issued&&expires-issued<=80;}
  byte[] canonical(){if(!valid())throw new IllegalArgumentException("exact corrected Lockbank marker scope");var m=new TreeMap<String,Object>();m.put("schema",DOMAIN);m.put("world",scope.world().toString());m.put("deployment",scope.deployment().toString());m.put("stage",scope.stage());m.put("geometry",scope.geometry());m.put("packset",scope.packset());m.put("runtime",scope.runtime());m.put("source",source);m.put("legacy",LEGACY);m.put("marker",marker.toString());m.put("nonce",nonce.toString());m.put("generation",generation);m.put("issued",issued);m.put("expires",expires);return new Gson().toJson(m).getBytes(StandardCharsets.US_ASCII);}
 }
 interface Host{
  /** Independently exact selected archive, original 43 providers, old legacy
   * gate OFF, signed deployment and actual registered marker-only runtime. */
  boolean exactAuthorizedSource(MinecraftServer s,class_3218 w,Seat seat);
  /** Durable signed fresh STARTED, one native insertion claim, restart cannot repeat. */
  boolean claimNativeInsertion(Seat seat);
  /** durable verified native saved entity identity, not an in-memory spawn report */
  boolean exactDurableMarker(Seat seat);
  /** Native readback is only a submission, not durable proof. */
  void observedInserted(Seat seat);
  void quarantine(Seat seat);
 }
 private final Host host;private final CorrectedNativeOwnerFence fence;private final byte[] key;private final Method width,height,response,responseRead;
 private CorrectedLockbankMarkerHost(Host h,CorrectedNativeOwnerFence f,byte[] k,Method wi,Method he,Method r,Method rr){host=h;fence=f;key=k==null?null:k.clone();width=wi;height=he;response=r;responseRead=rr;}
 private static final String ACTIVE_RUNTIME=null;
 static CorrectedLockbankMarkerHost explicitReview(boolean on,Host host,CorrectedNativeOwnerFence fence,byte[] key)throws Exception{
  if(!on)return new CorrectedLockbankMarkerHost(null,null,null,null,null,null,null);
  if(ACTIVE_RUNTIME==null||host==null||fence==null||!ACTIVE_RUNTIME.equals(fence.scope().runtime())||key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalStateException("no active corrected native Lockbank marker deployment");
  var w=class_8150.class.getDeclaredMethod("method_49109",float.class);var h=class_8150.class.getDeclaredMethod("method_49113",float.class);var r=class_8150.class.getDeclaredMethod("method_49112",boolean.class);var rr=class_8150.class.getDeclaredMethod("method_49118");
  if(w.getReturnType()!=void.class||h.getReturnType()!=void.class||r.getReturnType()!=void.class||rr.getReturnType()!=boolean.class||!w.trySetAccessible()||!h.trySetAccessible()||!r.trySetAccessible()||!rr.trySetAccessible())throw new IllegalStateException("exact interaction native size ABI");
  return new CorrectedLockbankMarkerHost(host,fence,key,w,h,r,rr);
 }
 static boolean uuid(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
 static boolean seal(Seat s,byte[] tag,byte[] k){if(s==null||!s.valid()||tag==null||tag.length!=32||k==null||k.length!=32||Arrays.equals(k,new byte[32]))return false;try{var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(k,"HmacSHA256"));mac.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return MessageDigest.isEqual(mac.doFinal(s.canonical()),tag);}catch(Exception refused){return false;}}
 private static int score(class_3218 w,String row,String o){var b=w.method_8503().method_3845();var objective=b.method_1170(o);if(objective==null)return Integer.MIN_VALUE;var r=b.method_55430(class_9015.method_55422(row),objective);return r==null?Integer.MIN_VALUE:r.method_55397();}
 static boolean legacyOff(class_3218 w){return score(w,"#build","owz_state")==0&&score(w,"#zapdos","owxg_gate")==0;}
 static boolean close(class_8150 m){double x=m.method_23317()-1398.13,y=m.method_23318()-67,z=m.method_23321()-318.5,d=x*x+y*y+z*z;return Double.isFinite(d)&&d<=.04*.04;}
 static List<class_8150> atSite(class_3218 w){return w.method_8390(class_8150.class,new class_238(1397.5,66.5,318,1398.75,68.5,319),m->close(m)||m.method_5752().contains(TAG)||m.method_5752().contains("owxg.lockbank"));}
 private boolean correct(class_3218 w,Seat s,class_8150 m)throws Exception{return m!=null&&w.method_14190(s.marker)==m&&m.method_37908()==w&&m.method_5805()&&m.method_5667().equals(s.marker)&&m.method_5752().equals(Set.of(TAG))&&close(m)&&Math.abs(m.method_17681()-.65f)<.01f&&Math.abs(m.method_17682()-1.2f)<.01f&&Boolean.TRUE.equals(responseRead.invoke(m))&&atSite(w).equals(List.of(m));}
 private boolean exactScope(class_3218 w,Seat s,byte[] tag,boolean fresh){if(host==null||w==null||!seal(s,tag,key)||!fence.scope().equals(s.scope)||!fence.accepts(w.method_8503(),s.scope)||!(w.method_8503() instanceof class_3176)||!w.method_8503().method_18854()||w.method_8503().method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||!Stage33LockbankNativeObserver.shape(w)||!legacyOff(w)||!host.exactAuthorizedSource(w.method_8503(),w,s))return false;long now=w.method_8510();return !fresh||now>=s.issued&&now<=s.expires;}
 class_8150 existing(class_3218 w,Seat s,byte[] tag){try{if(!exactScope(w,s,tag,false)||!host.exactDurableMarker(s)||!(w.method_14190(s.marker) instanceof class_8150 m)||!correct(w,s,m)||!host.exactDurableMarker(s))return null;return m;}catch(Exception|LinkageError refused){return null;}}
 boolean currentInserted(class_3218 w,Seat s,byte[] tag,class_8150 m){try{return exactScope(w,s,tag,true)&&correct(w,s,m);}catch(Exception|LinkageError refused){return false;}}
 class_8150 insertOnce(class_3218 w,Seat s,byte[] tag){
  boolean claimed=false,done=false;try{
   if(!exactScope(w,s,tag,true)||w.method_14190(s.marker)!=null||!atSite(w).isEmpty())return null;
   if(!host.claimNativeInsertion(s))return null;claimed=true;
   if(!exactScope(w,s,tag,true)||w.method_14190(s.marker)!=null||!atSite(w).isEmpty())return null;
   var m=class_1299.field_42623.method_5883(w);if(m==null)return null;m.method_5826(s.marker);m.method_5814(1398.13,67,318.5);width.invoke(m,.65f);height.invoke(m,1.2f);response.invoke(m,true);if(!m.method_5780(TAG)||!w.method_8649(m)||!correct(w,s,m))return null;
   host.observedInserted(s);done=true;return m;
  }catch(Exception|LinkageError refusal){return null;}finally{if(claimed&&!done)host.quarantine(s);}
 }
}
