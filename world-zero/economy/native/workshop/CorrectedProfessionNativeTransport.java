package origins.workshop;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import com.google.gson.*;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.minecraft.*;
/** Native main thread creates immutable actual request/freeze frames only.
 * Private worker file IO and authenticated ACK decoding run off-thread.
 */
final class CorrectedProfessionNativeTransport{
 static final String TRANSPORT="origins/corrected-profession-native-transport/1",ACK="origins/corrected-profession-worker-ack/1";
 record IssueWitness(UUID session,int realm,int role,String originClassProof,String issuerWitness){}
 record CookWitness(UUID session,int realm,int quality,String custodySha,String stationSha,String profileSha){}
 record RepairWitness(UUID session,int realm,String fieldProof,String partSha,String partIssue,int grade,boolean residual){}
 interface Host{default CookWitness independentlyVerifiedCook(class_3218 w,class_3222 p,int realm,int quality){return null;}RepairWitness independentlyVerifiedRepair(class_3218 w,class_3222 p,String lane,int grade,boolean residual);IssueWitness independentlyVerifiedStarterClassCourt(class_3218 w,class_3222 p);boolean retainedActualSession(class_3218 w,class_3222 p,UUID session);Path playerData(class_3218 w);}
 private final CorrectedProfessionEconomyUnit unit;private final CorrectedWoodlandRuntimeComposition.Token active;private final CorrectedNativeOwnerFence fence;private final Host host;private final SecretKey transport,ack,issue,harvest,hit,kit,routineKit,routineRepair,brace,food,foodHit,cook;private final Path root;private final Object rootKey;private final Thread nativeThread;
 private CorrectedProfessionNativeTransport(CorrectedProfessionEconomyUnit unit,CorrectedWoodlandRuntimeComposition.Token active,CorrectedNativeOwnerFence f,Host host,SecretKey transport,SecretKey ack,SecretKey issue,SecretKey harvest,SecretKey hit,SecretKey kit,SecretKey routineKit,SecretKey routineRepair,SecretKey brace,SecretKey food,SecretKey foodHit,SecretKey cook,Path root,Object key){
  this.unit=unit;this.active=active;fence=f;this.host=host;this.transport=transport;this.ack=ack;this.issue=issue;this.harvest=harvest;this.hit=hit;this.kit=kit;this.routineKit=routineKit;this.routineRepair=routineRepair;this.brace=brace;this.food=food;this.foodHit=foodHit;this.cook=cook;this.root=root;rootKey=key;nativeThread=Thread.currentThread();
 }
 /** Construct off-thread file validation beforehand; actual runtime attach remains explicit. */
 static CorrectedProfessionNativeTransport composed(CorrectedProfessionEconomyUnit u,CorrectedWoodlandRuntimeComposition.Token token,CorrectedNativeOwnerFence f,Host h,SecretKey transport,SecretKey ack,SecretKey issue,SecretKey harvest,SecretKey hit,SecretKey kit,SecretKey routineKit,SecretKey routineRepair,SecretKey brace,SecretKey food,SecretKey foodHit,SecretKey cook,Path root,Object rootKey){
  if(u==null||token==null||!token.active()||f==null||h==null||root==null||!root.isAbsolute()||!root.equals(root.normalize())||rootKey==null)return null;var keys=new HashSet<String>();
  for(var k:List.of(transport,ack,issue,harvest,hit,kit,routineKit,routineRepair,brace,food,foodHit,cook))if(k==null||!"HmacSHA256".equals(k.getAlgorithm())||k.getEncoded()==null||k.getEncoded().length!=32||Arrays.equals(k.getEncoded(),new byte[32])||!keys.add(HexFormat.of().formatHex(k.getEncoded())))return null;
  return new CorrectedProfessionNativeTransport(u,token,f,h,transport,ack,issue,harvest,hit,kit,routineKit,routineRepair,brace,food,foodHit,cook,root,rootKey);
 }
 static Object readPrivateRoot(Path path)throws Exception{
  if(path==null||!path.isAbsolute()||!path.equals(path.normalize())||!path.toRealPath().equals(path)||!Files.isDirectory(path,LinkOption.NOFOLLOW_LINKS)||!Files.getPosixFilePermissions(path).equals(PosixFilePermissions.fromString("rwx------")))return null;return Files.readAttributes(path,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey();
 }
 private boolean privateRoot()throws Exception{return Thread.currentThread()!=nativeThread&&Objects.equals(rootKey,readPrivateRoot(root));}
 private static byte[] canonical(JsonElement x){return CorrectedFrostironCommercialReceipt.canonical(x);}
 private static String sha(byte[] x){return FinalPhysicalStageScope.digest(x);}
 private static byte[] mac(SecretKey k,byte[] raw)throws Exception{var m=Mac.getInstance("HmacSHA256");m.init(k);return m.doFinal(raw);}
 private static String hex(byte[] x){return HexFormat.of().formatHex(x);}
 private static byte[] unhex(String x){return HexFormat.of().parseHex(x);}
 private static String s(JsonObject o,String k){return o.get(k).getAsString();}
 private static int n(JsonObject o,String k){return o.get(k).getAsInt();}
 private static long l(JsonObject o,String k){return o.get(k).getAsLong();}
 private static UUID id(JsonObject o,String k){return UUID.fromString(s(o,k));}
 private static List<Integer> nums(JsonObject o,String k){return o.getAsJsonArray(k).asList().stream().map(JsonElement::getAsInt).toList();}
 private static CorrectedOwnerPermit.Plan plan(JsonObject p){return new CorrectedOwnerPermit.Plan(s(p,"stage"),s(p,"geometry"),s(p,"packset"),id(p,"world"),id(p,"deployment"),id(p,"owner"),id(p,"session"),id(p,"nonce"),s(p,"lane"),l(p,"revision"),l(p,"observed"),l(p,"expires"),s(p,"intent"));}
 private JsonObject scope(){var q=fence.scope();var p=new JsonObject();p.addProperty("stage",q.stage());p.addProperty("geometry",q.geometry());p.addProperty("packset",q.packset());p.addProperty("world",q.world().toString());p.addProperty("deployment",q.deployment().toString());return p;}
 private static JsonArray cells(List<WorkshopNativeProjection.Cell> cells){var a=new JsonArray();for(var c:cells){if(c==null){a.add(JsonNull.INSTANCE);continue;}var o=new JsonObject();o.addProperty("digest",c.digest());o.addProperty("count",c.count());o.addProperty("key",c.key());o.addProperty("grade",c.grade());a.add(o);}return a;}
 static final class Frame{
  private final byte[] raw,tag;private final UUID owner,nonce,session;private final String phase;private final Object hit;private final CorrectedOwnerPermit.Plan plan;
  private Frame(byte[] r,byte[] t,UUID o,UUID n,UUID s,String phase,Object h,CorrectedOwnerPermit.Plan p){raw=r;tag=t;owner=o;nonce=n;session=s;this.phase=phase;hit=h;plan=p;}
  String serial(){return sha(raw);}
 }
 private Frame frame(String phase,UUID owner,UUID nonce,UUID session,JsonObject request,JsonObject p,String proof,String proofTag,Object observation,CorrectedOwnerPermit.Plan plan)throws Exception{
  var b=new JsonObject();b.add("scope",scope());b.addProperty("phase",phase);b.addProperty("owner",owner.toString());b.addProperty("nonce",nonce.toString());b.add("request",request==null?JsonNull.INSTANCE:request);b.add("plan",p==null?JsonNull.INSTANCE:p);b.addProperty("proof",proof);b.addProperty("proofTag",proofTag);var x=new JsonArray();x.add(TRANSPORT);x.add(b);byte[] raw=canonical(x);return new Frame(raw,mac(transport,raw),owner,nonce,session,phase,observation,plan);
 }
 private boolean actor(class_3218 w,class_3222 p,UUID session){return Thread.currentThread()==nativeThread&&w!=null&&p!=null&&unit.actorReady(p,active)&&fence.accepts(w.method_8503(),fence.scope())&&session!=null&&host.retainedActualSession(w,p,session);}
 Frame issueRequest(class_3218 w,class_3222 p){
  if(w==null||p==null||!unit.actorReady(p,active))return null;
  try{var i=host.independentlyVerifiedStarterClassCourt(w,p);if(i==null||!actor(w,p,i.session)||i.realm<1||i.realm>3||i.role<1||i.role>6||!NativeCaptureStockReceipt.hash(i.originClassProof)||!NativeCaptureStockReceipt.hash(i.issuerWitness)||!p.equals(w.method_8503().method_3760().method_14602(p.method_5667()))||!(p instanceof AttachmentTarget a)||a.getAttached(unit.captureAttachments(active).issue())!=null||!CorrectedStarterToolWriter.oldOff(w)||p.method_5752().stream().anyMatch(Set.of("owxt.issued","owze.issued","owrh.issued2","owrh.issued3")::contains))return null;var realm=WorkshopAdmission.Realm.values()[i.realm-1];if(!WorkshopAdmission.exactCourt(w,realm)||!CorrectedStarterToolWriter.near(realm,p.method_23317(),p.method_23318(),p.method_23321())||NativeGatherCallback.score(w,p,"owz_realm")!=i.realm||NativeGatherCallback.score(w,p,"owpa_home")!=i.realm||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||!i.equals(host.independentlyVerifiedStarterClassCourt(w,p)))return null;
   var stacks=CorrectedRecurringToolWriter.inventory(p);if(Arrays.stream(stacks).anyMatch(CorrectedStarterToolReceipt::anyStarter))return null;var c=WorkshopNativeProjection.read(stacks,w.method_30349());if(c==null||!c.subList(0,36).contains(null))return null;UUID owner=p.method_5667(),nonce=UUID.randomUUID(),serial=UUID.randomUUID();long tick=w.method_8510();var q=new JsonObject();q.addProperty("owner",owner.toString());q.addProperty("world",fence.scope().world().toString());q.addProperty("deployment",fence.scope().deployment().toString());q.addProperty("session",i.session.toString());q.addProperty("nonce",nonce.toString());q.addProperty("serial",serial.toString());q.addProperty("realm",i.realm);q.addProperty("role",i.role);q.addProperty("tick",tick);q.addProperty("selected",p.method_31548().field_7545);q.addProperty("originClassProof",i.originClassProof);q.addProperty("issuerWitness",i.issuerWitness);
   var b=new JsonObject();b.addProperty("kind","TOOL_ISSUE");b.addProperty("source","5ee64492d5ad3d50c93c2df1ce9f3fe84cebbe89fc7a119e58b072b372b25173");b.add("request",q);b.add("cells",cells(c));b.addProperty("gate","AUTHENTICATED_NATIVE_CLASS_COURT");b.addProperty("noHistoricalTool",true);return frame("REQUEST",owner,nonce,i.session,b,null,null,null,null,null);
  }catch(Exception|LinkageError refused){return null;}
 }
 Frame harvestRequest(class_3218 w,class_3222 p,class_8150 marker){
  if(w==null||p==null||marker==null||!unit.actorReady(p,active))return null;try{var rt=unit.runtime(active);var obs=rt.starterObserver().observe(w,p,marker);if(obs==null)return null;var raw=obs.canonical();var q=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();UUID owner=id(q,"owner"),nonce=id(q,"event"),session=id(q,"session");if(!actor(w,p,session)||!p.method_5667().equals(owner))return null;String source=s(q,"source");for(String k:List.of("schema","source","stage","geometry","packset"))q.remove(k);var c=WorkshopNativeProjection.read(CorrectedRecurringToolWriter.inventory(p),w.method_30349());if(c==null)return null;var b=new JsonObject();b.addProperty("kind","STARTER_HIT");b.addProperty("source",source);b.add("request",q);b.add("cells",cells(c));b.addProperty("gate","AUTHENTICATED_NATIVE_DIRECT_STRIKE");b.addProperty("observation",hex(raw));b.addProperty("observationTag",hex(obs.seal(hit.getEncoded())));return frame("REQUEST",owner,nonce,session,b,null,null,null,obs,null);}catch(Exception|LinkageError refused){return null;}
 }
 Frame foodHarvestRequest(class_3218 w,class_3222 p,class_8150 marker){
  if(w==null||p==null||marker==null||!unit.actorReady(p,active))return null;
  try{
   var rt=unit.runtime(active);var obs=rt.foodObserver().observe(w,p,marker);if(obs==null)return null;byte[] raw=obs.canonical();var q=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();UUID owner=id(q,"owner"),nonce=id(q,"event"),session=id(q,"session");
   if(!actor(w,p,session)||!p.method_5667().equals(owner))return null;var site=CorrectedFoodHarvestReceipt.SITES.get(s(q,"site"));if(site==null)return null;String source=s(q,"source");q.remove("schema");q.add("leave_count",q.remove("leaveCount"));q.addProperty("realm",site.realm());q.addProperty("native_sha",obs.proofSha());for(String k:List.of("direct","authenticated","loaded","grounded"))q.addProperty(k,true);
   var c=WorkshopNativeProjection.read(CorrectedRecurringToolWriter.inventory(p),w.method_30349());if(c==null)return null;int selected=p.method_31548().field_7545;if(selected<0||selected>8)return null;var b=new JsonObject();b.addProperty("kind","FOOD_HIT");b.addProperty("source",source);b.add("request",q);b.add("cells",cells(c));b.addProperty("selected",selected);b.addProperty("gate","AUTHENTICATED_NATIVE_EDIBLE_STRIKE");b.addProperty("observation",hex(raw));b.addProperty("observationTag",hex(obs.seal(foodHit.getEncoded())));return frame("REQUEST",owner,nonce,session,b,null,null,null,obs,null);
  }catch(Exception|LinkageError refused){return null;}
 }
 Frame cookRequest(class_3218 w,class_3222 p,int realm,int quality){
  if(w==null||p==null||realm<1||realm>3||quality<1||quality>3||!unit.actorReady(p,active))return null;
  try{
   var i=host.independentlyVerifiedCook(w,p,realm,quality);if(i==null||!actor(w,p,i.session())||i.realm()!=realm||i.quality()!=quality||!NativeCaptureStockReceipt.hash(i.custodySha())||!NativeCaptureStockReceipt.hash(i.stationSha())||!NativeCaptureStockReceipt.hash(i.profileSha())||!i.equals(host.independentlyVerifiedCook(w,p,realm,quality))||!(p instanceof AttachmentTarget at)||!CorrectedCookPaidWriter.oldOff(w)||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2)return null;
   var court=WorkshopAdmission.Realm.values()[realm-1];if(!WorkshopAdmission.exactCourt(w,court)||!CorrectedCookPaidWriter.near(court,p.method_23317(),p.method_23318(),p.method_23321())||NativeGatherCallback.score(w,p,"owz_realm")!=realm||NativeGatherCallback.score(w,p,"owpa_home")!=realm||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   var inv=WorkshopNativeProjection.read(CorrectedRecurringToolWriter.inventory(p),w.method_30349());int selected=p.method_31548().field_7545;if(inv==null||selected<0||selected>8)return null;var recipe=CorrectedCookPaidReceipt.RECIPES.get(realm*10+quality);if(recipe==null||!inv.subList(0,36).contains(new WorkshopNativeProjection.Cell(WorkshopNativeProjection.digest(recipe.raw()),recipe.cost(),null,null)))return null;
   String source="39c52f9cb090196a0b68305d59cf02b746c6007a9f07536c0bf073da13859f81";var fs=fence.scope();var scoped=new CorrectedCookPaidReceipt.Scope(fs.stage(),fs.geometry(),fs.packset(),source);if(!scoped.valid())return null;
   var prior=at.getAttached(unit.captureAttachments(active).cook());if(prior!=null&&(!CorrectedCookPaidReceipt.valid(prior)||!prior.scope().equals(scoped)||!prior.identity().owner().equals(p.method_5667().toString())||!prior.identity().world().equals(fs.world().toString())||!prior.identity().deployment().equals(fs.deployment().toString())))return null;
   UUID owner=p.method_5667(),nonce=UUID.randomUUID();var q=new JsonObject();q.addProperty("owner",owner.toString());q.addProperty("world",fs.world().toString());q.addProperty("session",i.session().toString());q.addProperty("nonce",nonce.toString());q.addProperty("tick",w.method_8510());q.addProperty("realm",realm);q.addProperty("quality",quality);
   var snapshot=new JsonObject();snapshot.addProperty("owner",owner.toString());snapshot.addProperty("world",fs.world().toString());snapshot.addProperty("session",i.session().toString());snapshot.addProperty("revision",prior==null?0:prior.identity().revision());snapshot.addProperty("last_nonce",prior==null?null:prior.identity().nonce());snapshot.addProperty("selected",selected);snapshot.add("cells",cells(inv));snapshot.add("progress",(prior==null?CorrectedCookPaidReceipt.FRESH:prior.after()).json());
   var gate=new JsonObject();gate.add("request",q.deepCopy());gate.addProperty("custody_sha",i.custodySha());gate.addProperty("station_sha",i.stationSha());gate.addProperty("profile_sha",i.profileSha());for(String k:List.of("authenticated","old_writers_off","earned_native_source"))gate.addProperty(k,true);
   var b=new JsonObject();b.addProperty("kind","COOK");b.addProperty("source",source);b.add("request",q);b.add("snapshot",snapshot);b.add("gate",gate);b.addProperty("fresh",prior==null);return frame("REQUEST",owner,nonce,i.session(),b,null,null,null,null,null);
  }catch(Exception|LinkageError refused){return null;}
 }
 Frame repairRequest(class_3218 w,class_3222 p,String lane,int grade,boolean residual){
  if(w==null||p==null||!Set.of("STARTER_REPAIR_CRAFT","TOOL_REPAIR_CRAFT","TOOL_REPAIR_USE","FROSTIRON_BRACE").contains(lane)||!unit.actorReady(p,active))return null;
  try{var i=host.independentlyVerifiedRepair(w,p,lane,grade,residual);if(i==null||!actor(w,p,i.session)||i.realm<1||i.realm>3||i.grade!=grade||i.residual!=residual||!CorrectedStarterHarvestWriter.oldOff(w)||!CorrectedWorkshopPaidWriter.oldOff(w)||NativeGatherCallback.score(w,p,"owz_realm")!=i.realm||!i.equals(host.independentlyVerifiedRepair(w,p,lane,grade,residual)))return null;
   var realm=WorkshopAdmission.Realm.values()[i.realm-1];if(!WorkshopAdmission.exactCourt(w,realm)||!WorkshopAdmission.near(realm,p.method_23317(),p.method_23318(),p.method_23321()))return null;
   var inv=WorkshopNativeProjection.read(CorrectedRecurringToolWriter.inventory(p),w.method_30349());if(inv==null)return null;UUID owner=p.method_5667(),nonce=UUID.randomUUID();var q=new JsonObject();q.addProperty("owner",owner.toString());q.addProperty("world",fence.scope().world().toString());q.addProperty("deployment",fence.scope().deployment().toString());q.addProperty("session",i.session.toString());q.addProperty("nonce",nonce.toString());q.addProperty("tick",w.method_8510());q.addProperty("selected",p.method_31548().field_7545);String source,gate;
   if(lane.equals("STARTER_REPAIR_CRAFT")){if(i.realm!=1||grade!=0||residual||!NativeCaptureStockReceipt.hash(i.fieldProof))return null;source="6e5d7aab7d7a680d26f698b0db9156192d989881a2313b41a3fcb69abe089119";gate="AUTHENTICATED_NATIVE_FIELD_COURT";q.addProperty("fieldProof",i.fieldProof);}
   else if(lane.equals("FROSTIRON_BRACE")){if(i.realm!=1||grade<1||grade>3||residual)return null;source=CorrectedFrostironBraceReceipt.SOURCE;gate="AUTHENTICATED_NATIVE_COMMERCIAL_COURT";q.addProperty("grade",grade);}
   else{if(!NativeCaptureStockReceipt.hash(i.partSha)||!NativeCaptureStockReceipt.hash(i.partIssue))return null;source=CorrectedRecurringToolReceipt.SOURCE;gate="AUTHENTICATED_NATIVE_ROUTINE_COURT";q.addProperty("kind",lane.equals("TOOL_REPAIR_CRAFT")?"craft":"repair");q.addProperty("partSha",i.partSha);q.addProperty("partIssue",i.partIssue);q.addProperty("grade",grade);q.addProperty("residual",residual);}
   var b=new JsonObject();b.addProperty("kind",lane);b.addProperty("source",source);b.add("request",q);b.add("cells",cells(inv));b.addProperty("gate",gate);return frame("REQUEST",owner,nonce,i.session,b,null,null,null,null,null);
  }catch(Exception|LinkageError denied){return null;}
 }
 boolean publishOffThread(Frame f){
  if(f==null||!active.active())return false;try{if(!privateRoot())return false;var p=root.resolve(f.serial()+".receipt");var b=new JsonObject();b.addProperty("raw",hex(f.raw));b.addProperty("tag",hex(f.tag));byte[] raw=canonical(b);if(Files.exists(p,LinkOption.NOFOLLOW_LINKS))return Arrays.equals(readPrivate(p),raw);var tmp=Files.createTempFile(root,".profession-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));try{Files.write(tmp,raw,StandardOpenOption.TRUNCATE_EXISTING);try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE)){c.force(true);}Files.createLink(p,tmp);Files.delete(tmp);try(var parent=FileChannel.open(root,StandardOpenOption.READ)){parent.force(true);}return true;}finally{Files.deleteIfExists(tmp);}}catch(Exception|LinkageError denied){return false;}
 }
 private byte[] readPrivate(Path p)throws Exception{if(!privateRoot()||!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.toRealPath().equals(p)||!Files.getPosixFilePermissions(p).equals(PosixFilePermissions.fromString("rw-------"))||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;var a=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.size()<1||a.size()>200000)return null;byte[] raw=Files.readAllBytes(p);var b=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return a.fileKey()!=null&&a.fileKey().equals(b.fileKey())&&a.size()==b.size()&&a.lastModifiedTime().equals(b.lastModifiedTime())&&Arrays.equals(raw,Files.readAllBytes(p))?raw:null;}
 static final class Ack{
  private final Frame frame;private final JsonObject body;private Ack(Frame f,JsonObject b){frame=f;body=b;}
  String phase(){return s(body,"phase");}
 }
 Ack readAckOffThread(Frame f){
  if(f==null||!active.active())return null;try{byte[] envelope=readPrivate(root.resolve(f.serial()+".ack"));if(envelope==null)return null;var e=JsonParser.parseString(new String(envelope,StandardCharsets.US_ASCII)).getAsJsonObject();if(!e.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(canonical(e),envelope))return null;byte[] raw=unhex(s(e,"raw")),tag=unhex(s(e,"tag"));if(!MessageDigest.isEqual(mac(ack,raw),tag))return null;var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(x.size()!=2||!ACK.equals(x.get(0).getAsString())||!Arrays.equals(canonical(x),raw))return null;var b=x.get(1).getAsJsonObject();if(!b.keySet().equals(Set.of("scope","serial","owner","nonce","phase","plan","payload","observed"))||!b.getAsJsonObject("scope").equals(scope())||!f.serial().equals(s(b,"serial"))||!f.owner.equals(id(b,"owner"))||!f.nonce.equals(id(b,"nonce")))return null;return new Ack(f,b);}catch(Exception|LinkageError denied){return null;}
 }
 private CorrectedOwnerPermit.Plan exact(Ack a,class_3218 w,class_3222 p){
  if(a==null||!actor(w,p,a.frame.session)||!a.frame.owner.equals(p.method_5667())||a.body.get("plan").isJsonNull())return null;var plan=plan(a.body.getAsJsonObject("plan"));return plan.owner().equals(a.frame.owner)&&plan.session().equals(a.frame.session)&&plan.nonce().equals(a.frame.nonce)&&plan.world().equals(fence.scope().world())&&plan.deployment().equals(fence.scope().deployment())&&plan.stage().equals(fence.scope().stage())&&plan.geometry().equals(fence.scope().geometry())&&plan.packset().equals(fence.scope().packset())&&(a.frame.plan==null||a.frame.plan.equals(plan))?plan:null;
 }
 Frame acceptFreeze(Ack a,class_3218 w,class_3222 p){
  try{var plan=exact(a,w,p);if(plan==null)return null;var b=a.body.getAsJsonObject("payload");byte[] raw=unhex(s(b,"raw")),tag=unhex(s(b,"tag"));String phase;
   if(a.phase().equals("RESERVED")&&a.frame.phase.equals("REQUEST")){if(!fence.installReserved(raw,tag,p)||!fence.reservedExact(p,plan))return null;phase="RESERVED_FROZEN";}
   else if(a.phase().equals("STARTED")&&a.frame.phase.equals("RESERVED_FROZEN")){if(!fence.advanceExact(p,plan,raw,tag)||!fence.startedExactUnclaimed(p,plan))return null;phase="STARTED_FROZEN";}else return null;
   return frame(phase,plan.owner(),plan.nonce(),plan.session(),null,a.body.getAsJsonObject("plan"),null,null,a.frame.hit,plan);
  }catch(Exception|LinkageError denied){return null;}
 }
 // Only an actual expired, unclaimed native reservation may publish EXPIRE.
 Frame expireRequest(Ack a,class_3218 w,class_3222 p){
  try{var plan=exact(a,w,p);if(plan==null||!"RESERVED".equals(a.phase())||!"REQUEST".equals(a.frame.phase)||!fence.expiredUnstartedExact(p,plan))return null;
   return frame("EXPIRE",plan.owner(),plan.nonce(),plan.session(),null,a.body.getAsJsonObject("plan"),null,null,null,plan);
  }catch(Exception|LinkageError denied){return null;}
 }
 boolean releaseExpired(Ack a,class_3218 w,class_3222 p){
  try{var plan=exact(a,w,p);if(plan==null||!"EXPIRED".equals(a.phase())||!"EXPIRE".equals(a.frame.phase)||!fence.expiredUnstartedExact(p,plan))return false;
   var q=a.body.getAsJsonObject("payload");return fence.releasePlanExact(plan,"EXPIRED",unhex(s(q,"raw")),unhex(s(q,"tag")));
  }catch(Exception|LinkageError denied){return false;}
 }
 static final class Saved{
  private final CorrectedOwnerPermit.Plan plan;private final Object ticket;private final CorrectedNativeOwnerFence.WriteToken claim;private final JsonObject planJson;
  private Saved(CorrectedOwnerPermit.Plan p,Object t,CorrectedNativeOwnerFence.WriteToken c,JsonObject j){plan=p;ticket=t;claim=c;planJson=j.deepCopy();}
 }
 private static CorrectedStarterToolReceipt.Mark issueMark(JsonObject f){
  return new CorrectedStarterToolReceipt.Mark(new CorrectedStarterToolReceipt.Scope(s(f,"stage"),s(f,"geometry"),s(f,"packset"),s(f,"source")),new CorrectedStarterToolReceipt.Identity(s(f,"owner"),s(f,"world"),s(f,"deployment"),s(f,"session"),s(f,"nonce"),s(f,"serial"),l(f,"requestTick"),l(f,"tick"),l(f,"sharedRevision"),s(f,"fencePlanSha"),s(f,"intent")),new CorrectedStarterToolReceipt.Evidence(n(f,"realm"),n(f,"role"),n(f,"selected"),n(f,"slot"),s(f,"originClassProof"),s(f,"issuerWitness"),s(f,"toolUnitSHA"),s(f,"inventoryBefore"),s(f,"inventoryAfter")));
 }
 private static CorrectedStarterHarvestReceipt.Mark initialMark(JsonObject f){
  return new CorrectedStarterHarvestReceipt.Mark(new CorrectedStarterHarvestReceipt.Scope(s(f,"stage"),s(f,"geometry"),s(f,"packset"),s(f,"source"),s(f,"markerProof")),new CorrectedStarterHarvestReceipt.Identity(s(f,"owner"),s(f,"world"),s(f,"deployment"),s(f,"session"),s(f,"nonce"),s(f,"serial"),s(f,"marker"),l(f,"hitTick"),l(f,"tick"),l(f,"revision"),l(f,"sharedRevision"),s(f,"fencePlanSha"),s(f,"intent"),s(f,"priorNonce")),new CorrectedStarterHarvestReceipt.Evidence(s(f,"site"),n(f,"realm"),n(f,"selected"),n(f,"slot"),n(f,"grade"),s(f,"toolSha"),s(f,"issueSha"),s(f,"hitSha"),l(f,"priorDue"),l(f,"nextDue"),s(f,"inventoryBefore"),s(f,"inventoryAfter")),new CorrectedStarterHarvestReceipt.Progress(n(f,"usesBefore"),n(f,"usesAfter"),n(f,"xpBefore"),n(f,"xpAfter"),nums(f,"stockBefore"),nums(f,"stockAfter")));
 }
 private static CorrectedStarterHarvestContinuationReceipt.Mark firstMark(JsonObject f){
  return new CorrectedStarterHarvestContinuationReceipt.Mark(new CorrectedStarterHarvestContinuationReceipt.Scope(s(f,"stage"),s(f,"geometry"),s(f,"packset"),s(f,"source"),s(f,"markerProof")),new CorrectedStarterHarvestContinuationReceipt.Identity(s(f,"owner"),s(f,"world"),s(f,"deployment"),s(f,"session"),s(f,"nonce"),s(f,"serial"),s(f,"marker"),l(f,"hitTick"),l(f,"tick"),l(f,"revision"),l(f,"sharedRevision"),s(f,"fencePlanSha"),s(f,"intent"),s(f,"priorNonce")),new CorrectedStarterHarvestContinuationReceipt.Evidence(s(f,"site"),n(f,"realm"),n(f,"selected"),n(f,"slot"),n(f,"grade"),s(f,"toolSha"),s(f,"issueSha"),s(f,"hitSha"),l(f,"priorDue"),l(f,"nextDue"),s(f,"inventoryBefore"),s(f,"inventoryAfter")),new CorrectedStarterHarvestContinuationReceipt.Progress(n(f,"usesBefore"),n(f,"usesAfter"),n(f,"xpBefore"),n(f,"xpAfter"),nums(f,"stockBefore"),nums(f,"stockAfter")),new CorrectedStarterHarvestContinuationReceipt.Service(s(f,"serviceProof"),s(f,"serviceFile"),l(f,"serviceTick"),n(f,"serviceWearBefore"),n(f,"serviceWearAfter"),l(f,"serviceRevision")));
 }
 private static CorrectedRoutineHarvestReceipt.Mark routineMark(JsonObject f){
  return new CorrectedRoutineHarvestReceipt.Mark(new CorrectedRoutineHarvestReceipt.Scope(s(f,"stage"),s(f,"geometry"),s(f,"packset"),s(f,"source"),s(f,"markerProof")),new CorrectedRoutineHarvestReceipt.Identity(s(f,"owner"),s(f,"world"),s(f,"deployment"),s(f,"session"),s(f,"nonce"),s(f,"serial"),s(f,"marker"),l(f,"hitTick"),l(f,"tick"),l(f,"revision"),l(f,"sharedRevision"),s(f,"fencePlanSha"),s(f,"intent"),s(f,"priorNonce")),new CorrectedRoutineHarvestReceipt.Evidence(s(f,"site"),n(f,"realm"),n(f,"selected"),n(f,"slot"),n(f,"grade"),s(f,"toolSha"),s(f,"issueSha"),s(f,"hitSha"),l(f,"priorDue"),l(f,"nextDue"),s(f,"inventoryBefore"),s(f,"inventoryAfter")),new CorrectedRoutineHarvestReceipt.Progress(n(f,"usesBefore"),n(f,"usesAfter"),n(f,"xpBefore"),n(f,"xpAfter"),nums(f,"stockBefore"),nums(f,"stockAfter")),new CorrectedRoutineHarvestReceipt.Service(s(f,"serviceProof"),s(f,"serviceFile"),l(f,"serviceTick"),n(f,"serviceWearBefore"),n(f,"serviceWearAfter"),l(f,"serviceRevision")));
 }
 private static CorrectedStarterKitReceipt.Mark kitMark(JsonObject f){
  var d=new ArrayList<CorrectedStarterKitReceipt.Debit>();for(var row:f.getAsJsonArray("debits")){var a=row.getAsJsonArray();d.add(new CorrectedStarterKitReceipt.Debit(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt()));}
  return new CorrectedStarterKitReceipt.Mark(new CorrectedStarterKitReceipt.Scope(s(f,"stage"),s(f,"geometry"),s(f,"packset"),s(f,"source")),new CorrectedStarterKitReceipt.Identity(s(f,"owner"),s(f,"world"),s(f,"deployment"),s(f,"session"),s(f,"nonce"),s(f,"serial"),l(f,"requestTick"),l(f,"tick"),l(f,"sharedRevision"),s(f,"fencePlanSha"),s(f,"intent")),new CorrectedStarterKitReceipt.Evidence(n(f,"selected"),n(f,"slot"),n(f,"wear"),s(f,"fieldProof"),s(f,"toolSha"),s(f,"issueSha"),s(f,"partSha"),s(f,"inventoryBefore"),s(f,"inventoryAfter"),nums(f,"stockBefore"),nums(f,"stockAfter"),d));
 }
 private static CorrectedFoodHarvestReceipt.Mark foodMark(JsonObject f){
  return new CorrectedFoodHarvestReceipt.Mark(new CorrectedFoodHarvestReceipt.Scope(s(f,"stage"),s(f,"geometry"),s(f,"packset"),s(f,"correctedSource"),s(f,"markerProof")),new CorrectedFoodHarvestReceipt.Identity(s(f,"owner"),s(f,"world"),s(f,"deployment"),s(f,"session"),s(f,"nonce"),s(f,"marker"),s(f,"priorEvent"),l(f,"priorSharedRevision"),l(f,"sharedRevision"),s(f,"fencePlanSha"),s(f,"intent"),l(f,"tick"),l(f,"hitTick")),new CorrectedFoodHarvestReceipt.Evidence(s(f,"site"),n(f,"grade"),n(f,"slot"),n(f,"selected"),s(f,"nativeHit"),l(f,"priorDue"),l(f,"nextDue"),s(f,"inventoryBefore"),s(f,"inventoryAfter")));
 }
 private static CorrectedCookPaidReceipt.Progress progress(JsonObject x){return new CorrectedCookPaidReceipt.Progress(n(x,"xp"),nums(x,"first"),nums(x,"practice"));}
 private static CorrectedCookPaidReceipt.Mark cookMark(JsonObject f){
  return new CorrectedCookPaidReceipt.Mark(new CorrectedCookPaidReceipt.Scope(s(f,"stage"),s(f,"geometry"),s(f,"packset"),s(f,"correctedSource")),new CorrectedCookPaidReceipt.Identity(s(f,"owner"),s(f,"world"),s(f,"deployment"),s(f,"session"),s(f,"nonce"),l(f,"tick"),l(f,"revision"),l(f,"sharedRevision"),s(f,"fencePlanSha"),s(f,"intent"),n(f,"realm"),n(f,"quality"),s(f,"priorNonce")),n(f,"selected"),n(f,"slot"),s(f,"gateSha"),s(f,"beforeSha"),s(f,"afterSha"),progress(f.getAsJsonObject("beforeProgress")),progress(f.getAsJsonObject("afterProgress")),n(f,"award"));
 }
 /** Invoke only on exact due server tick. The immutable writer owns actual mutation. */
 Saved dispatch(Ack a,class_3218 w,class_3222 p){
  try{var plan=exact(a,w,p);if(plan==null||!a.phase().equals("DISPATCH")||!a.frame.phase.equals("STARTED_FROZEN")||!fence.startedExactUnclaimed(p,plan)||!(p instanceof AttachmentTarget at))return null;var payload=a.body.getAsJsonObject("payload");var m=payload.getAsJsonObject("marker");if(l(payload,"due")!=w.method_8510()||l(m,"tick")!=w.method_8510()||!plan.lane().equals(s(payload,"kind")))return null;var rt=unit.runtime(active);var attach=unit.captureAttachments(active);var dir=host.playerData(w);if(rt==null||attach==null||dir==null)return null;var before=WorkshopNativeProjection.read(CorrectedRecurringToolWriter.inventory(p),w.method_30349());if(before==null||!FinalGatherXpReceipt.inventoryDigest(before).equals((CorrectedCookPaidReceipt.WIRE.equals(s(m,"schema"))?s(m,"beforeSha"):s(m,"inventoryBefore"))))return null;
   Object ticket;CorrectedNativeOwnerFence.WriteToken claim;
   switch(s(m,"schema")){
    case CorrectedStarterToolReceipt.WIRE->{if(!plan.lane().equals("TOOL_ISSUE")||a.frame.hit!=null)return null;var t=new CorrectedStarterToolWriter.Ticket(issueMark(m),before,dir,w.method_30349(),Thread.currentThread());ticket=rt.issue().commit(w,p,t);claim=rt.issue().commonToken(t);}
    case CorrectedStarterHarvestReceipt.WIRE->{if(!plan.lane().equals("HARVEST")||!(a.frame.hit instanceof CorrectedStarterHarvestObserver.Observation hit))return null;var t=new CorrectedStarterHarvestWriter.Ticket(initialMark(m),before,at.getAttached(attach.harvest()),hit,dir,w.method_30349(),Thread.currentThread());ticket=rt.harvest().commit(w,p,t);claim=rt.harvest().commonToken(t);}
    case CorrectedStarterHarvestContinuationReceipt.WIRE->{if(!plan.lane().equals("HARVEST")||!(a.frame.hit instanceof CorrectedStarterHarvestObserver.Observation hit))return null;var t=new CorrectedStarterHarvestContinuationWriter.Ticket(firstMark(m),before,at.getAttached(attach.harvest()),at.getAttached(attach.continuation()),hit,dir,w.method_30349(),Thread.currentThread());ticket=rt.continuation().commit(w,p,t);claim=rt.continuation().commonToken(t);}
    case CorrectedRoutineHarvestReceipt.WIRE->{if(!plan.lane().equals("HARVEST")||!(a.frame.hit instanceof CorrectedStarterHarvestObserver.Observation hit)||!"ROUTINE".equals(s(m,"serviceKind")))return null;var t=new CorrectedRoutineHarvestWriter.Ticket(routineMark(m),before,at.getAttached(attach.continuation()),at.getAttached(attach.routineHarvest()),hit,dir,w.method_30349(),Thread.currentThread());ticket=rt.routineHarvest().commit(w,p,t);claim=rt.routineHarvest().commonToken(t);}
    case CorrectedStarterKitReceipt.WIRE->{if(!plan.lane().equals("STARTER_REPAIR_CRAFT"))return null;var t=new CorrectedStarterKitWriter.Ticket(kitMark(m),before,dir,w.method_30349(),Thread.currentThread());ticket=rt.kit().commit(w,p,t);claim=rt.kit().commonToken(t);}
    case CorrectedRecurringToolReceipt.CRAFT,CorrectedRecurringToolReceipt.REPAIR->{if(!Set.of("TOOL_REPAIR_CRAFT","TOOL_REPAIR_USE").contains(plan.lane()))return null;var t=new CorrectedRecurringToolWriter.Ticket(new CorrectedRecurringToolReceipt.Mark(new String(canonical(m),StandardCharsets.US_ASCII)),before,at.getAttached(attach.routineKit()),at.getAttached(attach.routineRepair()),dir,w.method_30349(),Thread.currentThread());ticket=rt.recurring().commit(w,p,t);claim=rt.recurring().commonToken(t);}
    case CorrectedFrostironBraceReceipt.DOMAIN->{if(!plan.lane().equals("FROSTIRON_BRACE"))return null;var t=new CorrectedFrostironBraceWriter.Ticket(new CorrectedFrostironBraceReceipt.Mark(new String(canonical(m),StandardCharsets.US_ASCII)),before,at.getAttached(attach.brace()),dir,w.method_30349(),Thread.currentThread());ticket=rt.brace().commit(w,p,t);claim=rt.brace().commonToken(t);}
    case CorrectedFoodHarvestReceipt.WIRE->{if(!plan.lane().equals("FOOD_HARVEST")||!(a.frame.hit instanceof CorrectedFoodNativeObserver.Observation hit))return null;var t=new CorrectedFoodHarvestWriter.Ticket(foodMark(m),before,at.getAttached(attach.food()),hit,dir,w.method_30349(),Thread.currentThread());ticket=rt.food().commit(w,p,t);claim=rt.food().commonToken(t);}
    case CorrectedCookPaidReceipt.WIRE->{if(!plan.lane().equals("COOK")||a.frame.hit!=null)return null;var t=new CorrectedCookPaidWriter.Ticket(cookMark(m),before,at.getAttached(attach.cook()),dir,w.method_30349(),Thread.currentThread());ticket=rt.cook().commit(w,p,t);claim=rt.cook().commonToken(t);}
    default->{return null;}
   }
   return ticket!=null&&claim!=null&&claim.plan().equals(plan)&&fence.stillFrozen(claim)?new Saved(plan,ticket,claim,a.body.getAsJsonObject("plan")):null;
  }catch(Exception|LinkageError denied){return null;}
 }
 Frame savedOffThread(Saved saved){
  if(Thread.currentThread()==nativeThread||saved==null||!fence.stillFrozen(saved.claim))return null;try{var rt=unit.captureWorkerRuntime(active);if(rt==null)return null;byte[] raw;SecretKey key;String domain;
   if(saved.ticket instanceof CorrectedStarterToolWriter.Ticket t){var p=rt.issue().verifyOffThread(t);if(p==null)return null;raw=p.canonical();key=issue;domain=CorrectedStarterToolReceipt.WIRE;}
   else if(saved.ticket instanceof CorrectedStarterHarvestWriter.Ticket t){var p=rt.harvest().verifyOffThread(t);if(p==null)return null;raw=p.canonical();key=harvest;domain=CorrectedStarterHarvestReceipt.WIRE;}
   else if(saved.ticket instanceof CorrectedStarterHarvestContinuationWriter.Ticket t){var p=rt.continuation().verifyOffThread(t);if(p==null)return null;raw=p.canonical();key=harvest;domain=CorrectedStarterHarvestContinuationReceipt.WIRE;}
   else if(saved.ticket instanceof CorrectedRoutineHarvestWriter.Ticket t){var p=rt.routineHarvest().verifyOffThread(t);if(p==null)return null;raw=p.canonical();key=harvest;domain=CorrectedRoutineHarvestReceipt.WIRE;}
   else if(saved.ticket instanceof CorrectedStarterKitWriter.Ticket t){var p=rt.kit().verifyOffThread(t);if(p==null)return null;raw=p.canonical();key=kit;domain=CorrectedStarterKitReceipt.WIRE;}
   else if(saved.ticket instanceof CorrectedRecurringToolWriter.Ticket t){var p=rt.recurring().verifyOffThread(t);if(p==null)return null;raw=p.canonical();boolean craft="TOOL_REPAIR_CRAFT".equals(saved.plan.lane());key=craft?routineKit:routineRepair;domain=craft?CorrectedRecurringToolReceipt.CRAFT:CorrectedRecurringToolReceipt.REPAIR;}
   else if(saved.ticket instanceof CorrectedFrostironBraceWriter.Ticket t){var p=rt.brace().verifyOffThread(t);if(p==null)return null;raw=p.canonical();key=brace;domain=CorrectedFrostironBraceReceipt.DOMAIN;}
   else if(saved.ticket instanceof CorrectedFoodHarvestWriter.Ticket t){var p=rt.food().verifyOffThread(t);if(p==null)return null;raw=p.canonical();key=food;domain=CorrectedFoodHarvestReceipt.WIRE;}
   else if(saved.ticket instanceof CorrectedCookPaidWriter.Ticket t){var p=rt.cook().verifyOffThread(t);if(p==null)return null;raw=p.canonical();key=cook;domain=CorrectedCookPaidReceipt.WIRE;}
   else return null;
   var signer=Mac.getInstance("HmacSHA256");signer.init(key);signer.update((domain+"\0").getBytes(StandardCharsets.US_ASCII));var ver=saved.plan;return frame("SAVED",ver.owner(),ver.nonce(),ver.session(),null,saved.planJson,hex(raw),hex(signer.doFinal(raw)),null,ver);
  }catch(Exception|LinkageError denied){return null;}
 }
 boolean release(Ack a,Saved saved,class_3218 w,class_3222 p){
  try{var plan=exact(a,w,p);if(plan==null||saved==null||!plan.equals(saved.plan)||!a.phase().equals("SETTLED")||!a.frame.phase.equals("SAVED")||!fence.stillFrozen(saved.claim))return false;var b=a.body.getAsJsonObject("payload");if(!fence.releaseExact(saved.claim,unhex(s(b,"raw")),unhex(s(b,"tag"))))return false;var rt=unit.runtime(active);if(saved.ticket instanceof CorrectedStarterToolWriter.Ticket t)return rt.issue().retireCommon(t);if(saved.ticket instanceof CorrectedStarterHarvestWriter.Ticket t)return rt.harvest().retireCommon(t);if(saved.ticket instanceof CorrectedStarterHarvestContinuationWriter.Ticket t)return rt.continuation().retireCommon(t);if(saved.ticket instanceof CorrectedRoutineHarvestWriter.Ticket t)return rt.routineHarvest().retireCommon(t);if(saved.ticket instanceof CorrectedStarterKitWriter.Ticket t)return rt.kit().retireCommon(t);if(saved.ticket instanceof CorrectedRecurringToolWriter.Ticket t)return rt.recurring().retireCommon(t);if(saved.ticket instanceof CorrectedFrostironBraceWriter.Ticket t)return rt.brace().retireCommon(t);if(saved.ticket instanceof CorrectedFoodHarvestWriter.Ticket t)return rt.food().retireCommon(t);if(saved.ticket instanceof CorrectedCookPaidWriter.Ticket t)return rt.cook().retireCommon(t);return false;
  }catch(Exception|LinkageError denied){return false;}
 }
}
