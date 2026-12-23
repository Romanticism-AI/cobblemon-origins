package origins.workshop;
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
/** All 18 corrected native resource marker-only seats. Each source remains OFF;
 * no old provider spawn/mutation, no item grant and no installed callback. */
final class CorrectedResourceMarkerHost{
 static final String DOMAIN="origins/corrected-native-resource-marker-source/1",PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
 static final Map<String,List<String>> PINS=Map.of("444eb0882d4cecdc530683e21b6fa2f9c0197656843b7486747e33aa2e78d3df",List.of("cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1","f607ed9a114beaefe94d890f2cc65853a3c194215b9fcda33a57cf55284ec9a2","004ce7bdfb4c8503a6e5be887dbc24e2f74a61ef62cab9b90554e51c7e01b113"),"cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65",List.of("60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba","91507c36a4decc0022ac18a41c53651eab8e3ab276b5e391d6094c310009d0b1","b77d4345cd92d98812494981f4fc415b3f71e23f3ee065a3d8ccf2c35f4bb855"));
 record Shape(String tag,double x,double y,double z,float width,float height,boolean food){int cx(){return (int)Math.floor(x)>>4;}int cz(){return (int)Math.floor(z)>>4;}}
 static Shape shape(String kind,String key){
  if(key==null||kind==null)return null;
  if("FOOD".equals(kind)){var s=CorrectedFoodHarvestReceipt.SITES.get(key);return s==null?null:new Shape(s.tag(),s.mx(),s.my(),s.mz(),s.realm()==1?.55f:.52f,s.realm()==1?1.2f:.9f,true);}
  if("STARTER".equals(kind)){var s=CorrectedStarterHarvestSites.SITES.get(key);return s==null?null:new Shape(CorrectedStarterHarvestSites.tag(key),s.mx(),s.my(),s.mz(),s.realm()==2?.55f:.5f,1.25f,false);}
  if(kind.equals("FROSTIRON_SAMPLE")||kind.equals("FROSTIRON_COMMERCIAL")){var f=CorrectedFrostironNativeObserver.FACES.get(key);if(f==null||kind.equals("FROSTIRON_COMMERCIAL")!=key.equals("commercial"))return null;boolean combat=key.equals("commercial");return new Shape("origins.corrected.frostiron."+key,f.x(),f.y(),f.z(),combat?.36f:.52f,combat?1f:1.2f,false);}return null;
 }
 record Seat(CorrectedNativeOwnerFence.Scope scope,String source,String kind,String site,UUID marker,UUID nonce,long generation,long issued,long expires){
  boolean valid(){if(scope==null||!scope.valid()||source==null||!PACKSET.equals(scope.packset())||!PINS.containsKey(scope.stage())||!uuid(marker)||!uuid(nonce)||new HashSet<>(List.of(scope.world(),scope.deployment(),marker,nonce)).size()!=4||generation!=1||issued<0||expires<issued||expires-issued>80||shape(kind,site)==null)return false;var pins=PINS.get(scope.stage());return scope.geometry().equals(pins.getFirst())&&(kind.startsWith("FROSTIRON_")?CorrectedCaptureStockReceipt.STAGE.equals(scope.stage())&&CorrectedFrostironCommercialReceipt.SOURCE.equals(source):source.equals(pins.get("FOOD".equals(kind)?1:2)));}
  byte[] canonical(){if(!valid())throw new IllegalArgumentException("exact corrected resource marker seat");var v=new TreeMap<String,Object>();v.put("schema",DOMAIN);v.put("stage",scope.stage());v.put("geometry",scope.geometry());v.put("packset",scope.packset());v.put("world",scope.world().toString());v.put("deployment",scope.deployment().toString());v.put("runtime",scope.runtime());v.put("source",source);v.put("kind",kind);v.put("site",site);v.put("marker",marker.toString());v.put("nonce",nonce.toString());v.put("generation",generation);v.put("issued",issued);v.put("expires",expires);return new Gson().toJson(v).getBytes(StandardCharsets.US_ASCII);}
 }
 interface Host{boolean exactAuthorizedSource(MinecraftServer s,class_3218 w,Seat seat);boolean claimNativeInsertion(Seat seat);String durableMarkerProof(Seat seat);void observedInserted(Seat seat);void quarantine(Seat seat);}
 private final Host host;private final CorrectedNativeOwnerFence fence;private final byte[] key;private final Method width,height,response,responseRead;
 private CorrectedResourceMarkerHost(Host h,CorrectedNativeOwnerFence f,byte[] k,Method wi,Method he,Method r,Method rr){host=h;fence=f;key=k==null?null:k.clone();width=wi;height=he;response=r;responseRead=rr;}
 private static final String ACTIVE_RUNTIME=null;
 private CorrectedProfessionEconomyUnit.Seat composition;
 static CorrectedResourceMarkerHost explicitReview(boolean on,Host host,CorrectedNativeOwnerFence fence,byte[] key)throws Exception{
  if(!on)return new CorrectedResourceMarkerHost(null,null,null,null,null,null,null);
  if(ACTIVE_RUNTIME==null||host==null||fence==null||!ACTIVE_RUNTIME.equals(fence.scope().runtime())||key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalStateException("no active corrected native resource marker deployment");
  var w=class_8150.class.getDeclaredMethod("method_49109",float.class);var h=class_8150.class.getDeclaredMethod("method_49113",float.class);var r=class_8150.class.getDeclaredMethod("method_49112",boolean.class);var rr=class_8150.class.getDeclaredMethod("method_49118");if(w.getReturnType()!=void.class||h.getReturnType()!=void.class||r.getReturnType()!=void.class||rr.getReturnType()!=boolean.class||!w.trySetAccessible()||!h.trySetAccessible()||!r.trySetAccessible()||!rr.trySetAccessible())throw new IllegalStateException("exact native marker ABI");return new CorrectedResourceMarkerHost(host,fence,key,w,h,r,rr);
 }
 static CorrectedResourceMarkerHost composed(CorrectedProfessionEconomyUnit.Seat seat,Host host,CorrectedNativeOwnerFence fence,byte[] key)throws Exception{if(seat==null||!seat.current())return null;

  if(host==null||fence==null||!seat.current()||!seat.scope().equals(fence.scope())||key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalStateException("no active corrected native resource marker deployment");
  var w=class_8150.class.getDeclaredMethod("method_49109",float.class);var h=class_8150.class.getDeclaredMethod("method_49113",float.class);var r=class_8150.class.getDeclaredMethod("method_49112",boolean.class);var rr=class_8150.class.getDeclaredMethod("method_49118");if(w.getReturnType()!=void.class||h.getReturnType()!=void.class||r.getReturnType()!=void.class||rr.getReturnType()!=boolean.class||!w.trySetAccessible()||!h.trySetAccessible()||!r.trySetAccessible()||!rr.trySetAccessible())throw new IllegalStateException("exact native marker ABI");var marker=new CorrectedResourceMarkerHost(host,fence,key,w,h,r,rr);marker.composition=seat;return marker;

}

 static boolean uuid(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
 static boolean seal(Seat s,byte[] tag,byte[] k){if(s==null||!s.valid()||tag==null||tag.length!=32||k==null||k.length!=32||Arrays.equals(k,new byte[32]))return false;try{var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(k,"HmacSHA256"));mac.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return MessageDigest.isEqual(mac.doFinal(s.canonical()),tag);}catch(Exception refused){return false;}}
 static boolean close(Shape s,class_8150 m){return NativeGatherCallback.close(m.method_23317()-s.x,m.method_23318()-s.y,m.method_23321()-s.z,.04);}
 static List<class_8150> atSite(class_3218 w,Shape s){return w.method_8390(class_8150.class,new class_238(s.x-.15,s.y-.15,s.z-.15,s.x+.15,s.y+.15,s.z+.15),m->close(s,m)||m.method_5752().contains(s.tag));}
 static boolean physical(class_3218 w,Seat s){if(s.kind.startsWith("FROSTIRON_"))return CorrectedFrostironShape.blocks(w,s.kind.equals("FROSTIRON_COMMERCIAL"))&&NativeGatherCallback.score(w,class_9015.method_55422("#armed"),"owic_gate")==0&&NativeGatherCallback.score(w,class_9015.method_55422("#native_host"),"owic_host")==0&&NativeGatherCallback.score(w,class_9015.method_55422("#armed"),"owxmf_gate")==0;return "FOOD".equals(s.kind)?CorrectedFoodNativeObserver.basicShape(w,CorrectedFoodHarvestReceipt.SITES.get(s.site))&&CorrectedFoodHarvestWriter.oldOff(w):CorrectedStarterHarvestSites.shape(w,CorrectedStarterHarvestSites.SITES.get(s.site))&&CorrectedStarterHarvestWriter.oldOff(w);}
 private boolean correct(class_3218 w,Seat s,class_8150 m)throws Exception{var g=shape(s.kind,s.site);return g!=null&&m!=null&&w.method_14190(s.marker)==m&&m.method_37908()==w&&m.method_5805()&&m.method_5667().equals(s.marker)&&m.method_5752().equals(Set.of(g.tag))&&close(g,m)&&Math.abs(m.method_17681()-g.width)<.01f&&Math.abs(m.method_17682()-g.height)<.01f&&Boolean.TRUE.equals(responseRead.invoke(m))&&atSite(w,g).equals(List.of(m));}
 private boolean exactScope(class_3218 w,Seat s,byte[] tag,boolean fresh){if(host==null||w==null||composition!=null&&!composition.accepts(w,s.scope.runtime())||!seal(s,tag,key)||!fence.scope().equals(s.scope)||!fence.accepts(w.method_8503(),s.scope)||!(w.method_8503() instanceof class_3176)||!w.method_8503().method_18854()||w.method_8503().method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||!physical(w,s)||!host.exactAuthorizedSource(w.method_8503(),w,s))return false;long now=w.method_8510();return !fresh||now>=s.issued&&now<=s.expires;}
 class_8150 existing(class_3218 w,Seat s,byte[] tag,String proof){try{if(!exactScope(w,s,tag,false)||!w.method_37116(new class_1923(shape(s.kind,s.site).cx(),shape(s.kind,s.site).cz()).method_8324())||!NativeCaptureStockReceipt.hash(proof)||!proof.equals(host.durableMarkerProof(s))||!(w.method_14190(s.marker) instanceof class_8150 m)||!correct(w,s,m)||!proof.equals(host.durableMarkerProof(s)))return null;return m;}catch(Exception|LinkageError refused){return null;}}
 boolean currentInserted(class_3218 w,Seat s,byte[] tag,class_8150 m){try{return exactScope(w,s,tag,true)&&correct(w,s,m);}catch(Exception|LinkageError refused){return false;}}
 class_8150 insertOnce(class_3218 w,Seat s,byte[] tag){boolean claimed=false,done=false;try{if(!exactScope(w,s,tag,true))return null;var g=shape(s.kind,s.site);if(w.method_14190(s.marker)!=null||!atSite(w,g).isEmpty()||!host.claimNativeInsertion(s))return null;claimed=true;if(!exactScope(w,s,tag,true)||w.method_14190(s.marker)!=null||!atSite(w,g).isEmpty())return null;var m=class_1299.field_42623.method_5883(w);if(m==null)return null;m.method_5826(s.marker);m.method_5814(g.x,g.y,g.z);width.invoke(m,g.width);height.invoke(m,g.height);response.invoke(m,true);if(!m.method_5780(g.tag)||!w.method_8649(m)||!correct(w,s,m))return null;host.observedInserted(s);done=true;return m;}catch(Exception|LinkageError refusal){return null;}finally{if(claimed&&!done)host.quarantine(s);}}
}
