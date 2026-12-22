package origins.workshop;
import com.google.gson.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
/** Private owner-only actionbar; never writes shared node claims or exposes other actors. OFF. */
final class Stage33PrivateChalkDisplay{
 static final String SCHEMA="origins/stage33-private-chalk-display/1";
 private static final String ACTIVE_RUNTIME=null;
 record Frame(String owner,String world,String deployment,String session,long tick,long expires,int leaveCount,long revision,String nonce,String headSha,Map<String,Integer> states){Frame{states=Map.copyOf(states);}}
 static final List<String> SITES=List.of("basalt_shoulder","calcite_rib","dry_fan");
 static boolean valid(Frame f){return f!=null&&Arrays.asList(f.owner,f.world,f.deployment,f.session,f.nonce).stream().allMatch(NativeCaptureStockReceipt::uuid)&&new HashSet<>(List.of(f.owner,f.world,f.deployment,f.session,f.nonce)).size()==5&&f.tick>=0&&f.expires>f.tick&&f.expires-f.tick<=1200&&f.leaveCount>=0&&f.leaveCount<=2147483000&&f.revision>0&&NativeCaptureStockReceipt.hash(f.headSha)&&f.states.keySet().equals(Set.copyOf(SITES))&&f.states.values().stream().allMatch(v->v!=null&&v>=0&&v<=3);}
 static byte[] canonical(Frame f){if(!valid(f))throw new IllegalArgumentException("exact private Chalk frame");var o=new JsonObject();o.addProperty("schema",SCHEMA);o.addProperty("stage",FinalPhysicalStageScope.STAGE);o.addProperty("geometry",FinalPhysicalStageScope.GEOMETRY);o.addProperty("owner",f.owner);o.addProperty("world",f.world);o.addProperty("deployment",f.deployment);o.addProperty("session",f.session);o.addProperty("tick",f.tick);o.addProperty("expires",f.expires);o.addProperty("leaveCount",f.leaveCount);o.addProperty("revision",f.revision);o.addProperty("nonce",f.nonce);o.addProperty("headSha",f.headSha);var states=new JsonObject();f.states.forEach(states::addProperty);o.add("states",states);return FinalGatherXpWire.canonical(o);}
 static Frame verify(byte[] raw,byte[] tag,byte[] key){if(raw==null||raw.length<1||raw.length>4096||tag==null||tag.length!=32||key==null||key.length!=32||Arrays.equals(key,new byte[32]))return null;
  try{var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(key,"HmacSHA256"));mac.update((SCHEMA+"\0").getBytes(StandardCharsets.US_ASCII));if(!MessageDigest.isEqual(tag,mac.doFinal(raw)))return null;var o=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();var a=new TreeMap<String,Integer>();o.getAsJsonObject("states").entrySet().forEach(e->a.put(e.getKey(),e.getValue().getAsInt()));var f=new Frame(o.get("owner").getAsString(),o.get("world").getAsString(),o.get("deployment").getAsString(),o.get("session").getAsString(),o.get("tick").getAsLong(),o.get("expires").getAsLong(),o.get("leaveCount").getAsInt(),o.get("revision").getAsLong(),o.get("nonce").getAsString(),o.get("headSha").getAsString(),a);return valid(f)&&Arrays.equals(canonical(f),raw)?f:null;}catch(Exception|LinkageError refusal){return null;}
 }
 static String headSha(Stage33AlchemyUseReceipt.Progress p){return FinalPhysicalStageScope.digest(new GsonBuilder().serializeNulls().disableHtmlEscaping().create().toJson(FinalGatherXpWire.sorted(p.json())).getBytes(StandardCharsets.US_ASCII));}
 static boolean marker(Frame f,Stage33AlchemyUseReceipt.Mark m){if(!valid(f)||!Stage33AlchemyUseReceipt.valid(m))return false;var i=m.identity();var p=m.after();return f.owner.equals(i.owner())&&f.world.equals(i.world())&&f.deployment.equals(i.deployment())&&f.nonce.equals(i.nonce())&&f.revision==i.revision()&&f.session.equals(p.chalkSession())&&f.leaveCount==p.chalkLeave()&&f.expires==p.chalkDueWorld()&&i.tick()<=f.tick&&f.headSha.equals(headSha(p));}
 static String render(Frame f){if(!valid(f))return null;String[] names={"unseen","ready","resting","held"};return "Blackglass  |  Basalt Shoulder: "+names[f.states.get(SITES.get(0))]+"  |  Calcite Rib: "+names[f.states.get(SITES.get(1))]+"  |  Dry Fan: "+names[f.states.get(SITES.get(2))];}
 interface Host{String independentlyActivatedRuntime(class_3218 w,class_3222 p);boolean exactCurrentAuthenticatedPaidSurvey(class_3218 w,class_3222 p,Frame f);boolean exactSourceNodeStates(class_3218 w,class_3222 p,Frame f);}
 private final Host host;private final AttachmentType<Stage33AlchemyUseReceipt.Mark> type;private final byte[] key;private final Map<UUID,Long> published=new HashMap<>();
 private Stage33PrivateChalkDisplay(Host h,AttachmentType<Stage33AlchemyUseReceipt.Mark> t,byte[] k){host=h;type=t;key=k==null?null:k.clone();}
 static Stage33PrivateChalkDisplay explicitReview(boolean enabled,Host host,AttachmentType<Stage33AlchemyUseReceipt.Mark> t,byte[] key){if(!enabled)return new Stage33PrivateChalkDisplay(null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved private Chalk display runtime");if(host==null||!Stage33AlchemyUseReceipt.descriptor(t)||key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalArgumentException("exact private display authority");return new Stage33PrivateChalkDisplay(host,t,key);}
 private static boolean within(class_3222 p){for(var s:List.of(NativeGatherCallback.Site.BASALT_SHOULDER,NativeGatherCallback.Site.CALCITE_RIB,NativeGatherCallback.Site.DRY_FAN))if(NativeGatherCallback.close(p.method_23317()-s.x,p.method_23318()-s.y,p.method_23321()-s.z,82))return true;return false;}
 boolean publish(class_3218 w,class_3222 p,byte[] raw,byte[] tag){
  if(host==null||w==null||p==null)return false;var f=verify(raw,tag,key);if(f==null)return false;
  try{var server=w.method_8503();UUID owner=UUID.fromString(f.owner);String runtime=host.independentlyActivatedRuntime(w,p);if(!server.method_18854()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!p.method_5667().equals(owner)||server.method_3760().method_14602(owner)!=p||!p.method_5805()||w.method_8510()!=f.tick||NativeGatherCallback.score(w,p,"owz_realm")!=3||NativeGatherCallback.score(w,p,"owrp_leaves")!=f.leaveCount||!within(p)||!Stage33AlchemyUseWriter.oldOff(w)||!(p instanceof AttachmentTarget a)||!marker(f,a.getAttached(type))||!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(ACTIVE_RUNTIME)||!host.exactCurrentAuthenticatedPaidSurvey(w,p,f)||!host.exactSourceNodeStates(w,p,f))return false;
   published.entrySet().removeIf(e->f.tick-e.getValue()>1200);Long last=published.get(owner);if(last!=null&&f.tick-last<40)return false;
   p.method_7353(class_2561.method_43470(render(f)),true);published.put(owner,f.tick);return true;
  }catch(RuntimeException|LinkageError refusal){return false;}
 }
}
